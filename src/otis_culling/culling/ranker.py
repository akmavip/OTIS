"""Rank the technical evidence within a burst; keep manual decisions separate."""
from __future__ import annotations

from dataclasses import dataclass, replace
from math import isfinite
from statistics import median


@dataclass(frozen=True)
class RankedPhoto:
    asset_id: str
    metric: str
    sharpness: float
    closed: int
    close_alternative: bool = False


def _valid(value):
    return isinstance(value, (int, float)) and isfinite(value) and value >= 0


def rank_group(members, settings, *, editorial=False, preferences=None):
    from ..models.face_observations import measured_eye_status

    from .portrait_rank import bilateral_blink_vote, group_pose_score, row_pose_penalties
    preferences = preferences or {}
    portrait_penalties = row_pose_penalties(members) if editorial else {}
    pose_scores = {r.asset.asset_id:group_pose_score(r,settings) for r in members} if editorial else {}
    candidates = []
    visibility = {}
    already_rejected = {r.asset.asset_id for r in members
                        if not r.decision.auto_keep and "GROUP_WAS_KEPT" not in r.decision.reason_codes}
    for rec in members:
        faces = [f for f in rec.face_evidence.get("face_observations", ())
                 if f.get("validity") == "VALID" and f.get("significance") != "BACKGROUND"]
        motion = editorial and rec.quality_evidence.get("subject_context", {}).get("coordinated_motion")
        if editorial:
            principal = rec.quality_evidence.get("subject_context", {}).get("face_ids")
            if principal is not None:
                faces = [f for f in faces if f.get("face_id") in principal]
            key = rec.asset.asset_id
            if not motion:
                portrait_penalties[key] = portrait_penalties.get(key, 0) + sum(
                    bilateral_blink_vote(f, settings) for f in faces)
            if rec.quality_evidence.get("burst_v3", {}).get("representative_eligible"):
                already_rejected.discard(key)
            if rec.quality_evidence.get("effective_scene_intent") in {"GROUP", "PORTRAIT"}:
                visibility[rec.asset.asset_id] = sum(
                    f.get("visibility", {}).get(k) == "UNCERTAIN"
                    for f in faces for k in ("left_eye", "right_eye", "mouth"))
        scores = [f["normalized_face_blur"] for f in faces if _valid(f.get("normalized_face_blur"))]
        # A measured eye on a significant face can break a tie. Tiny faces,
        # uncertain expressions and downward gaze carry no blink penalty.
        closed = 0 if motion else sum(
            _valid(f.get("face_width_px")) and f["face_width_px"] >= 40
            and measured_eye_status(f, settings.eye_sensitivity,
                                    settings.minimum_eye_openness if getattr(settings, "workflow_version", 2) >= 3
                                    else None, getattr(settings, "studio_pitch_deg", None)
                                    if settings.learn_preferences else None) == "CLOSED"
            for f in faces
        )
        if scores:
            candidates.append(RankedPhoto(rec.asset.asset_id, "FACE", median(scores), closed))
        elif _valid(rec.sharpness):
            candidates.append(RankedPhoto(rec.asset.asset_id, "FRAME", rec.sharpness, closed))
    # The normalized facial measure and the global Laplacian variance have
    # different units. Compare scores only within the same kind of evidence.
    frame_scores = {r.asset.asset_id: r.sharpness for r in members if _valid(r.sharpness)} if getattr(settings, "workflow_version", 2) >= 3 else {}
    candidates.sort(key=lambda x: (x.asset_id in already_rejected, x.closed, portrait_penalties.get(x.asset_id, 0), x.metric != "FACE",
                                   visibility.get(x.asset_id, 0), -pose_scores.get(x.asset_id, 0), preferences.get(x.asset_id, ()),
                                   -x.sharpness, -frame_scores.get(x.asset_id, 0), x.asset_id))
    if not candidates:
        return ()
    first = candidates[0]
    return tuple(replace(x, close_alternative=(x.asset_id != first.asset_id and
                         (x.asset_id in already_rejected) == (first.asset_id in already_rejected) and
                         x.metric == first.metric and x.closed == first.closed and
                         pose_scores.get(x.asset_id, 0) == pose_scores.get(first.asset_id, 0) and
                         portrait_penalties.get(x.asset_id, 0) == portrait_penalties.get(first.asset_id, 0) and
                         visibility.get(x.asset_id, 0) == visibility.get(first.asset_id, 0) and
                         preferences.get(x.asset_id) == preferences.get(first.asset_id) and
                         x.sharpness >= .95 * first.sharpness)) for x in candidates)


# Kept for the pre-v2 public imports. groups imports rank_group at call time.
from .groups import DuplicateGroup, DuplicateService

__all__ = ["DuplicateGroup", "DuplicateService", "rank_group", "RankedPhoto"]
