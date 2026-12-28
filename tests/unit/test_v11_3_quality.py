"""Scoped V11.3 RAW quality contracts using isolated images and candidate rows."""
from dataclasses import replace
from io import BytesIO
from types import SimpleNamespace

import cv2
import numpy as np
from PIL import Image

from otis_culling.core import disposition
from test_v10_lean_culling import rows4, settings4
from v3_records import photo


def _png(frame):
    data = BytesIO()
    Image.fromarray(frame).save(data, format="PNG")
    return data.getvalue()


def test_severe_raw_motion_requires_corroborated_regions(tmp_path):
    from otis_culling.culling.decision_policy import evaluate
    from otis_culling.media.motion_blur import confirm_severe_raw_motion, measure_severe_raw_motion
    from otis_culling.otis_profiles import enable_raw_quality_revision

    direction = np.tile(np.array([44, 44, 62, 116, 169, 190, 190, 161, 105, 59], dtype=np.uint8), 45)
    frame = np.broadcast_to(direction[:, None], (450, 330)).copy()
    global_focus = {"laplacian_variance": 14.4474, "gray_std": 55.5, "local_structure_std": 12.55}
    motion = {"ratio": 1.1312, "angle": 90, "laplacian": 11.189}
    evidence = measure_severe_raw_motion(_png(frame), global_focus, motion)
    assert evidence is not None and evidence["supporting_regions"] >= 4
    rng = np.random.default_rng(231)
    isotropic = cv2.GaussianBlur(rng.integers(0, 255, (450, 330), np.uint8), (0, 0), 4)
    assert measure_severe_raw_motion(_png(isotropic), global_focus, motion) is None
    assert measure_severe_raw_motion(_png(frame), dict(global_focus, laplacian_variance=84), motion) is None
    assert measure_severe_raw_motion(_png(frame), global_focus, dict(motion, angle=0)) is None
    source = cv2.cvtColor(cv2.resize(frame, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST),
                          cv2.COLOR_GRAY2RGB)
    assert confirm_severe_raw_motion(source, 90)["supporting_regions"] >= 4
    assert confirm_severe_raw_motion(source, 0) is None

    old = replace(settings4(), source_mode="RAW_ONLY")
    active = enable_raw_quality_revision(old)
    record = photo(tmp_path, "fixture.arw")
    record.asset.media_type = "RAW"
    record.eye_status = "NO_FACE"
    record.face_count = 0
    record.face_evidence = {"face_observations": []}
    record.quality_evidence.update(
        severe_raw_motion=confirm_severe_raw_motion(source, 90), variant_observation={"status": "MEASURED", "people": []},
    )
    evaluate(record, old)
    assert disposition(record) == "keep"
    evaluate(record, active)
    assert disposition(record) == "reject"
    assert record.quality_evidence["policy_result"]["winning"] == "MOTION_BLUR"
    record.decision.override = True
    assert disposition(record) == "keep"
    record.decision.override = None
    record.quality_evidence["variant_observation"]["people"] = [{"region": [0, 0, .5, .5]}]
    evaluate(record, active)
    assert disposition(record) == "keep"
    record.quality_evidence["variant_observation"]["people"] = []
    # v11.19 T4 / v11.20: revision 4 applies to every source mode; a revision 2 run stays RAW-only.
    assert active.decision_policy["raw_quality_version"] == 4  # v11.20
    evaluate(record, replace(active, source_mode="JPG_PLUS_RAW"))
    assert disposition(record) == "reject"
    v2 = replace(active, decision_policy=dict(active.decision_policy, raw_quality_version=2))
    evaluate(record, replace(v2, source_mode="JPG_PLUS_RAW"))
    assert disposition(record) == "keep"
    evaluate(record, v2)
    assert disposition(record) == "reject"
    record.asset.media_type = "JPG"                       # JPG primary: revision 3 only
    evaluate(record, replace(active, source_mode="JPG_PLUS_RAW"))
    assert disposition(record) == "reject"
    evaluate(record, replace(v2, source_mode="JPG_PLUS_RAW"))
    assert disposition(record) == "keep"


def test_copied_profile_keeps_confirmed_raw_motion_with_or_without_saved_revisions(tmp_path):
    from otis_culling.culling.decision_policy import evaluate
    from otis_culling.media.motion_blur import severe_raw_motion_scope
    from otis_culling.otis_profiles import enable_raw_quality_revision, snapshot_settings

    original = replace(settings4(), source_mode="RAW_ONLY")
    active = enable_raw_quality_revision(original)
    draft = dict(original.decision_policy, id="qc-copy", custom_delivery_version=1)
    compatible = snapshot_settings(active, draft)
    assert compatible.decision_policy["raw_quality_version"] == 4
    assert compatible.decision_policy["context_review_version"] == 2
    # Historical runs may already have lost their revisions before this fix.
    copied = snapshot_settings(original, draft, refilter=True)
    assert "raw_quality_version" not in copied.decision_policy
    assert "context_review_version" not in copied.decision_policy
    row = photo(tmp_path, "shake.arw")
    row.asset.media_type = "RAW"
    row.eye_status = "NO_FACE"
    row.face_count = 0
    row.face_evidence = {"face_observations": []}
    evidence = dict(version=2, supporting_regions=4, angle=90)
    row.quality_evidence.update(severe_raw_motion=evidence, variant_observation=dict(status="MEASURED", people=[]))
    assert not severe_raw_motion_scope(row, copied)  # measuring new pixels still requires a frozen revision
    for settings in (active, compatible, copied, snapshot_settings(copied, draft)):
        evaluate(row, settings)
        assert disposition(row) == "reject"
        assert row.quality_evidence["policy_result"]["winning"] == "MOTION_BLUR"
    row.decision.override = True
    assert disposition(row) == "keep"
    row.decision.override = None
    copied.decision_policy["rules"]["MOTION_BLUR"]["enabled"] = False
    evaluate(row, copied)
    assert disposition(row) == "keep"


def test_copied_motion_rejects_only_confirmed_evidence_for_an_empty_raw_scene(tmp_path):
    from otis_culling.media.motion_blur import has_severe_raw_motion
    from otis_culling.otis_profiles import snapshot_settings

    original = replace(settings4(), source_mode="RAW_ONLY")
    draft = dict(original.decision_policy, id="qc-copy", custom_delivery_version=1)
    copied = snapshot_settings(original, draft)
    row = photo(tmp_path, "scene.arw")
    row.asset.media_type = "RAW"
    row.eye_status = "NO_FACE"
    row.face_count = 0
    row.face_evidence = {"face_observations": []}
    evidence = dict(version=2, supporting_regions=4, angle=90)
    row.quality_evidence["variant_observation"] = dict(status="MEASURED", people=[])
    for change in (dict(version=1), dict(version=True), dict(version=3), dict(supporting_regions=3),
                   dict(supporting_regions=10), dict(supporting_regions=4.0)):
        row.quality_evidence["severe_raw_motion"] = dict(evidence, **change)
        assert not has_severe_raw_motion(row, copied)
    row.quality_evidence["severe_raw_motion"] = evidence
    assert not has_severe_raw_motion(row, original)
    assert not has_severe_raw_motion(row, replace(copied, blur_sensitivity=0))
    assert not has_severe_raw_motion(row, replace(copied, decision_policy=dict(draft, raw_quality_version=1)))
    row.asset.media_type = "JPG"
    assert not has_severe_raw_motion(row, copied)
    row.asset.media_type = "RAW"
    row.face_count = 1
    assert not has_severe_raw_motion(row, copied)
    row.face_count = 0
    row.quality_evidence["variant_observation"]["people"] = [{"region": [0, 0, .5, .5]}]
    assert not has_severe_raw_motion(row, copied)


def test_direct_replacement_preserves_last_table_photo_and_legacy_dependencies(tmp_path):
    from otis_culling.culling.lean_pair_v10 import _table_surface_agrees
    from otis_culling.culling.lean_selector_v10 import _portrait_replacements, _improves_focus, _prioritize_nearby_groups
    from otis_culling.culling.lean_retrieval_v10 import canonical

    portrait_a, portrait_b, admitted_a, admitted_b, fallback, table = rows4(tmp_path, 6)
    fallback.quality_evidence.setdefault("burst_v3", {})["representative_fallback"] = {"version": 1}
    portrait_a.face_count = portrait_b.face_count = 1
    table.face_count = 5

    def pair(a, b):
        return canonical(a.asset.asset_id, b.asset.asset_id)

    original = (pair(admitted_a, admitted_b), pair(fallback, admitted_a))
    table_pair = pair(table, portrait_a)
    portrait_pair = pair(portrait_a, portrait_b)
    retrieval = SimpleNamespace(
        deep_pairs=original, pairs=(*original, table_pair, portrait_pair),
        local_pairs={table_pair, portrait_pair},
    )
    rows = (portrait_a, portrait_b, admitted_a, admitted_b, fallback, table)
    by_id = {row.asset.asset_id: row for row in rows}
    evidence = SimpleNamespace(subject_view=lambda row: SimpleNamespace(
        complete=True, static=False, intended_ids=("face-0",),
    ))
    replacements = _portrait_replacements(retrieval, by_id, evidence, lambda: False)
    assert replacements == {portrait_pair}
    assert table_pair not in replacements and original[1] not in replacements
    assert not _improves_focus({"focus": [.32, .25]})
    assert not _improves_focus({"focus": [.32, .32]})
    assert not _improves_focus({})
    assert _improves_focus({"focus": [.25, .32]})
    for i, row in enumerate(rows):
        row.asset.capture_clock = {"version": 1, "stream": "a"*64, "kind": "UTC", "seconds": 1800000000 + i}
    priority, added = _prioritize_nearby_groups(retrieval, by_id, evidence, lambda: False)
    assert added == {portrait_pair} and len(priority) == len(original)
    rng = np.random.default_rng(41)
    pixels = cv2.resize(rng.integers(0, 255, (100, 150, 3), np.uint8), (450, 300))
    mask = np.full(pixels.shape[:2], 255, np.uint8)
    src = SimpleNamespace(preview=pixels, mask=mask)
    transform = np.eye(2, 3, dtype=np.float32)
    assert _table_surface_agrees(src, src, transform)
    changed = pixels.copy()
    changed[150:270] = np.roll(changed[150:270], 80, axis=1)
    assert not _table_surface_agrees(src, SimpleNamespace(preview=changed, mask=mask), transform)
