"""PERF-01 witnesses for safe refilter and Try cache reuse."""

from copy import deepcopy
from types import SimpleNamespace

import numpy as np

from otis_culling.culling import keep_budget as kb
from otis_culling.culling import keep_series as ks
from otis_culling.culling import preview_budget as pb
from otis_culling.domain.settings import KEEP_BUDGET_DEFAULTS_V9
from otis_culling.workflows import reclassification_evidence as evidence
from tests.test_keep_pose_logic import by_sharpness, settings
from tests.unit.test_budget_preview import album


def test_warm_fit_reuses_feature_evidence_without_reclassification(monkeypatch):
    rows = album()
    rows[6].decision.override = False
    options = dict(KEEP_BUDGET_DEFAULTS_V9, enabled=True, fit_mode="count", fit_count=4)
    cache = pb.PreviewBudget("phase2")
    feature_calls = []

    monkeypatch.setenv("OTIS_DINO_WORKERS", "1")
    monkeypatch.setattr(pb, "_model_ready", lambda: True)
    monkeypatch.setattr(ks, "_open_dino", lambda: object())
    monkeypatch.setattr(
        ks,
        "_subject_cls",
        lambda session, rgb, box: feature_calls.append(box)
        or np.array([1.0, 0.0], dtype=np.float32),
    )
    monkeypatch.setattr(evidence, "source_stat_matches_saved", lambda row: True)

    with pb.preview_scope(cache):
        kb.apply_keep_budget(deepcopy(rows), settings(options), rank=by_sharpness)
    cache.bind(rows, 1)
    target = settings(dict(options, fit_count=9))
    scope = SimpleNamespace(matches=lambda records, cancel: True)
    cancel = SimpleNamespace(is_cancelled=lambda: False)
    metrics = {}
    feature_calls.clear()

    result = cache.try_fit(deepcopy(rows), 1, target, scope, cancel, metrics)
    assert metrics["hit"] is True
    assert metrics["reason"] == "fit_only"
    assert feature_calls == []
    expected = deepcopy(rows)
    kb.apply_keep_budget(expected, target, rank=by_sharpness)
    assert pb.choices(result) == pb.choices(expected)


def test_copy_records_preserves_aliases_and_isolates_mutable_evidence():
    from otis_culling.culling.evidence_copy import copy_records

    rows = album()[:2]
    shared = [{"values": [1, 2.5, None, True], "nested": ({"x": []},)}]
    rows[0].quality_evidence["sample"] = rows[1].face_evidence["sample"] = shared
    result = copy_records(rows)
    assert result == deepcopy(rows)
    sample = result[0].quality_evidence["sample"]
    assert sample is result[1].face_evidence["sample"]
    sample[0]["values"].clear()
    sample[0]["nested"][0]["x"].append(1)
    assert len(shared[0]["values"]) == 4
    assert not shared[0]["nested"][0]["x"]


def test_summary_measures_once_and_still_reports_blur(monkeypatch):
    from otis_culling.media import subject_quality as sq
    row = SimpleNamespace(quality_evidence={"subject_roles_v5": {"f": {"role": "PRIMARY"}}},
                          face_evidence={"face_observations": [
                              {"face_id": "f", "face_region": [.1, .1, .2, .2]}]})
    calls = []

    def measure(record):
        calls.append(record)
        return {"subjects": {"f": {"focus": {"state": "VALID", "value": .001}}}}

    monkeypatch.setattr(sq, "measure_subject_quality", measure)
    summary = sq.subject_quality_summary(row, SimpleNamespace(blur_sensitivity=50))
    assert summary["subjects"]["f"]["defects"] == ["BLUR"]
    assert len(calls) == 1


def test_mask_center_matches_inclusive_pixel_bounds():
    from otis_culling.culling.shoot_background_v3 import _mask_center
    mask = np.zeros((140, 170), dtype=bool)
    assert _mask_center(mask) is None
    mask[1, 2] = mask[122, 142] = True
    assert _mask_center(mask) == (72, 61.5)
    assert _mask_center(mask.T) == (61.5, 72)


def test_spread_rejects_lines_and_counts_supported_quadrants():
    from otis_culling.culling.shoot_background_v3 import _spread
    mask = np.zeros((40, 40), dtype=bool)
    mask[3, :] = True
    points = [(1, 3), (38, 3), (1, 30), (38, 30)]
    assert _spread(points, mask) == 0
    mask[30, :] = True
    assert _spread(points, mask) == 4


def test_subject_histograms_are_isolated_even_with_legacy_entries():
    from otis_culling.media.subject_quality import _copy_subjects
    hist = [0, 5, 7]
    legacy = [{"value": 3}]
    raw = {"f": {"exposure": {"luma_histogram": hist}, "regions": {
        "eye": {"luma_histogram": hist}, "mouth": {"luma_histogram": legacy}}}}
    result = _copy_subjects(raw)["f"]
    assert result == raw["f"]
    assert result["exposure"]["luma_histogram"] is result["regions"]["eye"]["luma_histogram"]
    result["exposure"]["luma_histogram"][0] = 9
    result["regions"]["mouth"]["luma_histogram"][0]["value"] = 4
    assert hist[0] == 0 and legacy[0]["value"] == 3


def test_parallel_cache_reads_keep_order_and_direct_fallback():
    from threading import Barrier
    from otis_culling.workflows.reclassify import _cached_thumbnails
    barrier = Barrier(2, timeout=5)

    def get(asset, fingerprint, direct):
        if asset < 2 and not direct:
            barrier.wait()
        if asset == 2:
            raise OSError()
        return None if asset == 1 and not direct else bytes([asset])

    rows = [(SimpleNamespace(asset=i), {}) for i in range(10)]
    result = list(_cached_thumbnails(SimpleNamespace(get_analysis=get), rows, None, parallel=True))
    assert [row.asset for row, _, _ in result] == list(range(10))
    assert [png for _, _, png in result] == [bytes([i]) if i != 2 else None for i in range(10)]


def test_pair_extracts_in_parallel_but_reads_previews_on_owner(monkeypatch):
    from contextvars import ContextVar
    from threading import Barrier, get_ident
    from otis_culling.culling import lean_pair_v10 as lp
    rows = [SimpleNamespace(asset=SimpleNamespace(asset_id=i)) for i in range(2)]
    evidence = lp.LeanPairEvidence(rows, None, SimpleNamespace(cached_only=True), 2)
    trace = ContextVar("trace")
    trace.set("preview")
    owner = get_ident()
    barrier = Barrier(2, timeout=5)

    def read(row):
        assert get_ident() == owner
        return bytes([row.asset.asset_id])

    def extract(row, png):
        barrier.wait()
        assert trace.get(None) == "preview"
        return png

    monkeypatch.setattr(lp, "extract_background", extract)
    monkeypatch.setattr(evidence, "stored_preview", read)
    assert evidence._pair_features(*rows) == (bytes([0]), bytes([1]))
    assert evidence._pair_features(*rows) == (bytes([0]), bytes([1]))
    assert list(evidence.features) == [0, 1]
    assert evidence.orb_stats["extracts"] == evidence.orb_stats["hits"] == 2


def test_cancelled_thumbnail_batch_stops_before_next_batch():
    import pytest
    from otis_culling.sources.fingerprints import FingerprintCancelled
    from otis_culling.workflows.reclassify import _cached_thumbnails

    seen = []
    def read(asset, fingerprint, direct):
        seen.append(asset)
        return b"cached"

    rows = [(SimpleNamespace(asset=i), {}) for i in range(24)]
    with pytest.raises(FingerprintCancelled):
        list(_cached_thumbnails(SimpleNamespace(get_analysis=read), rows,
                                lambda: bool(seen), parallel=True))
    assert seen and max(seen) < 8
