"""Path-free decision receipts. Refilter updates the same catalog run in place."""
from collections import defaultdict
from hashlib import sha256
import json
import os

from ..core import disposition, policy_disposition


def _digest(value):
    return sha256(json.dumps(value, sort_keys=True, default=str, separators=(",", ":")).encode()).hexdigest()


def decision_snapshot(records, settings):
    """Compare membership, not the sequential labels assigned to scenes and poses."""
    rows, groups = {}, defaultdict(list)
    for row in records:
        key = row.asset.asset_id
        if not key or key != row.decision.asset_id or key in rows:
            raise ValueError("INVALID_REFILTER_ASSET_ID")
        q, dec = row.quality_evidence, row.decision
        policy = q.get("policy_result", {})
        burst = q.get("burst_v3", {})
        delivery = q.get("delivery_v9", {})
        budget = next((q[k] for k in ("keep_budget_v6", "keep_budget_v5", "keep_budget_v3",
                                      "keep_budget_v2", "keep_budget_v1") if k in q), {})
        action, reason = (policy_disposition(row.status, dec, q) if policy else (disposition(row), None))
        entry = dict(status=row.status, action=action, reason=reason, machine=dec.auto_keep,
                     winning=policy.get("winning"), base=policy.get("action"), rank=dec.machine_rank,
                     review=sorted(policy.get("context_review") or ()),
                     final=[policy.get("final_action"), policy.get("final_reason")],
                     override=dec.override, issues=sorted(dec.issues), reasons=sorted(dec.reason_codes),
                     source=_digest(row.source_fingerprints), conflict=row.asset.pair_conflict,
                     stale=bool(q.get("source_requires_reanalysis")),
                     protected=_digest({k: v for k, v in q.items()
                                        if k.startswith("merge_") or k in ("table_coverage", "table_toast")}),
                     burst=[burst.get(k) for k in ("state", "role", "representative_id", "replacement_asset_id")],
                     delivery=[delivery.get(k) for k in ("reason", "replacement_asset_id",
                                                           "legacy_representative_id", "cap")],
                     suspended=bool(delivery.get("suspended")),
                     witnesses=sorted(delivery.get("proof", {}).get("witness_ids", ())),
                     spares=sorted(delivery.get("proof", {}).get("spare_ids", ())),
                     budget=[budget.get(k) for k in ("role", "cause", "signal", "anchor_id")])
        rows[key] = entry
        for field, label in (("group", dec.group_id), ("scene", burst.get("scene_id")),
                             ("set", burst.get("set_id")), ("context", delivery.get("context_id")),
                             ("series", budget.get("series_id")), ("pose", budget.get("pose_id"))):
            if label is not None:
                groups[field, label].append(key)
    for (field, _), members in groups.items():
        signature = _digest(sorted(members))
        for key in members:
            rows[key][field] = signature
    return rows


def write_receipt(folder, kind, run_id, generation, trace_id, records, settings, metrics):
    """One local snapshot per QA click. No raw identifiers, images or model features."""
    if not (os.environ.get("OTIS_REFILTER_QA") == "1" or
            (settings.source_mode == "RAW_ONLY" and len(records) == 576)):
        return
    rows = decision_snapshot(records, settings)
    policy = settings.decision_policy or {}
    effective = {k: v for k, v in policy.items() if k not in ("id", "name", "custom_delivery_version")}
    receipt = dict(version=1, kind=kind, run_id=run_id, generation=generation, trace_id=trace_id,
                   settings=_digest(vars(settings)), profile=_digest(policy.get("id")),
                   effective=_digest(dict(vars(settings), decision_policy=effective)),
                   measurement=policy.get("raw_quality_version"), context=policy.get("context_review_version"),
                   source_mode=settings.source_mode, selector=policy.get("delivery_selector_version"),
                   profile_version=policy.get("custom_delivery_version"),
                   order=_digest(list(rows)), revisions=_digest([r.decision.revision for r in records]),
                   metrics=metrics, photos={
                       _digest(key): {k: v if k in ("action", "machine", "override", "suspended", "stale")
                                      else _digest(v) for k, v in entry.items()}
                       for key, entry in rows.items()})
    payload = json.dumps(receipt, separators=(",", ":"), allow_nan=False)
    with (folder / ("refilter-parity-" + trace_id + ".json")).open("x", encoding="utf8") as stream:
        stream.write(payload)
