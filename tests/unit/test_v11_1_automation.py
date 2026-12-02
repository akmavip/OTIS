"""Focused V11.1 scenario/isolation checks; no Qt or owner data."""
import os
from pathlib import Path

import pytest

from otis_culling.desktop.offscreen_automation import isolate, prepare_run, validate_scenario


def scenario(*steps, run_id="qa"):
    return {"run_id": run_id, "timeout_seconds": 30, "steps": list(steps)}


def test_scenario_allowlist():
    value = scenario({"action": "profile", "id": "otis", "mode": "less_review"},
                     {"action": "analyze", "fresh": True, "expected_count": 844})
    assert validate_scenario(value) == value
    for step in ({"action": "exec", "code": "pass"},
                 {"action": "snapshot", "path": "outside"},
                 {"action": "source", "mode": "jpg", "path": "relative"},
                 {"action": "filter", "key": "ANY", "included": True},
                 {"action": "analyze", "fresh": 1},
                 {"action": "analyze", "fresh": True, "expected_count": True},
                 {"action": "edit_profile", "params": {"x": float("nan")}}):
        with pytest.raises(ValueError):
            validate_scenario(scenario(step))
    with pytest.raises(ValueError):
        validate_scenario(scenario({"action": "snapshot"}, run_id="../escape"))


def test_unique_run_scope(tmp_path):
    source = tmp_path / "album"
    source.mkdir()
    repo = tmp_path / "repo"
    repo.mkdir()
    value = scenario({"action": "source", "mode": "jpg", "path": str(source)})
    root = prepare_run(value, repo)
    assert root == repo / "build" / "v11.1-runs" / "qa"
    with pytest.raises(FileExistsError):
        prepare_run(value, repo)
    with pytest.raises(ValueError, match="SOURCE_OVERLAPS"):
        prepare_run(scenario({"action": "source", "mode": "jpg", "path": str(repo)},
                             run_id="other"), repo)
    assert list(source.iterdir()) == []


def test_isolation(monkeypatch, tmp_path):
    for key in ("OTIS_CULLING_MODELS", "OTIS_CULLING_FACE_LANDMARKER",
                "OTIS_CULLING_BLINKCNN", "OTIS_CULLING_GROUP_MODE",
                "OTIS_CULLING_ENABLE_FACE_RESEARCH"):
        monkeypatch.delenv(key, raising=False)
    for key in ("LOCALAPPDATA", "APPDATA", "QT_QPA_PLATFORM", "OTIS_CULLING_TIMING_LOG"):
        monkeypatch.setenv(key, "baseline")
    data = isolate(tmp_path)
    assert data == tmp_path / "localappdata" / "OTIS_CULLING"
    assert os.environ["LOCALAPPDATA"] == str(data.parent)
    assert os.environ["QT_QPA_PLATFORM"] == "offscreen"
    assert Path(os.environ["OTIS_CULLING_TIMING_LOG"]).parent == tmp_path
