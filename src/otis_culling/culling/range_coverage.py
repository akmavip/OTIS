"""Exchange redundant range slots for otherwise uncovered burst representatives."""
from collections import defaultdict
from math import dist, isfinite

from .keep_budget import KEY6, _id, _protected, _same_group, _seconds


def _finite(values):
    return all(type(x) in (float, int) and isfinite(x) for x in values)


def _similar_pose(a, b, *, partial=False):
    # Only adjacent single or couple portraits with comparable framing.
    if _seconds(b) - _seconds(a) > 30 or a.face_count not in (1, 2) or a.face_count != b.face_count:
        return False
    colors = (a.color_signature, b.color_signature)
    if not all(c and len(c) == 6 and _finite(c) for c in colors) or dist(*colors) > 35:
        return False
    poses = []
    for row in (a, b):
        pose = []
        for f in row.face_evidence.get("face_observations", ()):
            box = f.get("face_region")
            yaw, smile = f.get("yaw"), f.get("smile")
            if not box or len(box) != 4 or not _finite(box) or min(box[2:]) <= 0:
                return False
            if partial and f.get("validity") == "UNKNOWN":
                yaw = smile = None
            elif f.get("validity") != "VALID" or not _finite((yaw, smile)):
                return False
            x, y, w, h = box
            pose.append((x + w / 2, y + h / 2, w, yaw, smile))
        if len(pose) != row.face_count:
            return False
        poses.append(sorted(pose, key=lambda p: p[0]))
    if partial and sum(p[3] is None for pose in poses for p in pose) != 1:
        return False
    return all(abs(x - u) <= (.15 if partial else .1) and abs(y - v) <= .12 and min(w, z) >= .75 * max(w, z)
               and (yaw is None or turn is None or (abs(yaw - turn) <= 20 and abs(smile - grin) <= .35))
               for (x, y, w, yaw, smile), (u, v, z, turn, grin) in zip(*poses))


def _peripheral_blur(row, limit):
    from .table_coverage import face_geometry
    from ..core import policy_disposition

    q = row.quality_evidence
    result = q.get("policy_result", {})
    if (not limit or q.get("table_coverage", {}).get("role") != "member" or "table_toast" in q
            or result.get("context_review") != ["BLUR"] or "MOTION_BLUR" in row.decision.issues
            or policy_disposition(row.status, row.decision, q) != ("review", "BLUR")):
        return False
    blurred = {r["face_id"] for r in result.get("subject_regions", ()) if r["code"] == "BLUR"}
    if not blurred:
        return False
    selected = q.get("subject_context", {}).get("face_ids", ())
    roles = q.get("subject_roles_v5", {})
    central = set()
    for key, x, y, _, _, face in face_geometry(row):
        if key in blurred:
            if .25 <= x <= .75 or face.get("significance") == "PINNED":
                return False
            blurred.remove(key)
            continue
        focus = face.get("normalized_face_blur")
        if (.25 <= x <= .75 and .15 <= y <= .7 and key in selected and _finite((focus,))
                and focus >= 2 * limit and roles.get(key, {}).get("role") == "PRIMARY"
                and (face.get("visibility") or {}).get("nose") == "CLEAR"):
            central.add(key)
    return not blurred and len(central) >= 2


def exchanges(candidates, records, order, should_cancel, limit):
    """Yield independent (out, in) pairs. Never transfer a dependent to a different anchor."""
    from .lean_retrieval_v10 import check
    from ..core import policy_disposition

    anchors = set()
    for r in records:
        check(should_cancel)
        q = r.quality_evidence
        rep = q.get("burst_v3", {}).get("representative_id")
        if rep and rep != _id(r) and policy_disposition(r.status, r.decision, q) == ("reject", "SAME_MOMENT"):
            anchors.add(rep)

    def marker(row):
        return row.quality_evidence[KEY6]

    kept = []
    missing = defaultdict(list)
    linked = anchors | {r.quality_evidence.get("delivery_v9", {}).get("replacement_asset_id") for r in records}
    for row in candidates:
        m = marker(row)
        linked.add(m.get("anchor_id"))
        if m["role"] != "reserve":
            kept.append(row)
        elif (m.get("cause") == "RANGE" and m.get("signal") == "OVER" and _id(row) in anchors
              and m.get("series_id") and m.get("pose_id") and not _protected(row)):
            missing[m["series_id"]].append(row)
    represented = {marker(r).get("pose_id") for r in kept}
    restore = []
    for group in missing.values():
        # Require multiple lost burst anchors in distinct poses in this series.
        if len({marker(r)["pose_id"] for r in group}) < 2:
            continue
        eligible = [r for r in group if r.eye_status == "OPEN" and marker(r)["pose_id"] not in represented]
        if eligible:
            restore.append(min(eligible, key=lambda r: order[_id(r)]))
    kept = sorted((r for r in kept if _seconds(r) is not None), key=lambda r: (_seconds(r), _id(r)))
    offers = {}
    alternates = {}
    for a, b in zip(kept, kept[1:]):
        check(should_cancel)
        if (any(_protected(r) or marker(r)["role"] != "keep" for r in (a, b))
                or (_id(a) in linked) == (_id(b) in linked)):
            continue
        # Keep the one that carries other frames. Only the independent alternate may move.
        donor = a if _id(b) in linked else b
        if _similar_pose(a, b):
            offers[_id(donor)] = donor
        elif (a.face_count == b.face_count == 2 and _same_group(a, b)
              and _seconds(b) - _seconds(a) <= 10 and donor.eye_status == "UNKNOWN"
              and any(f.get("validity") == "UNKNOWN" for f in donor.face_evidence.get("face_observations", ()))
              and (b if donor is a else a).eye_status == "OPEN" and _similar_pose(a, b, partial=True)):
            alternates[_id(donor)] = donor
    yield from zip(sorted(offers.values(), key=lambda r: -order[_id(r)]),
                   sorted(restore, key=lambda r: order[_id(r)]))
    if alternates:
        tables = [r for r in records if KEY6 not in r.quality_evidence and _peripheral_blur(r, limit)]
        yield from zip(sorted(alternates.values(), key=lambda r: -order[_id(r)]),
                       sorted(tables, key=lambda r: (-(r.sharpness or 0), _id(r))))
