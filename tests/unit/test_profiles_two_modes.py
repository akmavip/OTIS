import json
import sqlite3

from otis_culling.core import CullingSettings
from otis_culling.otis_profiles import (ALL_MODES, MODE_LABELS, MODES, PARAMS, RULES, ProfileStore,
                                        factory_snapshot)


def test_three_visible_modes_and_new_params():
    assert list(MODES) == ["automatic", "less_review", "cautious"]
    assert MODE_LABELS["cautious"] == "Thận trọng" and "cautious" in ALL_MODES
    assert PARAMS["review_quota_percent"] == 10 and PARAMS["burst_gap_s"] == 2.0
    assert PARAMS["keep_wide_and_close"] is False and PARAMS["allow_group_turned_away"] is True
    assert PARAMS["allow_posed_closed_eyes"] is True and PARAMS["dark_warning_enabled"] is True
    assert {"MOTION_BLUR", "TURNED_AWAY", "EDGE_INTRUDER", "TILT_WARNING", "FACE_NOT_VISIBLE"} <= set(RULES)


def test_factory_actions():
    auto = factory_snapshot("automatic")["rules"]
    assert {k for k, r in auto.items() if r["action"] == "reject"} == {
        "EYES_CLOSED", "BLUR", "MOTION_BLUR", "DARK_IMAGE", "CONFIRMED_DUPLICATE", "SAME_MOMENT", "EDGE_INTRUDER"}
    assert auto["TURNED_AWAY"]["action"] == "review" and auto["SIMILAR_REVIEW"]["action"] == "review"
    assert auto["EDGE_INTRUDER"]["action"] == "reject"
    assert factory_snapshot("automatic", policy_version=0)["rules"]["EDGE_INTRUDER"]["action"] == "keep"
    less = factory_snapshot("less_review")["rules"]
    assert less["MOTION_BLUR"]["action"] == "review" and less["DARK_IMAGE"]["action"] == "review"
    assert factory_snapshot("cautious")["mode"] == "cautious"


def test_legacy_cautious_snapshot_and_unknown_rules_load():
    db = sqlite3.connect(":memory:")
    store = ProfileStore(db, CullingSettings())
    payload = json.dumps({"params": {}, "rules": {"OLD_REMOVED_RULE": {"action": "review"}}})
    db.execute("INSERT INTO decision_profiles VALUES('p1','Cũ',1,?)", (payload,))
    snap = store.snapshot("p1", "cautious")
    assert "OLD_REMOVED_RULE" not in snap["rules"] and snap["mode"] == "cautious"


def test_legacy_cautious_policy_passes_settings_validation():
    from otis_culling.domain.settings import validate_settings
    restored = validate_settings({"decision_policy": factory_snapshot("cautious")})
    assert restored.decision_policy["mode"] == "cautious"
