"""v11.20: RAW crop/half frame, quality version 4, batched observation writes, max-resources planner."""
from types import SimpleNamespace

import numpy as np
import pytest


def _sizes(**kw):
    base = dict(width=7168, height=5120, crop_left_margin=12, crop_top_margin=8,
                crop_width=7008, crop_height=4672, flip=0)
    base.update(kw)
    return SimpleNamespace(**base)


def test_raw_crop_box_full_and_half():
    from otis_culling.analysis import raw_crop_box
    assert raw_crop_box(_sizes(), (5120, 7168, 3)) == (8, 12, 4680, 7020)
    assert raw_crop_box(_sizes(), (2560, 3584, 3)) == (4, 6, 2340, 3510)


def test_raw_crop_box_missing_or_invalid_crop_returns_full_frame():
    from otis_culling.analysis import raw_crop_box
    assert raw_crop_box(_sizes(crop_width=0), (5120, 7168, 3)) == (0, 0, 5120, 7168)
    assert raw_crop_box(_sizes(crop_left_margin=7000, crop_width=7008), (5120, 7168, 3)) == (0, 0, 5120, 7168)
    assert raw_crop_box(SimpleNamespace(width=100, height=50), (50, 100, 3)) == (0, 0, 50, 100)


def test_raw_crop_box_portrait_flip_swaps_axes():
    from otis_culling.analysis import raw_crop_box
    # Crop box stays in sensor coordinates; rotation happens after crop.
    box = raw_crop_box(_sizes(flip=6), (5120, 7168, 3))
    top, left, bottom, right = box
    assert (bottom - top, right - left) == (4672, 7008)


def test_quality_version_4_inherits_revision_3():
    from otis_culling import otis_profiles as profiles
    assert profiles.RAW_QUALITY_VERSION == 4
    from dataclasses import replace
    from test_v10_lean_culling import settings4
    active = profiles.enable_raw_quality_revision(replace(settings4(), source_mode="RAW_ONLY"))
    assert active.decision_policy["raw_quality_version"] == 4
    assert profiles.raw_quality_revision_enabled(active)
    assert profiles.raw_quality_nearby(active)
    v3 = replace(active, decision_policy=dict(active.decision_policy, raw_quality_version=3))
    assert profiles.raw_quality_revision_enabled(v3)  # v3 runs keep their behaviour


def test_version_checks_include_4():
    import pathlib
    src = pathlib.Path(__file__).resolve().parents[2] / "src" / "otis_culling"
    for rel in ("culling/lean_selector_v10.py", "engine.py"):
        text = (src / rel).read_text(encoding="utf-8")
        assert "(2, 3, 4)" in text, rel
    motion = (src / "media/motion_blur.py").read_text(encoding="utf-8")
    assert "4: 2" in motion
    assert '== 3' not in motion.split("severe_raw_motion_scope")[1].split("def ")[0]


def test_observation_key_separates_raw_frame_version():
    from otis_culling.storage.analysis_checkpoints import AnalysisCheckpointStore
    import inspect
    source = inspect.getsource(AnalysisCheckpointStore.observation_key_for)
    assert "raw_frame" in source


def test_media_class_raw_suffix_for_half_frame():
    from otis_culling.performance.lane_profile import media_class
    asset = SimpleNamespace(media_type="RAW", path="x.ARW")
    import otis_culling.workflows.adaptive_prefetch as ap
    orig = ap.media_dimensions
    ap.media_dimensions = lambda a: (7008, 4672)
    try:
        assert media_class([asset]) == "RAW4-32"
    finally:
        ap.media_dimensions = orig


def test_plan_lanes_max_resources_mode():
    from otis_culling.performance.perf_planner import plan_lanes
    gib = 1024 ** 3
    total, available, cores = 16 * gib, 14 * gib, 14
    typical, spike = 650 * 1024 ** 2, int(1.1 * gib)
    balanced = plan_lanes(total, available, cores, typical, spike, mode="balanced")
    maximum = plan_lanes(total, available, cores, typical, spike, mode="max")
    legacy = plan_lanes(total, available, cores, typical, spike)
    assert balanced.workers <= 6
    assert maximum.workers >= balanced.workers
    assert maximum.workers <= cores - 2
    assert legacy.workers >= 1
    assert maximum.decode_threads >= 1 and maximum.onnx_threads >= 1
    assert balanced.decode_threads >= 1


def test_batched_observation_writes_one_transaction(tmp_path):
    from otis_culling.storage.analysis_checkpoints import AnalysisCheckpointStore
    from otis_culling.core import CullingSettings
    store = AnalysisCheckpointStore(tmp_path / "private" / "ckpt.db", tmp_path / "photos", None, CullingSettings(), "stub")
    try:
        keys = [f"{i:064x}" for i in range(5)]
        with store.batch_observations(size=32):
            for key in keys:
                assert store._put_observation_payload(key, {"v": 1})
        for key in keys:
            assert store.has_observation(key)
    finally:
        store.close()


def _frozen_session_settings():
    from dataclasses import replace
    from otis_culling import otis_profiles as profiles
    from test_v10_lean_culling import settings4
    return profiles.enable_raw_quality_revision(replace(settings4(), source_mode="RAW_ONLY"))


def test_snapshot_settings_preserves_session_raw_quality_freeze():
    from copy import deepcopy
    from otis_culling.otis_profiles import snapshot_settings
    active = _frozen_session_settings()
    draft = deepcopy(active.decision_policy)
    draft.pop("raw_quality_version")
    draft["params"]["blur_sensitivity"] = 80
    applied = snapshot_settings(active, draft)
    assert applied.decision_policy["raw_quality_version"] == 4
    assert applied.blur_sensitivity == 80  # the Gu edit still applies
    assert "raw_quality_version" not in draft  # profile-store payload is not mutated


def test_snapshot_settings_does_not_carry_freeze_across_identity():
    from copy import deepcopy
    from dataclasses import replace
    from otis_culling.otis_profiles import snapshot_settings
    active = _frozen_session_settings()
    draft = deepcopy(active.decision_policy)
    draft.pop("raw_quality_version")
    for changes in ({"id": "custom-profile"}, {"mode": "cautious"}, {"delivery_selector_version": 3}):
        other = replace(active, decision_policy=dict(active.decision_policy, **changes))
        assert "raw_quality_version" not in snapshot_settings(other, deepcopy(draft)).decision_policy


def test_snapshot_settings_ignores_invalid_session_freeze():
    from copy import deepcopy
    from dataclasses import replace
    from otis_culling.otis_profiles import snapshot_settings
    active = _frozen_session_settings()
    draft = deepcopy(active.decision_policy)
    draft.pop("raw_quality_version")
    for invalid in ("4", True, 99, None):
        broken = replace(active, decision_policy=dict(active.decision_policy, raw_quality_version=invalid))
        assert "raw_quality_version" not in snapshot_settings(broken, deepcopy(draft)).decision_policy
