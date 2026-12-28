"""Range fit may trade an alternate for a missing burst, never a protected slot."""
from otis_culling.culling.keep_budget import KEY6
from otis_culling.culling.range_coverage import exchanges
from tests.test_keep_range_hard_logic import row


def test_exchange(monkeypatch):
    a, b = row("a", "keep", "one"), row("b", "keep", "two")
    for i, r in enumerate((a, b)):
        r.asset.captured_at = i * 8
        r.face_count = 1
        r.color_signature = (100,) * 6
        r.face_evidence = dict(face_observations=[dict(face_region=[.3, .3, .2, .2], validity="VALID",
                                                       yaw=10, smile=.6)])
    x, y = [row(k, "reserve", "lost", cause="RANGE", signal="OVER", pose=k) for k in ("x", "y")]
    x.eye_status = y.eye_status = "OPEN"
    dependent = row("d", "reserve", "two", cause="POSE")
    dependent.quality_evidence[KEY6]["anchor_id"] = "b"
    spares = [row(k + "2", "reserve", "lost") for k in ("x", "y")]
    for r, k in zip(spares, ("x", "y")):
        r.quality_evidence["burst_v3"] = {"representative_id": k}
    monkeypatch.setattr("otis_culling.core.policy_disposition", lambda *_: ("reject", "SAME_MOMENT"))

    def pairs():
        return list(exchanges([a, b, x, y, dependent], spares, {"x": 1, "y": 2, "a": 3}, None, .05))

    assert pairs() == [(a, x)]
    x.eye_status = "UNKNOWN"
    assert pairs() == [(a, y)]
    a.quality_evidence["table_coverage"] = {}
    assert pairs() == []
    del a.quality_evidence["table_coverage"]
    a.decision.override = True
    assert pairs() == []
    a.decision.override = None
    a.face_evidence["face_observations"][0]["yaw"] = 46
    assert pairs() == []
    a.face_evidence["face_observations"][0]["yaw"] = 10
    spares.pop()
    assert pairs() == []


def test_table_slot_requires_only_peripheral_blur_and_two_sharp_subjects():
    from otis_culling.core import policy_disposition
    from otis_culling.culling.range_coverage import _peripheral_blur
    from tests.test_table_coverage_logic import record, table_faces

    faces = table_faces()
    r = record("visit", 1, faces, winning="BLUR")
    q = r.quality_evidence
    q["table_coverage"] = dict(version=1, role="member")
    q["subject_context"] = dict(face_ids=[f["face_id"] for f in faces])
    q["subject_roles_v5"] = {f["face_id"]: dict(role="PRIMARY") for f in faces}
    p = q["policy_result"]
    p["profile"]["context_review_version"] = 1
    p.update(context_review=["BLUR"], subject_regions=[dict(face_id="face-0", code="BLUR")])
    faces[0]["normalized_face_blur"] = .01
    faces[2]["visibility"] = {"nose": "CLEAR"}
    assert not _peripheral_blur(r, .05)
    faces[4]["visibility"] = {"nose": "CLEAR"}
    assert _peripheral_blur(r, .05)
    p["subject_regions"][0]["face_id"] = "face-2"
    assert not _peripheral_blur(r, .05)
    p["subject_regions"][0]["face_id"] = "face-0"
    assert policy_disposition("OK", r.decision, q) == ("review", "BLUR")
    q[KEY6] = dict(version=9, role="table", signal="CLEAR_GROUP")
    assert policy_disposition("OK", r.decision, q) == ("keep", "TABLE_COVERAGE_CLEAR_GROUP")
    r.decision.override = False
    assert policy_disposition("OK", r.decision, q) == ("reject", "MANUAL")
