"""Check direct dependencies without importing product modules or Qt."""

import ast
import unittest
from collections.abc import Iterator
from importlib.util import resolve_name
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "src" / "otis_culling"
LAYERS = ("domain", "culling", "workflows", "storage", "models")
UI = (
    "PySide6",
    "otis_culling.desktop",
    "otis_culling.app",
    "otis_culling.photo_grid",
    "otis_culling.ui",
)


def targets(source: str, package: str) -> Iterator[str]:
    """Resolve static imports, including 'from .. import desktop'."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = resolve_name("." * node.level + (node.module or ""), package)
            for alias in node.names:
                yield f"{base}.{alias.name}"


def violations(path: Path, source: str) -> set[str]:
    """Report presentation dependencies and new domain-to-storage edges."""
    package = ".".join(("otis_culling", *path.parent.parts))
    found = set()
    for target in targets(source, package):
        if any(target == name or target.startswith(name + ".") for name in UI):
            found.add(target)
        if path.parts[0] == "domain" and (
            target == "otis_culling.storage" or target.startswith("otis_culling.storage.")
        ):
            found.add(target)
    return found


class ArchitectureTests(unittest.TestCase):
    """Protect dependency direction with both real and synthetic examples."""

    def test_direct_imports(self) -> None:
        for layer in LAYERS:
            paths = sorted((ROOT / layer).rglob("*.py"))
            self.assertTrue(paths, layer)
            for path in paths:
                relative = path.relative_to(ROOT)
                with self.subTest(module=relative):
                    self.assertFalse(violations(relative, path.read_text(encoding="utf-8-sig")))

    def test_rejects_forbidden_edges(self) -> None:
        path = Path("domain/example.py")
        for source in (
            "from .. import desktop",
            "import PySide6.QtGui as gui",
            "from otis_culling.app import MainWindow",
            "from ..storage.repository import ProjectRepository",
        ):
            with self.subTest(source=source):
                self.assertTrue(violations(path, source))
        self.assertFalse(violations(path, "from .contracts import SourceMode"))
