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
    if not (_number(smile) and .5 <= smile <= 1 and _number(squint) and .70 <= squint <= 1):
        return False
    # A frontal, unanimous blink can coincide with a smile.
    from ..models.eye_votes import BLEND_BLINK
    blink = (face.get("eye_blink_left"), face.get("eye_blink_right"))
    disagreement = (all(_number(x) and 0 <= x <= 1 for x in blink)
                    and min(blink) < BLEND_BLINK <= max(blink))
    return disagreement or (_number(yaw) and 10 <= abs(yaw) <= 45)


def ambiguous_defect(code, affected):
    return bool(affected) and code == "EYES_CLOSED" and all(map(_ambiguous_closure, affected))


def reviewable_rejection(entries, ambiguous):
    defects = {r["code"] for r in entries if r["enabled"] and r["applies"]
               and r["action"] == "reject" and r["code"] not in {"SAME_MOMENT", "CONFIRMED_DUPLICATE"}}
    return bool(defects) and defects <= ambiguous
