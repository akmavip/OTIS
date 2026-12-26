"""Cold budget vs early Fit; no Qt, no real photos or inference."""
from copy import deepcopy
import json
from types import SimpleNamespace

import pytest

from otis_culling.culling import keep_budget as kb, preview_budget as pb
from otis_culling.diagnostics.fit_preview import PreviewLog, phase_times
from otis_culling.domain.settings import KEEP_BUDGET_DEFAULTS_V8, KEEP_BUDGET_DEFAULTS_V9
from otis_culling.workflows import reclassification_evidence as ev
from tests.test_keep_pose_logic import by_sharpness, settings
from tests.unit.test_budget_preview import album, calls


@pytest.mark.parametrize("defaults", [KEEP_BUDGET_DEFAULTS_V8, KEEP_BUDGET_DEFAULTS_V9])
def test_early_fit_matches_every_asset(defaults, calls, monkeypatch):
    rows = album()
    rows[6].decision.override = False
    options = dict(defaults, enabled=True, fit_mode="count", fit_count=4)
    cache = pb.PreviewBudget("one")
    with pb.preview_scope(cache):
        kb.apply_keep_budget(deepcopy(rows), settings(options), rank=by_sharpness)
    cache.bind(rows, 1)
    scope = SimpleNamespace(matches=lambda records, cancel: True)
    token = SimpleNamespace(is_cancelled=lambda: False)
    monkeypatch.setattr(ev, "source_stat_matches_saved", lambda row: True)
    cases = [dict(fit_count=9), dict(fit_count=2, fit_absolute=True),
             dict(fit_mode="percent", fit_percent=75), dict(fit_mode="content"), dict(fit_count=4)]
    if defaults["version"] == 9:
        cases.extend([dict(fit_mode="range", target_min_percent=65, target_max_percent=85),
                      dict(fit_mode="range", target_min_percent=5, target_max_percent=15)])
    for change in cases:
        current = settings(dict(options, **change))
        expected = deepcopy(rows)
        kb.apply_keep_budget(expected, current, rank=by_sharpness)
        metrics = {}
        calls.clear()
        actual = cache.try_fit(deepcopy(rows), 1, current, scope, token, metrics)
        assert not calls and metrics["hit"] and metrics["v10_ms"] == 0
        assert pb.choices(actual) == pb.choices(expected)
        actual[0].quality_evidence[kb.KEY6]["role"] = "changed"
    assert cache.try_fit(rows, 2, current, scope, token, {}) is None
    assert cache.try_fit(rows, 1, settings(options, pose_cap=2), scope, token, {}) is None
    monkeypatch.setattr(ev, "source_stat_matches_saved", lambda row: False)
    metrics = {}
    assert cache.try_fit(rows, 1, current, scope, token, metrics) is None
    assert metrics["reason"] == "source_changed"
    rows[0].decision.override = False
    assert cache.try_fit(rows, 1, current, scope, token, metrics) is None
    assert metrics["reason"] == "session_changed"


def test_preview_receipt(tmp_path):
    trace = PreviewLog(tmp_path, 1)
    phase_times(trace.data, [SimpleNamespace(quality_evidence={
        "delivery_summary_v9": {"selector_version": 4, "elapsed_ms": 17},
        "keep_budget_summary_v6": {"subject_ms": 3, "fit_ms": 1, "elapsed_ms": 8}})])
    trace.write("ready")
    trace.start("apply")
    trace.write("selection_mismatch")
    a, b = map(json.loads, next((tmp_path / "diagnostics").glob("*.jsonl")).read_text().splitlines())
    assert a["click"] == b["click"] and a["v10_ms"] == 17 and a["dino_ms"] == 3
    assert b["outcome"] == "selection_mismatch" and a["fit_ms"] == 1
