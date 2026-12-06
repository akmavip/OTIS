"""Non-Qt logic tests for v11.5 banquet table coverage rescue."""
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from otis_culling.core import policy_disposition
from otis_culling.culling import table_coverage as tc

PROFILE = {"id": "otis", "mode": "less_review", "policy_version": 1,
           "version": 1, "delivery_selector_version": 4}
SETTINGS = SimpleNamespace(
    workflow_version=3, blur_sensitivity=50,
    decision_policy={"id": "otis", "mode": "less_review",
                     "delivery_selector_version": 4})


def face(fid, cx, cy, width_px, eye="OPEN"):
    w = width_px / 4000.0
    return {"face_id": fid, "face_region": [cx - w / 2, cy - w / 2, w, w],
            "face_width_px": width_px, "validity": "VALID",
            "significance": "SUBJECT", "eye_status": eye,
            "posed_closed": False, "normalized_face_blur": 0.20}


def table_faces(closed=()):
    faces = []
    for i in range(8):
        cx = 0.15 + 0.1 * i
        cy = 0.35 + (0.4 if i % 2 else 0.0)
        width = 40 + 10 * i
        faces.append(face(f"face-{i}", cx, cy, width,
                          eye="CLOSED" if f"face-{i}" in closed else "OPEN"))
    return faces


def standing_faces():
    return [face(f"face-{i}", 0.15 + 0.1 * i, 0.45, 100 + (i % 3) * 5)
            for i in range(8)]


def record(asset_id, seconds, faces, action="reject", winning="EYES_CLOSED",
           rules=None, override=None):
    if rules is None:
        rules = [] if action == "keep" else [
            {"code": winning, "applies": True, "sufficient": True,
             "enabled": True, "action": "reject"}]
    decision = SimpleNamespace(asset_id=asset_id, override=override,
                               issues=set(), auto_keep=(action == "keep"),
                               group_id=None, machine_rank=None, reason_codes=[])
    quality = {"policy_result": {"profile": dict(PROFILE), "action": action,
                                 "winning": winning, "rules": rules},
               "burst_v3": {}}
    asset = SimpleNamespace(
        asset_id=asset_id, root="root", path=Path("root") / f"{asset_id}.ARW",
        capture_clock={"version": 1, "seconds": float(seconds) + 1_700_000_000.0,
                       "stream": "s" * 64, "kind": "LOCAL"})
    return SimpleNamespace(asset=asset, status="OK", decision=decision,
                           face_evidence={"face_observations": faces},
                           quality_evidence=quality, diagnostics=[])


def test_detector_distinguishes_table_from_standing():
    assert tc.is_table_photo(record("A", 0, table_faces()))
    assert not tc.is_table_photo(record("B", 0, standing_faces()))
    assert not tc.is_table_photo(record("C", 0, table_faces()[:4]))


def test_wrapper_transparent_without_marker():
    rec = record("A", 0, table_faces())
    assert policy_disposition(rec.status, rec.decision, rec.quality_evidence) == (
        "reject", "EYES_CLOSED")
    rec.quality_evidence["table_coverage"] = {"version": 1, "cluster": "tc-x",
                                               "role": "member"}
    assert policy_disposition(rec.status, rec.decision, rec.quality_evidence) == (
        "reject", "EYES_CLOSED")


def test_rescued_marker_flips_to_review_but_override_wins():
    rec = record("A", 0, table_faces())
    rec.quality_evidence["table_coverage"] = {"version": 1, "cluster": "tc-x",
                                               "role": "rescued"}
    assert policy_disposition(rec.status, rec.decision, rec.quality_evidence) == (
        "review", "TABLE_COVERAGE_REVIEW")
    rec.decision.override = False
    assert policy_disposition(rec.status, rec.decision, rec.quality_evidence) == (
        "reject", "MANUAL")


def test_guest_edge_marker_requires_sole_edge_rule():
    rules = [{"code": "EDGE_INTRUDER", "applies": True, "sufficient": True,
              "enabled": True, "action": "reject"}]
    rec = record("A", 0, table_faces(), winning="EDGE_INTRUDER", rules=rules)
    rec.quality_evidence["table_coverage"] = {"version": 1, "cluster": "tc-x",
                                               "role": "guest_edge"}
    assert policy_disposition(rec.status, rec.decision, rec.quality_evidence) == (
        "keep", "TABLE_COVERAGE_GUEST_EDGE")
    rec.quality_evidence["policy_result"]["rules"] = rules + [
        {"code": "BLUR", "applies": True, "sufficient": True,
         "enabled": True, "action": "reject"}]
    assert policy_disposition(rec.status, rec.decision, rec.quality_evidence) == (
        "reject", "EDGE_INTRUDER")


def test_apply_rescues_best_of_all_rejected_table_cluster():
    recs = [record("A", 0, table_faces(closed={"face-3"})),
            record("B", 30, table_faces(closed={"face-3", "face-4"})),
            record("C", 60, table_faces(closed={"face-3"}))]
    summary = tc.apply_table_coverage(recs, SETTINGS)
    assert summary["clusters"] == 1 and len(summary["rescued"]) == 1
    rescued = [r for r in recs
               if r.quality_evidence.get("table_coverage", {}).get("role") == "rescued"]
    assert len(rescued) == 1
    assert rescued[0].quality_evidence["policy_result"]["final_action"] == "review"
    assert rescued[0].quality_evidence["policy_result"]["final_reason"] == (
        "TABLE_COVERAGE_REVIEW")


def test_apply_no_rescue_when_coverage_exists():
    recs = [record("A", 0, table_faces(closed={"face-3"})),
            record("B", 30, table_faces(), action="keep",
                   winning="NO_CONFIRMED_DEFECT"),
            record("C", 60, table_faces(closed={"face-3"}))]
    summary = tc.apply_table_coverage(recs, SETTINGS)
    assert summary["rescued"] == []


def test_apply_ignores_non_table_photos():
    recs = [record("A", 0, standing_faces()),
            record("B", 30, standing_faces()),
            record("C", 60, standing_faces())]
    summary = tc.apply_table_coverage(recs, SETTINGS)
    assert summary["clusters"] == 0 and summary["rescued"] == []
    assert all("table_coverage" not in r.quality_evidence for r in recs)


def test_guest_edge_confirmed_by_vector_match():
    edge_rules = [{"code": "EDGE_INTRUDER", "applies": True, "sufficient": True,
                   "enabled": True, "action": "reject"}]
    edge_faces = table_faces() + [face("face-edge", 0.97, 0.5, 60)]
    edge = record("A", 0, edge_faces, winning="EDGE_INTRUDER", rules=edge_rules)
    edge.quality_evidence["edge_regions"] = [
        {"code": "EDGE_INTRUDER", "status": "CONFIRMED", "region": "face",
         "object_id": "face-edge"}]
    sibling = record("B", 30, table_faces() + [face("face-9", 0.5, 0.5, 60)],
                     action="keep", winning="NO_CONFIRMED_DEFECT")
    vec = np.ones(128, dtype="<f4")
    vectors = {"A": {"face-edge": vec}, "B": {"face-9": vec}}

    class FakeIdentity:
        def collect(self, rec, requested_face_ids=None):
            return dict(vectors.get(rec.asset.asset_id, {}))

    summary = tc.apply_table_coverage([edge, sibling], SETTINGS, FakeIdentity())
    assert summary["guest_edge"] == ["A"]
    assert edge.quality_evidence["table_coverage"]["role"] == "guest_edge"
    assert edge.quality_evidence["policy_result"]["final_action"] == "keep"


def test_stale_marker_is_stripped():
    rec = record("A", 0, standing_faces())
    rec.quality_evidence["table_coverage"] = {"version": 1, "cluster": "tc-old",
                                              "role": "rescued"}
    tc.apply_table_coverage([rec], SETTINGS)
    assert "table_coverage" not in rec.quality_evidence
