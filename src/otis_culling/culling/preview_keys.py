"""Versioned in-memory keys for resolved Gu. Never use a key as a write permit."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from ..core import CullingSettings as AppSettings
from ..domain.settings import CullingSettings, validate_settings
from ..otis_profiles import PARAMS, RULES, delivery_owner

CAPS = ("solo_cap", "duo_cap", "group_cap", "static_cap")
FIT = ("fit_mode", "fit_percent", "fit_absolute", "fit_count",
       "target_min_percent", "target_max_percent")
GROUP = ("enabled", "pose_cap", "moment_scope", "keep_orientations", "decor_layout")
LABEL = ("id", "version", "name", "custom_delivery_version")
_FIELDS = set(LABEL) | {
    "policy_version", "less_review_policy_version", "variant_policy_version", "mode",
    "v9_recipe_version", "compact_shoot_cap", "quota_strategy", "params", "rules",
    "delivery_context_version", "delivery_options", "delivery_selector_version", "shoot_options",
    "keep_budget", "context_review_version", "cautious_review_version", "raw_quality_version",
}


def _resolved(settings, policy):
    # Validate ownership and positive revision BEFORE projecting out the label.
    validate_settings(vars(settings))
    return (policy.get("delivery_selector_version") == 4 and delivery_owner(policy)
            and type(policy.get("raw_quality_version")) is int and policy["raw_quality_version"] == 4
            and ("context_review_version" not in policy or (
                type(policy["context_review_version"]) is int and policy["context_review_version"] in (1, 2)))
            and set(policy["params"]) == set(PARAMS)
            and set(policy["rules"]) == set(RULES) - {"EVIDENCE_UNKNOWN"}
            and all(set(rule) == {"enabled", "action", "fallback"} for rule in policy["rules"].values()))


def without_label(profile):
    return {k: v for k, v in profile.items() if k not in LABEL}


def stage_key(settings, stage):
    """Hash exact typed values, independent of insertion order, after Gu inheritance."""
    try:
        values = deepcopy(vars(settings))
        policy = values["decision_policy"]
        if values.get("workflow_version") != 3 or set(policy) - _FIELDS:
            return None
        if isinstance(settings, (AppSettings, CullingSettings)):
            if not _resolved(settings, policy):
                return None
            policy = values["decision_policy"] = without_label(policy)
        # Standalone budget callers can supply a projection. Keep every label
        # there: only a validated run snapshot can equate different profiles.
        budget = policy.get("keep_budget", {})
        shoot = policy.get("shoot_options", {})
        if stage == "fit" and (not budget.get("enabled") or budget.get("version") not in (8, 9)):
            return None
        if stage in ("quantity", "vectors"):
            if policy.get("delivery_selector_version") != 4 or not shoot.get("enabled"):
                return None
            for key in CAPS:
                shoot.pop(key, None)
            if budget.get("version") in (8, 9):
                for key in GROUP:
                    budget.pop(key, None)
        if stage == "budget":
            if not budget.get("enabled") or budget.get("version") not in (8, 9):
                return None
            for key in GROUP:
                if key != "enabled":
                    budget.pop(key, None)
        if stage != "result" and budget.get("version") in (8, 9):
            for key in FIT:
                budget.pop(key, None)
        if stage == "vectors":
            # Thresholds are downstream of the signed measurement and crop.
            for key in ("blur_sensitivity", "eye_sensitivity", "minimum_eye_openness"):
                values.pop(key, None)
                policy.get("params", {}).pop(key, None)
        if isinstance(values.get("destination_root"), Path):
            values["destination_root"] = str(values["destination_root"])
        data = json.dumps(("gu-deps-v1", stage, 1, values), allow_nan=False,
                          sort_keys=True, separators=(",", ":"))
        return sha256(data.encode()).digest()
    except (ValueError, TypeError, AttributeError, KeyError, RecursionError):
        return None


def needs_publication(rows, settings):
    # A V10 witness signs the entire profile. Only the selector may reissue it.
    policy = settings.decision_policy
    for row in rows:
        if row.quality_evidence.get("delivery_v9"):
            profile = row.quality_evidence.get("policy_result", {}).get("profile", {})
            if any(profile.get(k) != policy.get(k) for k in LABEL):
                return True
    return False


def set_profile(row, settings):
    """Project the requested Gu into an isolated result or pre-selector row."""
    result = row.quality_evidence.get("policy_result")
    if result and "shoot_options" in result.get("profile", {}):
        policy = settings.decision_policy
        result["profile"] = dict(without_label(result["profile"]),
                                 **{k: policy[k] for k in LABEL if k in policy},
                                 shoot_options=deepcopy(policy["shoot_options"]))
