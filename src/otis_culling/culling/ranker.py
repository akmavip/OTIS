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


def rank_signals(rec, faces):
    """Ranking signals of one frame (D5). Lower is better except where the sort key negates."""
    from ..models.expression import group_expression
    issues = rec.decision.issues
    expression = 0.0
    if faces and all(f.get("visibility", {}).get(k) == "CLEAR" for f in faces
                     for k in ("left_eye", "right_eye", "mouth")):
        value = group_expression(faces)
        expression = value if value is not None else 0.0
    ratios = []
    for f in faces:
        baseline, left, right = f.get("open_ear_baseline"), f.get("left_ear"), f.get("right_ear")
        if all(isinstance(v, (int, float)) and isfinite(v) for v in (baseline, left, right)) and baseline > 0:
            ratios.append(min(1.2, min(left, right) / baseline))
    return dict(blurred=int(bool({"BLUR", "MOTION_BLUR"} & issues)),
                covered=int("FACE_REGION_UNCERTAIN" in issues),
                edge=int(bool({"EDGE_INTRUDER", "POSSIBLE_OUTSIDER"} & issues)),
                expression=expression,
                eye_ratio=sum(ratios) / len(ratios) if ratios else 1,
                glare=round(rec.quality_evidence.get("glare_fraction", 0), 3))


def rank_group(members, settings, *, editorial=False, preferences=None):
    from ..models.face_observations import measured_eye_status

    from .portrait_rank import bilateral_blink_vote, group_pose_score, row_pose_penalties
    preferences = preferences or {}
    portrait_penalties = row_pose_penalties(members) if editorial else {}
    pose_scores = {r.asset.asset_id:group_pose_score(r,settings) for r in members} if editorial else {}
    candidates = []
    visibility = {}
    signals = {}
    person_sets = {}
    already_rejected = {r.asset.asset_id for r in members
                        if not r.decision.auto_keep and "GROUP_WAS_KEPT" not in r.decision.reason_codes}
    from ..otis_profiles import policy_schema
    modern = bool(policy_schema(settings.decision_policy))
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
        if modern:
            result = rec.quality_evidence.get("policy_result", {})
            if (result.get("action") in {"reject","review","technical"} or rec.decision.override is False
                    or rec.quality_evidence.get("merge_protected")):
                already_rejected.add(rec.asset.asset_id)
        signals[rec.asset.asset_id] = rank_signals(rec, faces)
        person_sets[rec.asset.asset_id] = frozenset(f.get("scene_person_id") for f in faces)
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
    if len(set(person_sets.values())) > 1:
        # Smiles of different people are not comparable.
        for values in signals.values():
            values["expression"] = 0.0
    best_sharpness = {}
    for x in candidates:
        best_sharpness[x.metric] = max(best_sharpness.get(x.metric, 0), x.sharpness)

    def sharp_bucket(x):
        return 0 if x.sharpness >= 0.85 * best_sharpness[x.metric] else 1

    def signal(x):
        return signals[x.asset_id]

    candidates.sort(key=lambda x: (x.asset_id in already_rejected, x.closed, signal(x)["blurred"],
                                   max(signal(x)["covered"], signal(x)["edge"]), sharp_bucket(x),
                                   portrait_penalties.get(x.asset_id, 0), x.metric != "FACE",
                                   visibility.get(x.asset_id, 0), -pose_scores.get(x.asset_id, 0), preferences.get(x.asset_id, ()),
                                   -signal(x)["expression"], -signal(x)["eye_ratio"], signal(x)["glare"],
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
