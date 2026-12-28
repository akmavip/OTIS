"""Compile one authorized offline Windows release from a verified DEV candidate."""

import argparse
import json
import os
import re
import shutil
import sys
from importlib import metadata
from pathlib import Path
from unittest.mock import patch

import pefile
from package_windows import (
    EXE_NAME,
    LOCK,
    ROOT,
    SPEC,
    digest,
    git,
    tracked_changes,
    verify_build_inputs,
    verify_runtime_assets,
)
from PyInstaller.archive.readers import CArchiveReader
from qa_v5 import run_child

TEMPLATE = ROOT / "installer/Release.iss"


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _receipt(dev: Path) -> dict:
    _require(dev.parent == ROOT / "dist" and not (dev / "models").exists(), "Expected DEV layout")
    _require(not tracked_changes(), "Uncommitted build inputs")
    pins, assets = verify_build_inputs()
    report = json.loads((dev / "build-report.json").read_text("utf-8"))
    expected = {
        "source_git_commit": git("rev-parse", "HEAD"),
        "status": "PACKAGE_CONTENTS_VERIFIED",
        "build_mode": "DEV_CANDIDATE",
        "runtime_model_layout": "SHARED_CHECKOUT",
        "exe_sha256": digest(dev / EXE_NAME),
        "spec_sha256": digest(SPEC),
        "dependency_lock_sha256": digest(LOCK),
        "runtime_model_sha256": verify_runtime_assets(),
        "model_asset_sha256": assets,
        "dependency_versions": pins,
    }
    _require(all(report.get(key) == val for key, val in expected.items()), "DEV receipt mismatch")
    _require(bool(re.fullmatch(r"\d+\.\d+\.\d+", report["version"])), "Invalid version")
    return dict(
        report,
        build_mode="HANDOFF_PORTABLE",
        runtime_model_layout="LOCAL",
        runtime_model_relative_path="models",
    )


def _licenses(target: Path, report: dict) -> None:
    target.mkdir()
    for name in ("LICENSE-Apache-2.0.txt", "NOTICE.txt", "PROVENANCE.json"):
        shutil.copyfile(ROOT / "assets/models" / name, target / name)
    shutil.copyfile(Path(sys.base_prefix) / "LICENSE.txt", target / "Python-LICENSE.txt")
    for name in report["dependency_versions"]:
        dist = metadata.distribution(name)
        for entry in dist.files or ():
            if not entry.name.lower().startswith(("license", "copying", "notice", "third_party")):
                continue
            if not entry.parts[0].endswith(".dist-info") or ".." in entry.parts:
                continue
            source = Path(dist.locate_file(entry))
            if source.is_file():
                dest = target / name / Path(*entry.parts[1:])
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, dest)


def _verify_frozen(exe: Path) -> None:
    from otis_culling.workflows.queue_receipt import verify_queue_build

    archive = CArchiveReader(str(exe))
    pyz = archive.open_embedded_archive(next(n for n in archive.toc if n.endswith(".pyz")))
    namespace = {"__name__": "installed_resolver"}
    exec(pyz.extract("otis_culling.models.installed"), namespace)
    for module in (
        "otis_culling.workflows.queue_receipt",
        "otis_culling.storage.session_store",
        "otis_culling.workflows.settings_projection",
        "psutil",
        "PySide6.QtWidgets",
    ):
        _require(
            module in pyz.toc
            or any(module.replace(".", "/") in n.replace("\\", "/") for n in archive.toc),
            f"Missing {module}",
        )
    with (
        patch.object(sys, "frozen", True, create=True),
        patch.object(sys, "executable", str(exe)),
        patch.dict(os.environ),
    ):
        os.environ.pop("OTIS_CULLING_MODELS", None)
        _require(namespace["model_directory"]() == exe.parent / "models", "Resolver mismatch")
        _require(verify_queue_build() is not None, "Installed queue verification failed")


def _prepare(dev: Path, candidate: Path, report: dict) -> None:
    candidate.mkdir()
    models = candidate / "models"
    models.mkdir()
    for source in (dev / EXE_NAME, SPEC, LOCK):
        shutil.copyfile(source, candidate / source.name)
    for name in report["runtime_model_sha256"]:
        shutil.copyfile(ROOT / "models" / name, models / name)
    _licenses(candidate / "licenses", report)
    (candidate / "build-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    _verify_frozen(candidate / EXE_NAME)


def _compile(candidate: Path, report: dict, compiler: Path) -> Path:
    output = candidate.parent
    version = report["version"]
    setup = output / f"OTIS_CULLING_Setup_v{version}.exe"
    log_dir = ROOT / "build" / output.name
    inputs = {p: digest(p) for p in candidate.rglob("*") if p.is_file()}
    command = [
        compiler,
        "/DAppVersion=" + version,
        "/DSourceDir=" + str(candidate),
        "/DOutputDir=" + str(output),
        "/O" + str(output),
        TEMPLATE,
    ]
    result = run_child(command, dict(os.environ), log_dir, 600)
    _require(result["pass"], "ISCC failed, see build logs")
    log = Path(result["stdout"]).read_text(errors="replace")
    files = {Path(path.strip()) for path in re.findall(r"(?m)^\s*Compressing: (.+)$", log)}
    _require("Successful compile" in log and files == inputs.keys(), "ISCC input mismatch")
    _require(all(digest(p) == sha for p, sha in inputs.items()), "Setup input changed")
    _require(
        not tracked_changes() and git("rev-parse", "HEAD") == report["source_git_commit"],
        "Source changed",
    )
    with pefile.PE(str(setup), fast_load=True) as pe:
        _require(
            pe.OPTIONAL_HEADER.Subsystem == 2 and setup.stat().st_size > 100_000_000, "Invalid PE"
        )
    return setup


def main() -> None:
    """Build into a fresh sibling folder and preserve the original DEV receipt."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dev", type=Path)
    parser.add_argument("iscc", type=Path)
    args = parser.parse_args()
    dev = args.dev.resolve(strict=True)
    compiler = args.iscc.resolve(strict=True)
    report = _receipt(dev)
    label = f"OTIS_CULLING_v{report['version']}_{report['source_git_commit'][:12]}"
    output = ROOT.parent / label
    output.mkdir()
    candidate = output / "candidate"
    _prepare(dev, candidate, report)
    setup = _compile(candidate, report, compiler)
    hashes = {
        p.relative_to(output).as_posix(): digest(p)
        for p in sorted(output.rglob("*"))
        if p.is_file()
    }
    manifest = {
        "commit": report["source_git_commit"],
        "files": hashes,
        "iscc_sha256": digest(compiler),
        "template_sha256": digest(TEMPLATE),
        "base_template_sha256": digest(ROOT / "installer/OTIS_CULLING.iss"),
    }
    (output / "MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (output / "SHA256SUMS.txt").write_text(
        "".join(f"{sha}  {name}\n" for name, sha in hashes.items()), encoding="utf-8"
    )
    print(setup, setup.stat().st_size, hashes[setup.name], len(hashes), flush=True)


if __name__ == "__main__":
    main()
