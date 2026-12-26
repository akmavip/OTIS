"""Targeted V10 timing, fit and source routing without GUI or user albums."""
import sqlite3

import pytest

from otis_culling.core import CullingSettings
from otis_culling.culling import keep_budget as kb, keep_series, lean_retrieval_v10 as retrieval
from otis_culling.domain.settings import validate_decision_policy
from otis_culling.otis_profiles import (
    FACTORY, ProfileStore, delivery_enabled, enable_raw_quality_revision, factory_snapshot,
    raw_quality_revision_enabled, snapshot_settings,
)
from otis_culling.workflows.stream_analysis import source_roots
from tests.test_keep_pose_logic import FakeEncoder, by_sharpness, kept, rec


def store():
    return ProfileStore(sqlite3.connect(":memory:"), CullingSettings(), enable_shoot_v4=True)


def test_v10_timing_boundaries(monkeypatch):
    values = [1, 11, 21, 31, 32, 43, 44, None]
    features = {str(i): retrieval.Feature(str(i), str(i), t, ("cam",) if t else None,
                                         ("folder",), "scene", 0, (), None)
                for i, t in enumerate(values)}
    monkeypatch.setattr(retrieval, "eligible", lambda r: True)
    monkeypatch.setattr(retrieval, "features", lambda key, reader: features[key])
    original = retrieval.retrieve(features)
    assert ("3", "4") in original.pairs and ("4", "5") in original.pairs
    limits = dict(context_gap_s=10, context_max_span_s=30)
    result = retrieval.retrieve(features, time_limits=limits)
    assert ("0", "1") in result.pairs and ("2", "3") in result.pairs
    assert ("5", "6") in result.pairs
    groups = ["a", "a", "a", "a", "b", "c", "c", "d"]
    assert all(groups[int(a)] == groups[int(b)] for a, b in result.pairs)
    assert len(result.deep_pairs) <= 2 * len(features)


def test_independent_v10_range_and_time(monkeypatch):
    s = store()
    base = s.snapshot(FACTORY, "less_review")
    key = s.save(base, "Timed", copy=True)
    draft = s.snapshot(key, "less_review")
    draft["shoot_options"].update(limit_context_time=True, context_gap_s=12, context_max_span_s=60)
    draft["keep_budget"].update(enabled=True, fit_mode="range", target_min_percent=35, target_max_percent=40)
    s.save(draft, "Timed")
    saved = s.snapshot(key, "less_review")
    assert saved["delivery_selector_version"] == 4
    assert saved["shoot_options"] == draft["shoot_options"]
    assert s.snapshot(FACTORY, "less_review") == base
    monkeypatch.setattr(keep_series, "SubjectEncoder", FakeEncoder)
    rows = [rec(f"p{i}", i * 3600, sharp=100 - i) for i in range(20)]
    settings = snapshot_settings(CullingSettings(workflow_version=3), saved)
    summary = kb.apply_keep_budget(rows, settings, rank=by_sharpness)
    assert (summary["range_lo"], summary["range_hi"], len(kept(rows))) == (7, 8, 8)
    assert "35–40%" in kb.budget_status(rows)
    for field, changes in (("keep_budget", dict(target_min_percent=41)),
                           ("shoot_options", dict(context_gap_s=61)),
                           ("shoot_options", dict(limit_context_time=1))):
        with pytest.raises(ValueError):
            validate_decision_policy(dict(saved, **{field: dict(saved[field], **changes)}))


@pytest.mark.parametrize("legacy", [True, False])
def test_upgrade_keeps_history(legacy):
    s = store()
    old = factory_snapshot("less_review", include_delivery=legacy)
    key = s.save(old, "Old", copy=True)
    prior = s.snapshot(key, "less_review")
    upgraded = s.upgrade_delivery(prior)
    assert s.snapshot(key, "less_review") == prior
    assert upgraded["delivery_selector_version"] == 4
    assert upgraded["params"] == prior["params"]
    s.save(upgraded, "Old")
    assert s.snapshot(key, "less_review")["keep_budget"] == upgraded["keep_budget"]


@pytest.mark.parametrize("jpg,raw", [(True, False), (True, True), (False, True)])
def test_source_modes_use_same_v10_revision(tmp_path, jpg, raw):
    mode = "JPG_PLUS_RAW" if jpg else "RAW_ONLY"
    for folder in ("jpg", "raw"):
        (tmp_path / folder).mkdir()
    roots = source_roots(tmp_path / "jpg" if jpg else None, tmp_path / "raw" if raw else None, mode)
    assert bool(roots.jpg_root) == jpg and bool(roots.raw_root) == raw
    s = store()
    key = s.save(s.snapshot(FACTORY, "less_review"), "New", copy=True)
    settings = snapshot_settings(CullingSettings(workflow_version=3, source_mode=mode),
                                 s.snapshot(key, "less_review"))
    run = enable_raw_quality_revision(settings)
    assert delivery_enabled(run) and raw_quality_revision_enabled(run)
    assert run.decision_policy["delivery_selector_version"] == run.decision_policy["raw_quality_version"] == 4


def test_v10_summary_uses_profile_limits(monkeypatch):
    from otis_culling.culling import lean_selector_v10 as selector
    policy = store().snapshot(FACTORY, "less_review")
    policy["keep_budget"].update(target_min_percent=32, target_max_percent=42)
    policy["shoot_options"].update(limit_context_time=True, context_gap_s=15)
    events = {}
    monkeypatch.setattr(selector.timing, "mark", lambda event, **kw: events.update({event: kw}))
    selector.apply_shoot_selector_v10([], snapshot_settings(CullingSettings(workflow_version=3), policy))
    summary = events["DELIVERY_SELECTION_SUMMARY"]
    assert (summary["target_min"], summary["target_max"]) == (32, 42)
    assert summary["limit_context_time"] and summary["context_gap_s"] == 15
