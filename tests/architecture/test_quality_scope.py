"""Validate staged documentation and live desktop entry points without running Qt."""

from pathlib import Path

import pytest
from tools import check_quality as quality


def test_index_ignores_unstaged_link_target(monkeypatch):
    names = {p.relative_to(quality.ROOT).as_posix() for p in quality.document_paths()}
    names.update({"pyproject.toml", "tools/check_quality.py"})
    names.remove("PROJECT_BRIEF.md")

    def index(*args):
        if args[0] == "ls-files":
            return b"\0".join(name.encode() for name in names) + b"\0"
        return (quality.ROOT / args[-1].removeprefix(":")).read_bytes()

    monkeypatch.setattr(quality, "git", index)
    with pytest.raises(ValueError, match="index"):
        quality.check_documents(staged=True)


def test_wrong_checkout_and_missing_method(tmp_path: Path):
    with pytest.raises(ValueError, match="checkout"):
        quality.check_checkout(tmp_path)
    quality.check_route("class Window:\n    def open(self): pass", "Window.open")
    with pytest.raises(ValueError, match="Window.open"):
        quality.check_route("class Other:\n    def open(self): pass", "Window.open")
