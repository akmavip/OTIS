"""Risk-scored Review quota (spec 7.2): keep frames with weak evidence of a defect inside a fixed budget."""
from __future__ import annotations

from math import isfinite

RISK_REJECT = 80


def _number(value):
    return type(value) in (int, float) and isfinite(value)


def face_risk(face, settings):
    params = (getattr(settings, "decision_policy", None) or {}).get("params", {})
    if face.get("posed_closed") is True and params.get("allow_posed_closed_eyes", True):
        return 0
    from .. import analysis
    from ..face import _tau
    tau = _tau(settings.eye_sensitivity)
    limit = analysis.blur_threshold(settings.blur_sensitivity)
    score = 0
    left, right = face.get("left_blink_score"), face.get("right_blink_score")
    if tau is not None and _number(left) and _number(right):
        closed = (left >= tau) + (right >= tau)
        score += 40 if closed == 2 else 20 if closed == 1 else 0
    blink_left, blink_right = face.get("eye_blink_left"), face.get("eye_blink_right")
    if _number(blink_left) and _number(blink_right) and min(blink_left, blink_right) >= 0.5:
        score += 15
    baseline, ear_left, ear_right = face.get("open_ear_baseline"), face.get("left_ear"), face.get("right_ear")
    if _number(baseline) and baseline > 0 and _number(ear_left) and _number(ear_right) \
            and min(ear_left, ear_right) < 0.65 * baseline:
        score += 25
    if face.get("head_direction") in {"SIDE", "DOWN"} or face.get("eye_gaze") in {"SIDE", "DOWN"}:
        score += 15
    blur = face.get("normalized_face_blur")
    width = face.get("face_width_px")
    if (_number(width) and width < 80) or (limit is not None and _number(blur) and blur < 1.2 * limit):
        score += 10
    visibility = face.get("visibility") or {}
    if "UNCERTAIN" in (visibility.get("left_eye"), visibility.get("right_eye")):
        score += 10
    if face.get("eye_status") == "SQUINT_SMILE":
        score = max(0, score - 40)
    return min(100, score)


def photo_risk(record, settings):
    chosen = set(record.quality_evidence.get("subject_context", {}).get("face_ids", ()))
    faces = [f for f in record.face_evidence.get("face_observations", ())
             if f.get("face_id") in chosen and f.get("significance") in {"SUBJECT", "PINNED"}]
    score = max((face_risk(f, settings) for f in faces), default=0)
    if {"EDGE_INTRUDER", "POSSIBLE_OUTSIDER"} & record.decision.issues:
        score += 30
    return min(100, score)


def apply_review_quota(records, settings):
    from ..core import disposition
    from .decision_policy import evaluate
    from .scenes import KEY, resolve_set
    if settings.workflow_version != 3 or not settings.decision_policy:
        return
    percent = settings.decision_policy.get("params", {}).get("review_quota_percent", 10)
    for record in records:
        record.quality_evidence.pop("review_quota", None)
    ok = [r for r in records if r.status == "OK" and r.quality_evidence.get("policy_result")]
    for record in ok:
        evaluate(record, settings)
    eligible = [r for r in ok if r.decision.override is None and not r.quality_evidence.get("merge_protected")
                and disposition(r) == "keep" and r.quality_evidence["policy_result"]["action"] == "keep"]
    scored = [(photo_risk(r, settings), r) for r in eligible]
    scored = [(risk, r) for risk, r in scored if risk > 0]
    already = sum(disposition(r) == "review" for r in ok)
    capacity = max(0, int(len(ok) * percent / 100) - already)
    rest = sorted(((risk, r) for risk, r in scored if risk < RISK_REJECT), key=lambda item: (-item[0], item[1].asset.asset_id))
    for risk, record in scored:
        record.quality_evidence["review_quota"] = {"risk": risk, "band": "REJECT" if risk >= RISK_REJECT else None}
    for position, (risk, record) in enumerate(rest):
        record.quality_evidence["review_quota"]["band"] = "REVIEW" if position < capacity else "OUTSIDE"
    touched = [record for _, record in scored]
    for record in touched:
        evaluate(record, settings)
    sets = {r.quality_evidence.get(KEY, {}).get("set_id") for r in touched} - {None}
    for set_id in sorted(sets):
        members = [r for r in records if r.quality_evidence.get(KEY, {}).get("set_id") == set_id]
        for member in members:
            member.quality_evidence[KEY]["representative_eligible"] = member.quality_evidence["policy_result"]["action"] == "keep"
        resolve_set(members)
        for member in members:
            evaluate(member, settings)
