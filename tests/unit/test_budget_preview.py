"""Non-Qt parity checks with deterministic image features and real grouping/Fit."""
from copy import deepcopy

import numpy as np
import pytest

from otis_culling.core import policy_disposition
from otis_culling.culling import keep_budget as kb, keep_series as ks, preview_budget as pb
from otis_culling.domain.settings import KEEP_BUDGET_DEFAULTS_V8, KEEP_BUDGET_DEFAULTS_V9
from tests.test_keep_pose_logic import by_sharpness, rec, settings


@pytest.fixture
def calls(monkeypatch):
    calls = []
    monkeypatch.setenv("OTIS_DINO_WORKERS", "1")
    monkeypatch.setattr(pb, "_model_ready", lambda: True)
    monkeypatch.setattr(ks, "_open_dino", lambda: object())

    def vector(session, rgb, box):
        calls.append(box)
        return np.array([1., 0.], dtype=np.float32)

    monkeypatch.setattr(ks, "_subject_cls", vector)
    return calls


def album():
    rows = [rec(str(i), (i // 4) * 250 + i, sharp=60 + i, people=0 if i >= 8 else 1)
            for i in range(12)]
    rows[0].decision.override = True
    rows[5].quality_evidence["merge_protected"] = True
    return rows


def run(rows, options, cache):
    data = deepcopy(rows)
    with pb.preview_scope(cache):
        summary = kb.apply_keep_budget(data, settings(options), rank=by_sharpness)
    return summary, {r.asset.asset_id: (r.quality_evidence.get(kb.KEY6),
                                     policy_disposition(r.status, r.decision, r.quality_evidence))
                     for r in data}


@pytest.mark.parametrize("defaults", [KEEP_BUDGET_DEFAULTS_V8, KEEP_BUDGET_DEFAULTS_V9])
def test_warm_fit_matches_full_by_id(defaults, calls):
    rows = album()
    cache = pb.PreviewBudget("a")
    options = dict(defaults, enabled=True, fit_mode="count", fit_count=4)
    run(rows, options, cache)
    assert calls
    changes = [dict(fit_count=10), dict(fit_count=2, fit_absolute=True),
               dict(fit_mode="percent", fit_percent=50), dict(fit_mode="content")]
    if defaults["version"] == 9:
        changes.append(dict(fit_mode="range", target_min_percent=55, target_max_percent=75))
    for change in changes:
        rows[0].quality_evidence["delivery_summary_v9"] = {"elapsed_ms": 50.2}
        rows[0].decision.revision += 1
        current = dict(options, **change)
        expected, ids = run(rows, current, None)
        calls.clear()
        summary, actual = run(rows, current, cache)
        assert summary["preview_reused"] and not calls
        assert actual == ids and summary["keep_after"] == expected["keep_after"]


def test_invalidations_and_feature_reuse(calls, monkeypatch):
    rows = album()
    options = dict(KEEP_BUDGET_DEFAULTS_V8, enabled=True, fit_mode="count", fit_count=6)
    cache = pb.PreviewBudget("a")
    run(rows, options, cache)
    calls.clear()
    options["pose_cap"] = 2
    result, actual = run(rows, options, cache)
    assert not result.get("preview_reused") and not calls
    assert actual == run(rows, options, None)[1]
    rows[3].decision.override = True
    rows[4].sharpness = 500
    result, actual = run(rows, options, cache)
    assert not result.get("preview_reused") and actual == run(rows, options, None)[1]
    monkeypatch.setattr(pb, "_model_ready", lambda: False)
    calls.clear()
    result, _ = run(rows, options, cache)
    assert not result.get("preview_reused") and calls


def test_changed_thumbnail_and_identity_invalidate(calls):
    rows = album()
    options = dict(KEEP_BUDGET_DEFAULTS_V9, enabled=True, fit_mode="count", fit_count=5)
    config = settings(options)
    key = pb.grouping_key(rows, rows, {}, config, by_sharpness)
    assert key is not None
    assert pb.grouping_key(rows, rows, {id(rows[1]): [1., 0.]}, config, by_sharpness) != key
    rows[1].thumbnail_png = rows[-1].thumbnail_png
    assert pb.grouping_key(rows, rows, {}, config, by_sharpness) != key
    rows[1].thumbnail_png = b""
    assert pb.grouping_key(rows, rows, {}, config, by_sharpness) is None
