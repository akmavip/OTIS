"""Admission evidence for the frozen DEV and installed queues. Never run the digest on the GUI thread."""
from dataclasses import dataclass
from datetime import datetime
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import sys

from .. import __version__
from ..models.installed import model_directory


# package_windows.main emits no separate schema number. An incompatible
# producer must be reviewed before the queue accepts its new report.
_FIELDS = frozenset("""
    status started_at_utc source_git_commit source_date_epoch version platform python
    spec_sha256 dependency_lock_sha256 native_gui_smoke build_mode runtime_model_layout
    runtime_backend runtime_model_sha256 dependency_versions model_asset_sha256
    archive_native_entries runtime_model_relative_path exe exe_sha256 exe_size_bytes
    authenticode_status finished_at_utc
""".split())


def _object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("DUPLICATE_RECEIPT_FIELD")
    return obj


def _hex(value, length=64):
    return (isinstance(value, str) and len(value) == length and value != "0" * length
            and re.fullmatch("[0-9a-f]+", value) is not None)


def _strings(values):
    return isinstance(values, list) and bool(values) and all(isinstance(v, str) and v.strip() for v in values)


def _digests(values):
    return isinstance(values, dict) and bool(values) and all(k and _hex(v) for k, v in values.items())


def _valid(report):
    if not isinstance(report, dict) or report.keys() != _FIELDS:
        return False
    if (report["status"] != "PACKAGE_CONTENTS_VERIFIED" or report["version"] != __version__
            or (report["build_mode"], report["runtime_model_layout"]) not in (
                ("DEV_CANDIDATE", "SHARED_CHECKOUT"), ("HANDOFF_PORTABLE", "LOCAL"))
            or report["exe"] != "OTIS_CULLING.exe" or type(report["exe_size_bytes"]) is not int
            or report["exe_size_bytes"] <= 0 or not _hex(report["source_git_commit"], 40)
            or not all(_hex(report[k]) for k in ("exe_sha256", "spec_sha256", "dependency_lock_sha256"))
            or report["python"] != "3.12.10" or report["native_gui_smoke"] != "NOT_RUN"
            or not isinstance(report["platform"], str) or not report["platform"].startswith("Windows-")
            or not isinstance(report["source_date_epoch"], str) or not report["source_date_epoch"].isdigit()
            or not isinstance(report["authenticode_status"], str) or not report["authenticode_status"].strip()):
        return False
    for field in ("started_at_utc", "finished_at_utc"):
        value = report[field]
        if not isinstance(value, str) or datetime.fromisoformat(value).tzinfo is None:
            return False
    deps = report["dependency_versions"]
    native = report["archive_native_entries"]
    backend = report["runtime_backend"]
    if (not isinstance(deps, dict) or not deps.get("psutil")
            or not all(k and isinstance(v, str) and v.strip() for k, v in deps.items())
            or not _digests(report["runtime_model_sha256"]) or not _digests(report["model_asset_sha256"])
            or not isinstance(native, dict) or native.keys() != {"rawpy_extension", "libraw", "onnxruntime", "mediapipe"}
            or not all(map(_strings, native.values()))
            or not isinstance(backend, dict) or not _strings(backend.get("providers"))
            or "CPUExecutionProvider" not in backend["providers"]):
        return False
    if backend.get("distribution") == "onnxruntime":
        return backend.get("native_sha256") == {} and "DmlExecutionProvider" not in backend["providers"]
    return (backend.get("distribution") == "onnxruntime-directml" and backend.get("version") == "1.24.4"
            and "DmlExecutionProvider" in backend["providers"] and _hex(backend.get("wheel_sha256"))
            and _digests(backend.get("native_sha256")))


def _stamp(info):
    # On Windows stat and fstat may give different meanings to ctime.
    created = info.st_birthtime_ns if os.name == "nt" else info.st_ctime_ns
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, created


@dataclass(frozen=True)
class VerifiedBuild:
    commit: str
    executable: tuple
    receipt: tuple

    def current(self):
        try:
            exe = Path(sys.executable)
            return (getattr(sys, "frozen", False) and _stamp(exe.stat()) == self.executable
                    and _stamp(exe.with_name("build-report.json").stat()) == self.receipt)
        except (OSError, ValueError):
            return False


_INSTALLED_FILES = frozenset({
    "SFACE-LICENSE.txt",
    "SFACE-PROVENANCE.json",
    "blinkcnn.onnx",
    "clip_vision_uint8.onnx",
    "dinov2_small_uint8.onnx",
    "face_detection_yunet_2023mar.onnx",
    "face_recognition_sface_2021dec.onnx",
    "face_recognition_sface_2021dec.onnx.manifest.json",
    "hand_landmarker.task",
    "pca_dinov2_32.npz",
    "pose_landmarker_lite.task",
    "selfie_multiclass.onnx",
})


def _verified_root(exe: Path, report: dict) -> Path | None:
    """Verify the model layout before reading the matching spec and lock."""
    if report["build_mode"] == "DEV_CANDIDATE":
        dist = next((p for p in exe.parents if p.name.casefold() == "dist"), None)
        if dist is None:
            return None
        root = dist.parent
        shared = root / "models"
        local = exe.parent / "models"
        if (not shared.is_dir() or local.exists() or local.is_symlink() or local.is_junction()
                or shared != model_directory()
                or report["runtime_model_relative_path"] != Path(os.path.relpath(shared, exe.parent)).as_posix()):
            return None
        return root

    models = exe.parent / "models"
    hashes = report["runtime_model_sha256"]
    if (report["runtime_model_relative_path"] != "models" or hashes.keys() != _INSTALLED_FILES
            or models != model_directory() or models.is_symlink() or models.is_junction()):
        return None
    for name in _INSTALLED_FILES:
        path = models / name
        if path.is_symlink() or not path.is_file():
            return None
        with path.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != hashes[name]:
                return None
    return exe.parent


def verify_queue_build():
    """Check consistency with actual files. An unsigned report cannot attest publisher identity."""
    if not getattr(sys, "frozen", False):
        return None
    try:
        exe = Path(sys.executable)
        with exe.with_name("build-report.json").open("rb") as stream:
            receipt = _stamp(os.fstat(stream.fileno()))
            if receipt[2] > 1024 * 1024:
                return None
            report = json.loads(stream.read(1024 * 1024 + 1).decode("utf-8"), object_pairs_hook=_object)
        if not _valid(report) or exe.name != report["exe"]:
            return None
        root = _verified_root(exe, report)
        if root is None:
            return None
        for name, field in (("OTIS_CULLING.spec", "spec_sha256"),
                            ("requirements-windows-build.txt", "dependency_lock_sha256")):
            with (root / name).open("rb") as stream:
                if file_digest(stream, "sha256").hexdigest() != report[field]:
                    return None
        with exe.open("rb") as stream:
            identity = _stamp(os.fstat(stream.fileno()))
            if (identity[2] != report["exe_size_bytes"]
                    or file_digest(stream, "sha256").hexdigest() != report["exe_sha256"]
                    or _stamp(os.fstat(stream.fileno())) != identity):
                return None
        build = VerifiedBuild(report["source_git_commit"], identity, receipt)
        return build if build.current() else None
    except (OSError, ValueError, RecursionError, OverflowError):
        return None
