"""Validate OTIS documentation and run scoped, read-only Python checks."""

import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "docs/engineering-contract"
VERSION = "v2.1"
DOC_FOLDERS = (
    "architecture",
    "archive",
    "decisions",
    "engineering-contract",
    "explanation",
    "guides",
    "plans",
    "reference",
    "tutorials",
)


def document_paths(index: set[str] | None = None) -> list[Path]:
    """Return current documentation, excluding historical plan bodies."""
    docs = ROOT / "docs"
    files = [
        ROOT / name
        for name in (
            "README.md",
            "AGENTS.md",
            "CURRENT_STATE.md",
            "PROJECT_BRIEF.md",
            "SECURITY.md",
            "CONTRIBUTING.md",
            "CHANGELOG.md",
        )
    ]
    files.extend([docs / "README.md", docs / "RISKS.md"])
    folders = [("SPEC", "0*.md"), *((f"docs/{folder}", "*.md") for folder in DOC_FOLDERS)]
    for folder, pattern in folders:
        if index is None:
            files.extend(sorted((ROOT / folder).glob(pattern)))
        else:
            files.extend(
                sorted(
                    ROOT / n
                    for n in index
                    if Path(n).parent.as_posix() == folder and Path(n).match(pattern)
                )
            )
    return files


def check_checkout(root: Path) -> None:
    """Enforce D001 before validating a release or continuing work."""
    expected = Path.home() / "Desktop/mcp-workspace/OTIS_CULLING"
    if (
        root.resolve() != expected.resolve()
        or Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() != root
    ):
        raise ValueError("Unexpected OTIS checkout")


def check_route(source: str, route: str) -> None:
    """Require the named class and method to exist together."""
    body = ast.parse(source).body
    for part in route.split("."):
        matches = [
            node
            for node in body
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name == part
        ]
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous desktop route: {route}")
        body = matches[0].body


def _read(path: Path, index: set[str] | None) -> str:
    if index is None:
        return path.read_text(encoding="utf-8-sig")
    name = path.relative_to(ROOT).as_posix()
    if name not in index:
        raise ValueError(f"Missing from index: {name}")
    return git("show", ":" + name).decode("utf-8-sig")


def _exists(dest: Path, index: set[str] | None) -> bool:
    if not dest.is_relative_to(ROOT):
        return False
    if index is None:
        return dest.exists()
    name = dest.relative_to(ROOT).as_posix()
    return name == "." or name in index or any(n.startswith(name + "/") for n in index)


def _check_routes(index: set[str] | None) -> None:
    routes = {
        "app.py": (
            "main",
            "MainWindow.start_analysis",
            "MainWindow._commit_review",
            "MainWindow._current_transfer_records",
        ),
        "desktop/folder_queue_panel.py": ("QueueSession.refresh", "QueuePanel.render"),
        "desktop/transfer_dialog.py": (
            "TransferPlanDialog._selection",
            "TransferPlanDialog._decision_matches",
        ),
        "desktop/review_filters.py": ("select_export_records",),
        "workflows/folder_queue.py": ("JobInputs.worker_settings",),
        "storage/session_catalog.py": ("SessionCatalog.load_run_snapshot",),
    }
    for name, symbols in routes.items():
        source = _read(ROOT / "src/otis_culling" / name, index)
        for symbol in symbols:
            check_route(source, symbol)


def check_documents(*, staged: bool = False) -> None:
    """Catch missing decisions, stale acknowledgement versions and broken local paths."""
    index = set(git("ls-files", "--cached", "-z").decode().split("\0")) if staged else None
    pages = document_paths(index)
    numbers = sorted(page.name[:2] for page in pages if page.parent == CONTRACT)
    if numbers != [f"{i:02d}" for i in range(11)]:
        raise ValueError("Expected exactly one contract document for each of 00 through 10")
    registry = _read(CONTRACT / "06-DECISION-REGISTRY.md", index)
    ids = re.findall(r"^\| (D\d{3}) \|", registry, re.MULTILINE)
    if ids != [f"D{n:03d}" for n in range(1, 36)]:
        raise ValueError("Invalid decision registry")
    links = 0
    for page in pages:
        text = _read(page, index)
        receipt_required = page.name == "AGENTS.md" or (
            page.parent == CONTRACT and page.name.startswith(("00-", "04-", "07-"))
        )
        if receipt_required and f"PLAN_CONTRACT_ACK={VERSION}" not in text:
            raise ValueError(f"Stale contract receipt in {page.name}")
        for target in re.findall(r"\]\(([^)\n]+)\)", text):
            relative = unquote(target.split("#", 1)[0])
            if not relative or relative.startswith(("https://", "http://")):
                continue
            dest = (page.parent / relative).resolve()
            if not _exists(dest, index):
                scope = "index" if staged else "checkout"
                raise ValueError(f"Invalid internal link in {page.name} ({scope})")
            links += 1
    _check_routes(index)
    print(f"Contract {VERSION}: {len(ids)} decisions, {len(pages)} pages, {links} local paths")


def git(*args: str) -> bytes:
    """Read Git metadata or index blobs without staging anything."""
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=30, stderr=subprocess.DEVNULL)


def check_python(name: str, data: bytes, *, new: bool) -> None:
    """Check a single version of a source file without executing or changing it."""
    ast.parse(data, filename=name)
    command = [
        "ruff",
        "check",
        "--no-cache",
        "--stdin-filename",
        name,
        "--output-format",
        "concise",
    ]
    if not new:
        # Preserve existing debt. Review broader lint findings on changed lines manually.
        command.extend(["--select", "E9,F821,F822,F823"])
    subprocess.run([*command, "-"], cwd=ROOT, input=data, check=True, timeout=60)
    if new:
        subprocess.run(
            ["ruff", "format", "--check", "--no-cache", "--stdin-filename", name, "-"],
            cwd=ROOT,
            input=data,
            check=True,
            timeout=60,
        )


def check_index() -> None:
    """Use staged content, treating renamed Python files as new."""
    for status in ("A", "M"):
        raw = git(
            "diff",
            "--cached",
            "--no-renames",
            f"--diff-filter={status}",
            "--name-only",
            "-z",
            "--",
            "*.py",
        )
        for item in raw.split(b"\0"):
            if item:
                name = item.decode()
                check_python(name, git("show", ":" + name), new=status == "A")


def main() -> None:
    """Check current documentation and optionally Python in the index or named files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true", help="check Python in the Git index")
    parser.add_argument("files", nargs="*", type=Path, help="strict checks on named Python files")
    args = parser.parse_args()
    check_checkout(ROOT)
    check_documents(staged=args.staged)
    if args.staged:
        for name in ("pyproject.toml", "tools/check_quality.py"):
            if git("show", ":" + name).splitlines() != (ROOT / name).read_bytes().splitlines():
                raise ValueError(f"Working file differs from index: {name}")
        check_index()
    for file in args.files:
        path = file.resolve()
        if not path.is_relative_to(ROOT) or path.suffix != ".py":
            parser.error("Expected a Python file in this repository")
        check_python(path.relative_to(ROOT).as_posix(), path.read_bytes(), new=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, SyntaxError, ValueError, subprocess.SubprocessError) as error:
        reason = str(error) if type(error) is ValueError else type(error).__name__
        print(f"Quality check failed: {reason}", file=sys.stderr)
        sys.exit(1)
