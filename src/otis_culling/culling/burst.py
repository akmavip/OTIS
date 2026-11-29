"""Burst rule: shots taken back to back, or reframed by zoom, are the same moment unless something big changed."""
from __future__ import annotations

from math import atan2, degrees, hypot, isfinite

import cv2
import numpy as np

from .variants import PairFinding, _face, _identity, _vector_distance

EDITORIAL_BASES = frozenset({"verified_source_tiles", "burst_time", "verified_variant", "verified_body_recovery"})
ZOOM_WINDOW_S = 10.0
WRIST = (.6, .9)
YAW = (25., 37.5)
PITCH = (15., 22.5)
SMILE = (.40, .60)
HAND = (.34, .50)
HAND_MIN_WIDTH = .03


def _gray(png):
    if not png:
        return None
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_GRAYSCALE)


def framing_match(a, b, keep_wide_and_close=False):
    """Same framing after zoom/shift: ORB features + RANSAC similarity on the 450 px thumbnails."""
    first, second = _gray(a.thumbnail_png), _gray(b.thumbnail_png)
    if first is None or second is None:
        return False
    orb = cv2.ORB_create(1500)
    keys_a, desc_a = orb.detectAndCompute(first, None)
    keys_b, desc_b = orb.detectAndCompute(second, None)
    if desc_a is None or desc_b is None:
        return False
    matches = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(desc_a, desc_b)
    if len(matches) < 30:
        return False
    pa = np.float32([keys_a[m.queryIdx].pt for m in matches])
    pb = np.float32([keys_b[m.trainIdx].pt for m in matches])
    matrix, inliers = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=4.0)
    if matrix is None or inliers is None:
        return False
    count = int(inliers.sum())
    if count < 40 or count < .25 * len(matches):
        return False
    scale = hypot(matrix[0, 0], matrix[1, 0])
    angle = degrees(atan2(matrix[1, 0], matrix[0, 0]))
    low, high = (.83, 1.2) if keep_wide_and_close else (.5, 2.)
    return low <= scale <= high and abs(angle) <= 5


def _number(value):
    return type(value) in (int, float) and isfinite(value)


def _subjects(record):
    context = record.quality_evidence.get("subject_context", {})
    body_ids, face_ids = set(context.get("body_ids", ())), set(context.get("face_ids", ()))
    people = record.quality_evidence.get("variant_observation", {}).get("people", [])
    return [p for i, p in enumerate(people)
            if f"body-{i}" in body_ids or _face(record, p).get("face_id") in face_ids]


def significant_change(a, b):
    """A big difference between two shots of the same scene, or None."""
    people_a, people_b = _subjects(a), _subjects(b)
    if len(people_a) != len(people_b):
        return PairFinding("VARIANT", "Số chủ thể ở hai tấm khác nhau.", "body", basis="burst_change")
    target = {}
    for person in people_b:
        identity = _identity(b, person)
        if identity is not None:
            target[identity] = person
    small = 0
    for idx, first in enumerate(people_a):
        identity = _identity(a, first)
        second = target.get(identity) if identity is not None else None
        if second is None:
            continue
        face_a, face_b = _face(a, first), _face(b, second)

        def finding(region, text):
            return PairFinding("VARIANT", f"Người {idx + 1} · {text}", region, idx, basis="burst_change")

        if {face_a.get("eye_status"), face_b.get("eye_status")} == {"OPEN", "CLOSED"}:
            return finding("face", "mắt mở/nhắm khác nhau.")
        deviations = []
        for key in ("15", "16"):
            deviations.append((_vector_distance(first.get("pose", {}).get(key), second.get("pose", {}).get(key)),
                               WRIST, "body", "tay đổi vị trí rõ."))
        for key, limits, text in (("yaw", YAW, "quay mặt khác hẳn."), ("pitch", PITCH, "cúi/ngẩng khác hẳn."),
                                  ("smile", SMILE, "nụ cười khác hẳn.")):
            left, right = face_a.get(key), face_b.get(key)
            deviations.append((abs(left - right) if _number(left) and _number(right) else None,
                               limits, "face", text))
        for side in ("left", "right"):
            hand_a, hand_b = (first.get("hands") or {}).get(side), (second.get("hands") or {}).get(side)
            if not hand_a or not hand_b:
                continue
            regions = (hand_a.get("region"), hand_b.get("region"))
            if all(isinstance(r, (list, tuple)) and len(r) == 4 and all(_number(v) for v in r) for r in regions) \
                    and min(r[2] for r in regions) >= HAND_MIN_WIDTH:
                deviations.append((_vector_distance(hand_a.get("shape"), hand_b.get("shape")),
                                   HAND, side + "_hand", "cử chỉ tay khác hẳn."))
        for value, (normal, large), region, text in deviations:
            if value is None:
                continue
            if value > large:
                return finding(region, text)
            if value > normal:
                small += 1
                if small >= 2:
                    return finding(region, text)
    return None


def _can_verify_missing_body(a, b, finding, change):
    if ((finding.state, finding.region, finding.basis) != ("VARIANT", "body", "body_region_change")
            or (change.state, change.region, change.basis, change.person) != ("VARIANT", "body", "burst_change", None)
            or a.asset.path.parent != b.asset.path.parent
            or a.face_count != b.face_count or a.face_count < 2):
        return False
    from .scenes import KEY

    scene = a.quality_evidence.get(KEY, {}).get("scene_id")
    if not isinstance(scene, str) or not scene.strip() or scene != b.quality_evidence.get(KEY, {}).get("scene_id"):
        return False
    for record in (a, b):
        if (record.asset.media_type == "RAW" or record.asset.companions
                or record.decision.override is not None
                or "PAIR_CONFLICT" in record.decision.issues
                or "METRICS_CACHE_STALE_REANALYZE" in record.diagnostics
                or record.quality_evidence.get("merge_protected")):
            return False
    counts = sorted(len(record.quality_evidence["variant_observation"].get("people", ())) for record in (a, b))
    return counts == [0, 1] and sorted(len(_subjects(record)) for record in (a, b)) == [0, 1]


def burst_moment(a, b, finding, settings):
    if finding.state in {"CONFIRMED", "MOMENT"} or finding.basis == "source_conflict":
        return finding
    if a.asset.root != b.asset.root:
        return finding
    for record in (a, b):
        if (record.asset.timestamp_confidence not in {"EXIF", "PROVIDED"}
                or not _number(record.asset.captured_at) or record.asset.captured_at <= 0
                or record.status != "OK" or record.asset.pair_conflict
                or record.quality_evidence.get("source_requires_reanalysis")
                or record.quality_evidence.get("variant_observation", {}).get("status") != "MEASURED"):
            return finding
    gap = abs(a.asset.captured_at - b.asset.captured_at)
    params = (getattr(settings, "decision_policy", None) or {}).get("params", {})
    burst_gap = params.get("burst_gap_s", 2.0)
    if gap > burst_gap:
        if not (gap <= ZOOM_WINDOW_S and framing_match(a, b, params.get("keep_wide_and_close", False))):
            return finding
    change = significant_change(a, b)
    if change is not None:
        if gap <= burst_gap and _can_verify_missing_body(a, b, finding, change):
            from .moments import _verify_missing_body_pair

            if _verify_missing_body_pair(a, b, params.get("moment_style", "off")):
                return PairFinding("MOMENT", "Đã đối sánh ảnh nguồn sau căn chỉnh; khung thân bị bỏ sót.",
                                   "frame", basis="verified_body_recovery")
        return change
    return PairFinding("MOMENT", "Chụp liền trong cùng loạt, không có thay đổi lớn.", basis="burst_time")
