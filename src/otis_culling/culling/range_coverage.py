"""Exchange redundant range slots for otherwise uncovered burst representatives."""
from collections import defaultdict
from math import dist, isfinite

from .keep_budget import KEY6, _id, _protected, _seconds


def _finite(values):
    return all(type(x) in (float, int) and isfinite(x) for x in values)


def _similar_pose(a, b):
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
            if (f.get("validity") != "VALID" or not box or len(box) != 4
                    or not _finite((*box, yaw, smile)) or min(box[2:]) <= 0):
                return False
            x, y, w, h = box
            pose.append((x + w / 2, y + h / 2, w, yaw, smile))
        if len(pose) != row.face_count:
            return False
        poses.append(sorted(pose))
    return all(abs(x - u) <= .1 and abs(y - v) <= .12 and min(w, z) >= .75 * max(w, z)
               and abs(yaw - turn) <= 20 and abs(smile - grin) <= .35
               for (x, y, w, yaw, smile), (u, v, z, turn, grin) in zip(*poses))


def exchanges(candidates, records, order, should_cancel):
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
    if not anchors:
        return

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
    if not restore:
        return
    kept = sorted((r for r in kept if _seconds(r) is not None), key=lambda r: (_seconds(r), _id(r)))
    offers = {}
    for a, b in zip(kept, kept[1:]):
        check(should_cancel)
        if (any(_protected(r) or marker(r)["role"] != "keep" for r in (a, b))
                or (_id(a) in linked) == (_id(b) in linked)):
            continue
        # Keep the one that carries other frames. Only the independent alternate may move.
        donor = a if _id(b) in linked else b
        if _similar_pose(a, b):
            offers[_id(donor)] = donor
    yield from zip(sorted(offers.values(), key=lambda r: -order[_id(r)]),
                   sorted(restore, key=lambda r: order[_id(r)]))
