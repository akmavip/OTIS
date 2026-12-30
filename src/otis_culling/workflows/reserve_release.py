"""A budget-only edit of a verified Studio session, including reopened history."""
from dataclasses import replace

from ..core import policy_disposition
from ..culling.keep_budget import (REASON, SUMMARY_KEY, SUMMARY_KEY2, SUMMARY_KEY3,
                                   SUMMARY_KEY5, SUMMARY_KEY6, clear_keep_budget)
from ..sources.fingerprints import FingerprintCancelled


def only_disable_budget(previous, target):
    if previous is None or previous.workflow_version != 3:
        return False
    old = previous.decision_policy or {}
    new = target.decision_policy or {}
    budget = old.get("keep_budget") or {}
    if (old.get("delivery_selector_version") != 4 or budget.get("enabled") is not True
            or (new.get("keep_budget") or {}).get("enabled") is not False):
        return False
    # Saving a Gu increments its revision. A preview also adds a draft suffix.
    # The signed selection evidence retains the original selector's profile.
    expected = dict(old, keep_budget=dict(budget, enabled=False))
    for key in ("name", "version", "id"):
        if key in new:
            expected[key] = new[key]
    return replace(previous, decision_policy=expected,
                   destination_root=target.destination_root) == target


def release_reserves(records, cancel):
    """Own the edited dictionaries. Never mutate live rows or signed inputs."""
    updated = []
    count = 0
    for row in records:
        if cancel():
            raise FingerprintCancelled()
        quality = row.quality_evidence.copy()
        decision = replace(row.decision, issues=row.decision.issues.copy(),
                           reason_codes=row.decision.reason_codes.copy())
        out = replace(row, decision=decision, quality_evidence=quality)
        for key in (SUMMARY_KEY, SUMMARY_KEY2, SUMMARY_KEY3, SUMMARY_KEY5, SUMMARY_KEY6):
            quality.pop(key, None)
        # Only the final gallery reason qualifies. A marker alone could mean
        # cautious review, a protected source, or an overridden decision.
        updated.append(out)
        if not quality.get("policy_result"):
            continue
        before = policy_disposition(row.status, decision, quality)
        visible = before == ("reject", REASON)
        if not visible:
            # An override can hide a reserve. Undo must not resurrect it
            # after disabling the budget. Leave floor promotions intact.
            if decision.override is None or policy_disposition(
                    row.status, replace(decision, override=None), quality) != ("reject", REASON):
                continue
        clear_keep_budget(out)
        action, reason = policy_disposition(row.status, decision, quality)
        if (visible and action != "keep") or (not visible and (action, reason) != before):
            raise ValueError("Không thể khôi phục quyết định Đạt của ảnh Dự phòng.")
        quality["policy_result"] = dict(quality["policy_result"],
                                        final_action=action, final_reason=reason)
        count += int(visible)
    return updated, count
