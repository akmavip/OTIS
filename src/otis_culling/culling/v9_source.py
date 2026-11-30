"""Opt-in V9 source proof. Geometry alone never confirms a person or an action."""
from __future__ import annotations

from math import atan2, degrees, hypot, isfinite, dist

import cv2
import numpy as np

from .moment_cache import compare_sources
from .moments import _read_preview, _in_frame_box, _center, _compare_regions, _image_agreement
from ..sources.fingerprints import FingerprintCancelled


def enabled(settings):
    policy = getattr(settings, "decision_policy", None) or {}
    return (getattr(settings, "workflow_version", None) == 3
            and policy.get("policy_version") == 1
            and type(policy.get("v9_recipe_version")) is int
            and policy["v9_recipe_version"] == 1
            and policy.get("variant_policy_version", 0) == 0)


def cancelled(check):
    if check and check():
        raise FingerprintCancelled()


def safe_pair(a, b, seconds):
    if a.asset.root != b.asset.root or a.asset.path.parent != b.asset.path.parent:
        return False
    for r in (a, b):
        if (r.status != "OK" or r.asset.media_type == "RAW" or r.asset.companions
                or r.asset.pair_conflict or r.asset.timestamp_confidence not in {"EXIF", "PROVIDED"}
                or not isfinite(r.asset.captured_at) or r.asset.captured_at <= 0
                or r.quality_evidence.get("source_requires_reanalysis")
                or r.quality_evidence.get("merge_protected")
                or "PAIR_CONFLICT" in r.decision.issues
                or "METRICS_CACHE_STALE_REANALYZE" in r.diagnostics
                or r.quality_evidence.get("variant_observation", {}).get("status") != "MEASURED"):
            return False
    return abs(a.asset.captured_at - b.asset.captured_at) <= seconds


def _regions(record):
    faces = record.face_evidence.get("face_observations", ())
    if not isinstance(faces, (tuple, list)) or not faces or len(faces) != record.face_count:
        return None
    boxes = tuple(_in_frame_box(f.get("face_region")) for f in faces)
    people = record.quality_evidence.get("variant_observation", {}).get("people", ())
    bodies = tuple((_in_frame_box(p.get("region")), p.get("face_index")) for p in people)
    if any(b is None for b in boxes) or any(b is None for b, _ in bodies) or not bodies:
        return None
    return boxes, bodies


def _resize(rgb):
    h, w = rgb.shape[:2]
    f = min(1., 450 / max(h, w))
    return cv2.resize(rgb, (max(1, round(w*f)), max(1, round(h*f))), interpolation=cv2.INTER_AREA)


def _alignment(left, right, *, zoom):
    from .burst import _framing_affine

    left, right = _resize(left), _resize(right)
    gray = [cv2.cvtColor(im, cv2.COLOR_RGB2GRAY) for im in (left, right)]
    result = _framing_affine(*gray, reprojection=3.)
    if result is None:
        return None
    matrix, count, ratio = result
    scale = hypot(*matrix[:, 0])
    angle = degrees(atan2(matrix[1, 0], matrix[0, 0]))
    if count < 120 or ratio < .40 or abs(angle) > 4 or not .5 <= scale <= 2:
        return None
    inverse = cv2.invertAffineTransform(matrix)
    def warp(a, b, mat):
        h, w = b.shape[:2]
        aligned = cv2.warpAffine(a, mat, (w, h))
        support = cv2.warpAffine(np.ones(a.shape[:2], np.float32), mat, (w, h)) >= 1.0-1e-6
        return aligned, support
    aligned, support = warp(left, right, matrix)
    reverse, reverse_support = warp(right, left, inverse)
    if min(support.mean(), reverse_support.mean()) < (.45 if zoom else .85):
        return None
    lh, lw = left.shape[:2]
    rh, rw = right.shape[:2]
    delta = matrix[:, :2] @ np.array([lw/2, lh/2]) + matrix[:, 2] - np.array([rw/2, rh/2])
    if zoom and .89 <= scale <= 1.12 and hypot(delta[0]/rw, delta[1]/rh) < .06:
        return None
    if not zoom and not .88 <= scale <= 1.14:
        return None
    return left, right, matrix, inverse, aligned, support, reverse, reverse_support


def _mapped_center(box, source, target, matrix):
    x, y = _center(box)
    sh, sw = source.shape[:2]
    th, tw = target.shape[:2]
    return (matrix[:, :2] @ (x*sw, y*sh) + matrix[:, 2]) / (tw, th)


def _region_agrees(aligned, target, support, box, *, corr, residual):
    h, w = support.shape
    x, y, bw, bh = box
    region = np.s_[round(y*h):round((y+bh)*h), round(x*w):round((x+bw)*w)]
    if not support[region].size or not support[region].all():
        return False
    metrics = _compare_regions(aligned, target, (box, box))
    return bool(metrics and metrics[0] >= corr and metrics[1] <= residual)


def _zoom_measure(left, right, faces_a, bodies_a, faces_b, bodies_b):
    result = _alignment(left, right, zoom=True)
    if result is None:
        return False
    left, right, matrix, inverse, aligned, support, reverse, reverse_support = result
    agreement = _image_agreement(aligned, right, 4, support)
    if not agreement or agreement[0] < .90 or agreement[1] < .72 or agreement[2] > 18 or agreement[3]:
        return False
    # At least one face-associated body must correspond. A face on a framed
    # photograph is not proof that the live subjects correspond.
    associated_a = [faces_a[i] for _, i in bodies_a if type(i) is int and 0 <= i < len(faces_a)]
    associated_b = [faces_b[i] for _, i in bodies_b if type(i) is int and 0 <= i < len(faces_b)]
    if not associated_a or len(associated_a) != len(associated_b):
        return False
    targets = []
    for box in associated_a:
        point = _mapped_center(box, left, right, matrix)
        matches = [i for i, other in enumerate(associated_b) if dist(point, _center(other)) < .035]
        if len(matches) != 1 or matches[0] in targets:
            return False
        targets.append(matches[0])
    # Compare the original pixels in each detected region, in both directions;
    # a missed face detection can be harmless only when the source ROI agrees.
    for first, second, mask, faces, bodies in (
            (aligned, right, support, faces_b, bodies_b),
            (reverse, left, reverse_support, faces_a, bodies_a)):
        if not all(_region_agrees(first, second, mask, box, corr=.85, residual=36) for box in faces):
            return False
        if not all(_region_agrees(first, second, mask, box, corr=.80, residual=40) for box, _ in bodies):
            return False
    return True


def zoom_scene(a, b, should_cancel=None):
    cancelled(should_cancel)
    if not safe_pair(a, b, 5.):
        return False
    regions = [_regions(r) for r in (a, b)]
    if any(x is None for x in regions):
        return False
    try:
        proof = compare_sources(a, b, _read_preview, _zoom_measure, *regions[0], *regions[1])
    except (cv2.error, ValueError, TypeError):
        proof = False
    cancelled(should_cancel)
    return proof is True
