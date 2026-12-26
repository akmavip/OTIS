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
        return list(exchanges([a, b, x, y, dependent], spares, {"x": 1, "y": 2, "a": 3}, None))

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
