"""A-D quantity preview parity and hard negatives without Qt or file access."""
from copy import deepcopy
from types import SimpleNamespace as NS

import numpy as np
import pytest

from otis_culling.culling import preview_budget as pb, quantity_preview as qp, keep_series as ks
from otis_culling.models import face_identity
from otis_culling.workflows import reclassification_evidence as ev
from tests.unit.test_budget_preview import album, calls, run
from tests.unit.test_cap_preview import config
from tests.test_keep_pose_logic import rec


def test_memory_bound_refill_and_detached_publication(monkeypatch):
    rows = [rec(str(i), i) for i in range(3)]
    for row in rows:
        row.thumbnail_png = b"x" * 80000
    for r in rows:
        r.quality_evidence["policy_result"]["profile"]["shoot_options"] = {"solo_cap": 1}
    memo = qp.QuantityPreview()
    monkeypatch.setattr(qp, "thumbnail_limit", lambda: len(rows[0].thumbnail_png))
    memo.capture(rows, None)
    assert memo.bytes == len(rows[0].thumbnail_png)
    cfg = config()
    cfg.decision_policy["shoot_options"]["solo_cap"] = 4
    source = deepcopy(rows)
    source[2].thumbnail_png = b"other"
    assert not memo.matches(source)
    for row in source:
        row.thumbnail_png = b""
    assert memo.matches(source)
    assert memo.restore(source, cfg, None, None, None) is None
    memo.resume = True
    assert memo.restore(source, cfg, lambda *args: None, None, None) is None

    def hydrate(missing, *_):
        assert len(missing) == 2
        for r in missing:
            r.thumbnail_png = rows[int(r.asset.asset_id)].thumbnail_png

    first = memo.restore(source, cfg, hydrate, None, None)
    first[0].decision.override = False
    first[1].quality_evidence["policy_result"]["final_action"] = "reject"
    again = memo.restore(source, cfg, hydrate, None, None)
    assert again[0].decision.override is None
    assert "final_action" not in again[1].quality_evidence["policy_result"]
    assert again[0].quality_evidence["policy_result"]["profile"]["shoot_options"]["solo_cap"] == 4
    assert [r.thumbnail_png for r in again] == [r.thumbnail_png for r in rows]


def test_published_refill_rejects_stale_source(monkeypatch):
    rows = [rec(str(i), i) for i in range(2)]
    memo = qp.QuantityPreview()
    monkeypatch.setattr(qp, "thumbnail_limit", lambda: 999999)
    for r in rows:
        r.source_fingerprints = {str(r.asset.path): {"sha256": "a" * 64}}
    memo.capture(rows, None)
    published = memo.published()
    assert published.before_caps is None
    for r in rows:
        r.thumbnail_png = b""
    rows[1].source_fingerprints[str(rows[1].asset.path)]["sha256"] = "b" * 64
    contexts = {r.asset.asset_id: NS(source_matches=lambda _: True) for r in rows}
    assert published.refill(rows, contexts, None) == {"0"}
    assert rows[0].thumbnail_png and not rows[1].thumbnail_png


def test_recent_lru_guards(monkeypatch):
    cache = pb.PreviewBudget("one")
    cfg = config()
    rows = [rec("a", 1)]
    monkeypatch.setattr(qp, "thumbnail_limit", lambda: 999999)
    monkeypatch.setattr(pb, "_model_ready", lambda: True)
    monkeypatch.setattr(ev, "source_stat_matches_saved", lambda r: True)
    cache.validated_contexts = {"a": object()}
    cache.bind(rows, 1)
    cache.quantity.capture(rows, None)
    for i in range(1, 9):
        cfg.decision_policy["shoot_options"]["solo_cap"] = i
        cache.quantity.remember(cfg, rows)
    scope = NS(matches=lambda records, cancel: True)
    cancel = NS(is_cancelled=lambda: False)
    metrics = {}

    def get():
        return cache.try_fit(rows, 1, cfg, scope, cancel, metrics)

    assert len(cache.quantity.recent) == 6
    get()[0].decision.override = False
    assert get()[0].decision.override is None and metrics["reason"] == "recent_config"
    rows[0].decision.override = True
    assert get() is None
    rows[0].decision.override = None
    cfg.decision_policy["shoot_options"]["solo_cap"] = 1
    assert get() is None
    cfg.decision_policy["shoot_options"]["solo_cap"] = 8
    monkeypatch.setattr(ev, "source_stat_matches_saved", lambda r: False)
    assert get() is None
    cache.bind(rows, 2)
    assert not cache.quantity.recent and cache.quantity.before_caps is None


@pytest.mark.parametrize("version", [8, 9])
def test_reuse_measurements_recomputes_changed_pool(version, calls, monkeypatch):
    from otis_culling.domain import settings
    defaults = getattr(settings, f"KEEP_BUDGET_DEFAULTS_V{version}")
    monkeypatch.setattr(qp, "thumbnail_limit", lambda: 999999)
    rows = album()
    cache = pb.PreviewBudget("one")
    cache.quantity.capture(rows, None)
    options = dict(defaults, enabled=True, fit_mode="count", fit_count=5)
    run(rows, options, cache)
    rows[3].decision.override = False
    options["pose_cap"] = 2
    summary, actual = run(rows, options, cache)
    assert not summary.get("preview_reused")
    assert cache.quantity.stats["look_hits"] and cache.quantity.stats["pair_hits"]
    assert actual == run(rows, options, None)[1]


def test_face_cache_obeys_run_limit(monkeypatch):
    rows = [rec(str(i), i) for i in range(2)]
    for row in rows:
        row.face_evidence["face_observations"] = [{}]

    class Run:
        def __init__(self, *args, **kwargs):
            self.cache, self.count = True, 0

        def collect(self, row, **kwargs):
            if self.count >= face_identity.MAX_RUN_VECTORS:
                return {}
            self.count += 1
            return {"face-0": [1., 0.]}

    monkeypatch.setattr(face_identity, "IdentityRun", Run)
    monkeypatch.setattr(face_identity, "MAX_RUN_VECTORS", 1)
    memo = qp.QuantityPreview()
    ks.collect_faces(rows[::-1], object(), memo=memo)
    ks.collect_faces(rows, object(), memo=memo)
    hits, _ = ks.collect_faces(rows, object(), memo=memo)
    assert list(hits) == [id(rows[0])]
    np.testing.assert_array_equal(hits[id(rows[0])], [[1., 0.]])
    assert memo.stats["face_hits"] == 1


def test_recent_caps_then_new_target(calls, monkeypatch):
    from otis_culling.domain.settings import KEEP_BUDGET_DEFAULTS_V8
    from tests.test_keep_pose_logic import settings
    options = dict(KEEP_BUDGET_DEFAULTS_V8, enabled=True, fit_mode="count", fit_count=4)
    rows = album()
    monkeypatch.setattr(qp, "thumbnail_limit", lambda: 999999)
    monkeypatch.setattr(ev, "source_stat_matches_saved", lambda r: True)
    cache = pb.PreviewBudget("one")
    cache.quantity.capture(rows, None)
    run(rows, options, cache)
    cache.quantity.remember(settings(options), rows, cache.base)
    run(rows, dict(options, pose_cap=3), cache)
    cache.bind(rows, 1)
    changed = dict(options, fit_count=7)
    metrics = {}
    actual = cache.try_fit(rows, 1, settings(changed), NS(matches=lambda records, cancel: True),
                           NS(is_cancelled=lambda: False), metrics)
    assert metrics["reason"] == "fit_only"
    from otis_culling.culling.keep_budget import apply_keep_budget
    from tests.test_keep_pose_logic import by_sharpness
    expected = deepcopy(rows)
    apply_keep_budget(expected, settings(changed), rank=by_sharpness)
    assert pb.choices(actual) == pb.choices(expected)
