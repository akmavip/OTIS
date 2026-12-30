"""Synthetic Studio snapshots, no GUI or owner data."""
from copy import deepcopy
from dataclasses import replace
import sqlite3

import pytest

from otis_culling.core import CullingSettings, PhotoAsset, PhotoDecision, record_outcome
from otis_culling.desktop.review_filters import indexed_photo
from otis_culling.engine import PhotoAnalysis
from otis_culling.otis_profiles import FACTORY, ProfileStore, enable_raw_quality_revision, snapshot_settings
from otis_culling.sources.fingerprints import FingerprintCancelled
from otis_culling.sources.verification import require_evidence_mode, require_same_mode
from otis_culling.workflows.reserve_release import only_disable_budget, release_reserves


def test_budget_switch_only():
    cfg = CullingSettings(workflow_version=3)
    db = sqlite3.connect(":memory:")
    store = ProfileStore(db, cfg, enable_shoot_v4=True)
    gu = store.snapshot(FACTORY, "less_review")
    initial = enable_raw_quality_revision(snapshot_settings(cfg, gu))
    gu["keep_budget"]["enabled"] = False
    target = snapshot_settings(initial, gu, refilter=True)
    assert only_disable_budget(initial, target)
    assert not only_disable_budget(initial, initial)
    assert not only_disable_budget(target, initial)
    assert not only_disable_budget(initial, replace(target, blur_sensitivity=20))
    assert not only_disable_budget(initial, replace(target, verify_images=False))
    assert not only_disable_budget(initial, replace(target, workflow_version=2))
    assert not only_disable_budget(initial, replace(target, studio_pitch_deg=8.5))
    assert not only_disable_budget(initial, replace(target, decision_policy=None))
    draft = deepcopy(target)
    draft.decision_policy["name"] += " (draft)"
    assert only_disable_budget(initial, draft)
    draft.decision_policy["shoot_options"]["solo_cap"] = 99
    assert not only_disable_budget(initial, draft)
    db.close()


def sample(root, i, action="keep", **extra):
    key = str(i)
    row = PhotoAnalysis(PhotoAsset(key, root / key, root, key), PhotoDecision(key),
                        status="OK", workflow_version=3)
    row.quality_evidence = dict(
        policy_result=dict(action=action, winning="TEST", profile=dict(delivery_selector_version=4)),
        keep_budget_summary_v6={"version": 9},
        keep_budget_v6=dict(version=9, role="reserve", cause="RANGE", signal="OVER"))
    row.quality_evidence.update(extra)
    return row


def test_only_gallery_reserves_change(tmp_path):
    rows = [sample(tmp_path, i) for i in range(9)]
    rows[1].decision.override = True
    rows[2].decision.override = False
    rows[3].quality_evidence["merge_protected"] = True
    rows[4].quality_evidence["keep_budget_v6"]["cause"] = "POSE"
    rows[4].quality_evidence["policy_result"]["profile"]["cautious_review_version"] = 1
    rows[5] = sample(tmp_path, 5, "reject", keep_budget_v6=dict(
        version=9, role="keep", cause="RANGE", signal="ADD"))
    rows[6] = sample(tmp_path, 6, "reject")
    rows[7].quality_evidence["source_requires_reanalysis"] = True
    rows[8].quality_evidence["keep_budget_v6"]["cause"] = "MOMENT"
    before = deepcopy(rows)
    categories = [indexed_photo(row).category for row in rows]
    assert categories == ["RESERVE", "KEEP", "REJECT", "REVIEW", "REVIEW",
                          "KEEP", "REJECT", "", "RESERVE"]
    result, count = release_reserves(rows, lambda: False)
    assert count == 2 and rows == before
    assert [indexed_photo(row).category for row in result] == [
        "KEEP" if c == "RESERVE" else c for c in categories]
    assert all("keep_budget_summary_v6" not in r.quality_evidence for r in result)
    assert [r.decision for r in result] == [r.decision for r in before]
    assert record_outcome(result[0]) and record_outcome(result[5])
    assert result[0].quality_evidence["policy_result"]["final_action"] == "keep"
    assert release_reserves(result, lambda: False)[1] == 0
    with pytest.raises(FingerprintCancelled):
        release_reserves(rows, lambda: True)


def test_release_snapshot_roundtrip(tmp_path):
    from types import SimpleNamespace
    from otis_culling.storage.session_catalog import SessionCatalog
    from otis_culling.workflows.verified_apply import ApplyState, commit_preview
    from otis_culling.sources.fingerprints import capture_source_fingerprints
    from otis_culling.workflows.reclassification_evidence import source_matches_saved

    catalog = SessionCatalog(tmp_path / "test.db")
    root = tmp_path / "raw"
    root.mkdir()
    try:
        cfg = CullingSettings(workflow_version=3, source_mode="RAW_ONLY")
        store = ProfileStore(catalog.connection, cfg, enable_shoot_v4=True)
        gu = store.snapshot(FACTORY, "less_review")
        initial = enable_raw_quality_revision(snapshot_settings(cfg, gu))
        rows = [sample(root, i) for i in range(3)]
        for i, row in enumerate(rows):
            path = root / f"{i}.arw"
            path.write_bytes(b"synthetic")
            row.asset = replace(row.asset, path=path, relative_path=path.name, media_type="RAW")
            row.source_fingerprints = capture_source_fingerprints([path])
            row.decision.override = (None, True, False)[i]
        entry = catalog.record_run(None, root, source_mode="RAW_ONLY", records=rows, settings=initial)
        _, original, previous = catalog.load_run_snapshot(entry.run_id)
        gu["keep_budget"]["enabled"] = False
        target = snapshot_settings(previous, gu, refilter=True)
        assert only_disable_budget(previous, target)
        scope = SimpleNamespace(jpg_folder=None, raw_folder=root)
        state = ApplyState.capture(entry.run_id, 1, scope, previous, gu, (), original)
        cancel = iter([False, True])
        with pytest.raises(FingerprintCancelled):
            release_reserves(original, lambda: next(cancel))
        result, n = release_reserves(original, lambda: False)
        assert n == 1
        assert indexed_photo(catalog.load_run(entry.run_id)[0]).category == "RESERVE"
        result[1].decision.override = False
        assert original[1].decision.override is True
        result, _ = release_reserves(original, lambda: False)
        commit_preview(catalog, state, state, result, target)
        with pytest.raises(ValueError):
            commit_preview(catalog, state, state, result, target)
        _, restored, settings = catalog.load_run_snapshot(entry.run_id)
        assert settings.decision_policy["keep_budget"]["enabled"] is False
        assert [indexed_photo(r).category for r in restored] == ["KEEP", "KEEP", "REJECT"]
        assert [r.decision.override for r in restored] == [None, True, False]
        assert [r.decision.revision for r in restored] == [r.decision.revision + 1 for r in original]
        for r in restored[1:]:
            r.decision.override = None
            assert indexed_photo(r).category != "RESERVE"
        assert source_matches_saved(restored[0])
        restored[0].asset.path.write_bytes(b"changed")
        assert not source_matches_saved(restored[0])
    finally:
        catalog.connection.close()


def test_release_copy_scope(tmp_path):
    from otis_culling.desktop.review_filters import (
        ReviewFilterIndex, VARIANT_KEY, batch_variant_mask, eligible_keep_ids,
        reset_keep_exclusions, select_export_records, variant_mask,
    )

    rows = [sample(tmp_path, i) for i in range(5)]
    before = ReviewFilterIndex()
    for i, row in enumerate(rows):
        if i < 3:
            row.quality_evidence.pop("keep_budget_v6")
        if i != 4:
            row.quality_evidence["burst_v3"] = {"state": "VARIANT"}
        before.update(row)
    local = variant_mask(set(), {"0", "1", "2"}, {"0"}, included=False)
    batch = batch_variant_mask(before, "ALL", {"1", "2", "3"}, local)
    assert eligible_keep_ids(before, local) == {"1", "2"}
    assert not eligible_keep_ids(before, batch)
    result, count = release_reserves(rows, lambda: False)
    after = ReviewFilterIndex()
    for row in result:
        after.update(row)
    assert count == 2
    for mask, expected in ((local, {"1", "2", "3", "4"}), (batch, {"3", "4"}),
                           ({VARIANT_KEY}, {"4"}), (reset_keep_exclusions(batch), set("01234"))):
        assert eligible_keep_ids(after, mask) == expected
        selected = select_export_records(result, keep=True, excluded_keys=mask, expected_keep_ids=expected)
        assert {row.asset.asset_id for row in selected} == expected
    with pytest.raises(ValueError):
        select_export_records(result, keep=True, excluded_keys=batch, expected_keep_ids={"4"})


@pytest.mark.parametrize("strong", [False, True])
def test_mixed_modes_blocked_before_io(tmp_path, strong):
    row = sample(tmp_path, 0)
    roots = () if strong else (str(tmp_path), None)
    row.asset.fast_roots = roots
    row.source_fingerprints = {str(row.asset.path): {"sha256": "a"*64} if strong else
                               dict(kind="fast-v1", roots=roots, cache_key="fast-v1:" + "a"*64)}
    require_evidence_mode([row], strong)
    with pytest.raises(ValueError):
        require_evidence_mode([row], not strong)
    with pytest.raises(ValueError):
        require_same_mode(CullingSettings(verify_images=strong), not strong)
    row.asset.preview_roots = (str(tmp_path), None)
    with pytest.raises(ValueError):
        require_evidence_mode([row], strong)
    with pytest.raises(ValueError):
        require_evidence_mode([sample(tmp_path, 1)], strong)
