"""Abstain from rejection when the measured defect has a plausible alternative."""
from math import isfinite


def _number(value):
    return type(value) in (int, float) and isfinite(value)


def _ambiguous_closure(face):
    pitch, down = face.get("pitch"), face.get("eye_look_down")
    # The matrix convention in face.py gives negative pitch for a bowed head.
    if _number(pitch) and pitch <= -20 and _number(down) and .5 <= down <= 1:
        return True
    smile, squint, yaw = (face.get(k) for k in ("smile", "squint", "yaw"))
    scores = (face.get("left_blink_score"), face.get("right_blink_score"))
    if (_number(yaw) and 25 <= abs(yaw) <= 45 and _number(pitch) and pitch <= -15
            and all(map(_number, scores)) and min(scores) < 0 and max(scores) >= 1):
        return True
    if not (_number(smile) and .5 <= smile <= 1 and _number(squint) and .70 <= squint <= 1):
        return False
    # A frontal, unanimous blink can coincide with a smile.
    from ..models.eye_votes import BLEND_BLINK
    blink = (face.get("eye_blink_left"), face.get("eye_blink_right"))
    # The bilateral blend vote can disagree with EAR + CNN even when both
    # blend scores fall just below the cutoff.
    disagreement = (all(_number(x) and 0 <= x <= 1 for x in blink)
                    and min(blink) < BLEND_BLINK and face.get("closed_votes") == 2)
    return disagreement or (_number(yaw) and 10 <= abs(yaw) <= 45)


def _uncertain_detection(face, role):
    visible = face.get("visibility") or {}
    return (role.get("supporting_signals") == ["GEOMETRIC_PROMINENCE"]
            and all(visible.get(key) == "UNCERTAIN" for key in ("left_eye", "right_eye", "nose", "mouth")))


def _other_focus(record, affected, limit):
    from .decision_policy import _valid_subject
    quality = record.quality_evidence
    roles = quality.get("subject_roles_v5", {})
    selected = quality.get("subject_context", {}).get("face_ids", ())
    blurred = [face for face in affected
               if not _uncertain_detection(face, roles.get(face["face_id"], {}))]
    if not blurred:
        return True
    if not _number(limit) or limit <= 0:
        return False
    widest = max(face["face_region"][2] for face in blurred)
    for face in record.face_evidence.get("face_observations", ()):
        key = face.get("face_id")
        focus = face.get("normalized_face_blur")
        if (key not in selected or not _valid_subject(face, 40) or not _number(focus)
                or focus < 2 * limit or face.get("significance") not in {"SUBJECT", "PINNED"}):
            continue
        role = roles.get(key, {})
        x, y, w, h = face["face_region"]
        if not (.25 <= x + w / 2 <= .75 and .20 <= y + h / 2 <= .75):
            continue
        if (face.get("visibility") or {}).get("nose") != "CLEAR":
            continue
        if role.get("role") == "PRIMARY" and w >= .6 * widest:
            return True
        if (role.get("role") == "SECONDARY" and w >= .8 * widest
                and "COMPARABLE_SCALE" in role.get("supporting_signals", ())):
            return True
    return False


def _bowed_with_conflicting_blinks(face):
    # A bowed head can still be labelled FRONT by the yaw check. Gaze is
    # relative to the head, so it need not point down in this pose.
    from ..face import PITCH_LOOKDOWN_EXCLUDE
    from ..models.eye_votes import BLEND_BLINK

    pitch = face.get("pitch")
    blink = (face.get("eye_blink_left"), face.get("eye_blink_right"))
    return (face.get("head_direction") == "FRONT" and _number(pitch)
            and -90 <= pitch <= -PITCH_LOOKDOWN_EXCLUDE and face.get("closed_votes") in (1, 2)
            and all(_number(x) and 0 <= x <= 1 for x in blink)
            and min(blink) < BLEND_BLINK <= max(blink))


def ambiguous_defect(code, affected, record=None, limit=None, *, revision=1):
    if not affected or any(f.get("significance") == "PINNED" for f in affected):
        return False
    if code == "BLUR":
        return _other_focus(record, affected, limit)
    return code == "EYES_CLOSED" and all(
        _ambiguous_closure(face) or (revision == 2 and _bowed_with_conflicting_blinks(face))
        for face in affected
    )


def reviewable_rejection(entries, ambiguous):
    defects = {r["code"] for r in entries if r["enabled"] and r["applies"]
               and r["action"] == "reject" and r["code"] not in {"SAME_MOMENT", "CONFIRMED_DUPLICATE"}}
    return bool(defects) and defects <= ambiguous
