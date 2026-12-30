"""Focused, non-Qt witnesses for final decision routing."""
from dataclasses import replace

from otis_culling.core import PhotoDecision, policy_disposition
from otis_culling.culling.context_review import ambiguous_defect, reviewable_rejection
from otis_culling.domain.settings import CullingSettings
from otis_culling.otis_profiles import FACTORY, enable_raw_quality_revision, snapshot_settings
from tests.test_keep_pose_logic import _store


def test_freeze():
    _, store = _store()
    policy = store.snapshot(FACTORY, "less_review")
    old = replace(CullingSettings(), workflow_version=3, decision_policy=policy)
    new = enable_raw_quality_revision(old)
    key = "context_review_version"
    assert key not in snapshot_settings(old, policy).decision_policy
    assert snapshot_settings(new, policy).decision_policy[key] == 2
    legacy = replace(new, decision_policy=dict(new.decision_policy, context_review_version=1))
    assert snapshot_settings(legacy, policy).decision_policy[key] == 1
    cautious = snapshot_settings(new, store.snapshot(FACTORY, "cautious"))
    assert key not in enable_raw_quality_revision(cautious).decision_policy


def test_picker_compares_user_settings_without_run_stamps():
    from otis_culling.otis_profiles import same_profile_selection

    _, store = _store()
    selected = store.snapshot(FACTORY, "less_review")
    settings = replace(CullingSettings(), workflow_version=3, decision_policy=selected)
    active = enable_raw_quality_revision(settings).decision_policy
    assert same_profile_selection(selected, active)
    assert active["context_review_version"] == 2 and "context_review_version" not in selected
    assert not same_profile_selection(selected, None)
    for change in (dict(mode="cautious"), dict(id="custom"), dict(version=0),
                   dict(params={}), dict(rules={}), dict(context_review_version=1)):
        assert not same_profile_selection(dict(selected, **change), active)


def test_closure():
    blink = dict(smile=.83, squint=.8, yaw=4.6, eye_blink_left=.65, eye_blink_right=.69)
    side = dict(blink, yaw=14)
    assert ambiguous_defect("EYES_CLOSED", [side])
    assert ambiguous_defect("EYES_CLOSED", [dict(blink, eye_blink_left=.43, closed_votes=2)])
    assert ambiguous_defect("EYES_CLOSED", [dict(blink, eye_blink_left=.44, eye_blink_right=.49, closed_votes=2)])
    assert ambiguous_defect("EYES_CLOSED", [dict(pitch=-25, eye_look_down=.6)])
    for face in (blink, dict(side, smile=.1), dict(side, squint=float("nan")), dict(pitch=-24)):
        assert not ambiguous_defect("EYES_CLOSED", [side, face])
    assert not ambiguous_defect("EYES_CLOSED", [])


def test_bowed_head_requires_conflicting_blinks_and_new_revision():
    face = dict(head_direction="FRONT", pitch=-40, eye_look_down=.008,
                eye_blink_left=.21, eye_blink_right=.73, closed_votes=2)
    eye = "EYES_CLOSED"
    assert not ambiguous_defect(eye, [face], revision=1)
    assert ambiguous_defect(eye, [face], revision=2)
    assert ambiguous_defect(eye, [dict(face, closed_votes=1), dict(smile=.86, squint=.87, yaw=11)],
                            revision=2)
    for change in (dict(pitch=40), dict(pitch=None), dict(head_direction="SIDE"),
                   dict(eye_blink_left=.68), dict(eye_blink_right=.32), dict(eye_blink_right=None),
                   dict(eye_blink_left=float("nan")), dict(closed_votes=3), dict(significance="PINNED")):
        assert not ambiguous_defect(eye, [face, dict(face, **change)], revision=2)


def test_final_only():
    eye = "EYES_CLOSED"
    rules = [dict(enabled=True, applies=True, action="reject", code=c) for c in (eye, "BLUR")]
    assert not reviewable_rejection(rules, {eye})
    assert reviewable_rejection(rules, {eye, "BLUR"})
    p = dict(version=1, policy_version=1, context_review_version=1)
    q = dict(policy_result=dict(profile=p, action="reject", winning=eye, context_review=[eye]))
    decision = PhotoDecision(asset_id="a", auto_keep=False)
    assert policy_disposition("OK", decision, q) == ("review", eye)
    assert policy_disposition("OK", decision, dict(q, merge_protected=True)) == ("review", "MERGE_SOURCE")
    assert policy_disposition("OK", replace(decision, override=False), q) == ("reject", "MANUAL")
    p.pop("context_review_version")
    assert policy_disposition("OK", decision, q) == ("reject", eye)

def test_focus():
    from types import SimpleNamespace
    soft = dict(face_id="a", face_region=[.2, .2, .2, .2], normalized_face_blur=.03)
    clear = dict(face_id="b", face_region=[.4, .3, .18, .2], normalized_face_blur=.25,
                 validity="VALID", face_width_px=120, significance="SUBJECT", visibility=dict(nose="CLEAR"))
    roles = {"a": dict(role="PRIMARY"), "b": dict(role="PRIMARY")}
    row = SimpleNamespace(quality_evidence=dict(subject_roles_v5=roles, subject_context=dict(face_ids=["a", "b"])),
                          face_evidence=dict(face_observations=[soft, clear]))

    def conflict():
        return ambiguous_defect("BLUR", [soft], row, .0516)

    assert conflict()
    roles["b"] = dict(role="SECONDARY", supporting_signals=["COMPARABLE_SCALE"])
    assert conflict()
    clear["face_region"] = [.01, .2, .18, .2]
    assert not conflict()
    row.face_evidence["face_observations"] = [soft]
    assert not conflict()
    roles["a"]["supporting_signals"] = ["GEOMETRIC_PROMINENCE"]
    soft["visibility"] = dict.fromkeys(["left_eye", "right_eye", "nose", "mouth"], "UNCERTAIN")
    assert conflict()
    soft["significance"] = "PINNED"
    assert not conflict()
    assert ambiguous_defect("EYES_CLOSED", [dict(yaw=32, pitch=-19, left_blink_score=-.7, right_blink_score=2)])
    rules = [dict(enabled=True, applies=True, action="reject", code=c) for c in ("BLUR", "MOTION_BLUR")]
    assert not reviewable_rejection(rules, {"BLUR"})


def test_blur_review_does_not_assume_a_single_unconfirmed_face():
    from otis_culling.desktop.detail_decision import detail_summary
    from tests.test_table_coverage_logic import face, record

    candidate = face("a", .35, .11, 299)
    candidate["visibility"] = dict.fromkeys(("left_eye", "right_eye", "nose", "mouth"), "UNCERTAIN")
    candidate["normalized_face_blur"] = .037
    row = record("detail", 1, [candidate], winning="BLUR")
    q = row.quality_evidence
    q["subject_roles_v5"] = {"a": dict(role="PRIMARY", supporting_signals=["GEOMETRIC_PROMINENCE"])}
    p = q["policy_result"]
    p["profile"]["context_review_version"] = 2
    p.update(context_review=["BLUR"], subject_regions=[dict(code="BLUR", face_id="a", box=candidate["face_region"])])
    assert policy_disposition(row.status, row.decision, q) == ("review", "BLUR")
    assert "có phải là khuôn mặt" in detail_summary(row, None)
    assert policy_disposition(row.status, row.decision, q) == ("review", "BLUR")

    for key in ("nose", "mouth", "left_eye", "right_eye"):
        candidate["visibility"][key] = "CLEAR"
        assert "đủ nét" in detail_summary(row, None)
        candidate["visibility"][key] = "UNCERTAIN"
    candidate["significance"] = "PINNED"
    assert "đủ nét" in detail_summary(row, None)
    candidate["significance"] = "SUBJECT"
    row.face_evidence["face_observations"].append(face("b", .55, .42, 180))
    assert "đủ nét" in detail_summary(row, None)


def test_final_quota_after_rescues_before_budget(tmp_path):
    from otis_culling.culling.groups import DuplicateService
    from otis_culling.core import PhotoAsset, disposition
    from otis_culling.engine import PhotoAnalysis

    _, store = _store()
    cfg = enable_raw_quality_revision(CullingSettings(
        workflow_version=3, decision_policy=store.snapshot(FACTORY, "less_review")))
    profile = cfg.decision_policy
    profile["params"]["review_quota_percent"] = 8
    profile["keep_budget"]["enabled"] = False
    rows = []
    for i in range(20):
        key = str(i)
        r = PhotoAnalysis(PhotoAsset(key, tmp_path / key, tmp_path, key), PhotoDecision(key), status="OK")
        r.quality_evidence["policy_result"] = dict(profile=profile, action="reject", winning="BLUR",
                                                  context_review=["BLUR"], rules=[])
        rows.append(r)
    rows[0].quality_evidence["merge_protected"] = True
    assert all(disposition(r) == "review" for r in rows)
    DuplicateService()._apply_budget(rows, cfg)
    assert sum(disposition(r) == "review" for r in rows) == 2
    assert disposition(rows[0]) == "review"
    q = rows[-1].quality_evidence
    assert q["quota_report"]["auto_overflow"] == 18
    assert q["policy_result"]["final_reason"] == "SUSPECT_OUTSIDE_QUOTA"
    assert disposition(rows[-1]) == "keep"
    q["keep_budget_v6"] = dict(version=9, role="reserve")
    assert disposition(rows[-1]) == "reject"
    rows[-1].decision.override = True
    assert disposition(rows[-1]) == "keep"
    rows[-1].decision.override = None
    q.pop("keep_budget_v6")
    for row in rows[:3]:
        row.quality_evidence["merge_protected"] = True
    DuplicateService()._apply_budget(rows, cfg)
    assert q["quota_report"]["protected_overflow"] == 1
    assert sum(disposition(r) == "review" for r in rows) == 3
