"""v11.8 keep budget: at most N photos per shooting series, then an output ceiling.

Plan: docs/superpowers/plans/2026-12-08-otis-v11-8-keep-budget/ (PD-01..PD-10).

Runs last in DuplicateService.apply_groups, after V10 and table coverage, on
stored evidence only (no decode, no model). It never touches review/reject
photos, manual choices, merge sources or banquet table photos. Surplus keeps
receive a ``reserve`` marker; core.policy_disposition turns those into
("reject", "KEEP_BUDGET_RESERVE"), shown in the gallery as "Dự phòng".
"""
from __future__ import annotations

from collections import Counter
from math import floor, isfinite, sqrt
from time import perf_counter

KEY = "keep_budget_v1"
SUMMARY_KEY = "keep_budget_summary_v1"
REASON = "KEEP_BUDGET_RESERVE"
BACKGROUND_BREAK = 80.0      # mean-RGB distance; p95 of consecutive frames on the 576 calibration set
SUBJECT_PERSIST = 2          # frames a new subject count must hold before it starts a series
PROTECTED_KEYS = ("table_coverage", "table_toast")


def budget_options(policy):
    """Validated options when the snapshot enables the budget, else None."""
    options = (policy or {}).get("keep_budget")
    if not isinstance(options, dict):
        return None
    from ..domain.settings import validate_keep_budget_options
    validate_keep_budget_options(options)
    return options if options["enabled"] else None


def clear_keep_budget(record):
    record.quality_evidence.pop(KEY, None)
    record.quality_evidence.pop(SUMMARY_KEY, None)


def is_reserve(decision, quality):
    marker = quality.get(KEY)
    return (isinstance(marker, dict) and marker.get("version") == 1 and marker.get("role") == "reserve"
            and decision.override is None and not quality.get("merge_protected"))


def _id(row):
    return row.asset.asset_id


def _seconds(row):
    clock = getattr(row.asset, "capture_clock", None) or {}
    value = clock.get("seconds") if isinstance(clock, dict) else None
    if not (type(value) in (int, float) and isfinite(value)):
        value = getattr(row.asset, "captured_at", None)
    return value if type(value) in (int, float) and isfinite(value) else None


def _bucket(row):
    count = len(row.quality_evidence.get("subject_context", {}).get("face_ids", ()) or ())
    return min(count, 3)


def _background_jump(a, b):
    x, y = getattr(a, "color_signature", None), getattr(b, "color_signature", None)
    if not x or not y or len(x) < 3 or len(y) < 3:
        return False
    return sqrt(sum((p - q) ** 2 for p, q in zip(x[:3], y[:3]))) > BACKGROUND_BREAK


def _split_span(series, max_span_s):
    if len(series) < 2 or _seconds(series[-1]) - _seconds(series[0]) <= max_span_s:
        return [series]
    _, cut = max((_seconds(series[i]) - _seconds(series[i - 1]), -i) for i in range(1, len(series)))
    cut = -cut
    return _split_span(series[:cut], max_span_s) + _split_span(series[cut:], max_span_s)


def build_series(records, gap_s, max_span_s):
    """Contiguous capture runs; photos without a capture clock are their own series."""
    rows = [r for r in records if r.quality_evidence.get("policy_result")]
    timed = sorted((r for r in rows if _seconds(r) is not None), key=lambda r: (_seconds(r), r.asset.path.name, _id(r)))
    untimed = sorted((r for r in rows if _seconds(r) is None), key=lambda r: (r.asset.path.name, _id(r)))
    raw, current = [], []
    for i, row in enumerate(timed):
        if current:
            prev = current[-1]
            split = _seconds(row) - _seconds(prev) > gap_s or _background_jump(prev, row)
            if not split:
                bucket = _bucket(row)
                seen = Counter(_bucket(r) for r in current if _bucket(r))
                major = seen.most_common(1)[0][0] if seen else 0
                ahead = timed[i:i + SUBJECT_PERSIST]
                split = (bucket and major and bucket != major and len(ahead) == SUBJECT_PERSIST
                         and all(_bucket(r) == bucket for r in ahead))
            if split:
                raw.append(current)
                current = []
        current.append(row)
    if current:
        raw.append(current)
    series = [piece for run in raw for piece in _split_span(run, max_span_s)]
    return series + [[row] for row in untimed]


def _default_rank(members, settings):
    from .ranker import rank_group
    return [x.asset_id for x in rank_group(members, settings, editorial=True)]


def _protected(row):
    q = row.quality_evidence
    return row.decision.override is True or bool(q.get("merge_protected")) or any(k in q for k in PROTECTED_KEYS)


def _similarity(anchor, row):
    a, b = getattr(anchor, "phash", None), getattr(row, "phash", None)
    if not a or not b or len(a) != 32 or len(b) != 32:
        return 0
    from ..analysis import hamming_distance256
    return 256 - hamming_distance256(a, b)


def _relative_quality(anchor, row):
    a, b = getattr(anchor, "sharpness", None), getattr(row, "sharpness", None)
    if type(a) in (int, float) and type(b) in (int, float) and isfinite(a) and isfinite(b) and a > 0:
        return b / a
    return 1.0


def _sync_final(rows):
    """Keep stored policy_result.final_action/final_reason equal to the live disposition."""
    from ..core import policy_disposition
    for row in rows:
        result = row.quality_evidence.get("policy_result")
        if isinstance(result, dict):
            action, reason = policy_disposition(row.status, row.decision, row.quality_evidence)
            result.update(final_action=action, final_reason=reason)


def apply_keep_budget(records, settings, should_cancel=None, *, rank=None):
    """Mark surplus keeps as reserve. Returns the summary, or None when disabled."""
    from ..core import policy_disposition
    from .lean_retrieval_v10 import check
    touched = {id(row) for row in records if KEY in row.quality_evidence}
    for row in records:
        clear_keep_budget(row)
    options = budget_options(getattr(settings, "decision_policy", None))
    if options is None or getattr(settings, "workflow_version", 2) != 3:
        _sync_final([row for row in records if id(row) in touched])
        return None
    start = perf_counter()
    rank = rank or _default_rank
    cap = options["per_series_cap"]
    total = len(records)
    series = build_series(records, options["series_gap_s"], options["series_max_span_s"])
    stats = Counter()
    extras = []          # (position, anchor, row, series_id) eligible for ceiling trims
    keep_before = sum(policy_disposition(r.status, r.decision, r.quality_evidence)[0] == "keep"
                      for r in records if r.quality_evidence.get("policy_result"))
    for number, members in enumerate(series, 1):
        check(should_cancel)
        sid = f"kb-{number:04d}"
        keeps = [r for r in members
                 if policy_disposition(r.status, r.decision, r.quality_evidence)[0] == "keep"]
        if not keeps:
            continue
        protected = [r for r in keeps if _protected(r)]
        free = [r for r in keeps if not _protected(r)]
        for row in protected:
            row.quality_evidence[KEY] = dict(version=1, role="protected", series_id=sid, position=0,
                                             cause=None, anchor_id=None, anchor_name=None)
        stats["protected"] += len(protected)
        if not free:
            continue
        order = list(rank(free, settings))
        by_id = {_id(r): r for r in free}
        order = [k for k in order if k in by_id]
        order += [_id(r) for r in sorted((r for r in free if _id(r) not in order),
                                         key=lambda r: (-(r.sharpness or 0), _id(r)))]
        ranked = [by_id[k] for k in order]
        # Protected photos fill slots first; without them, the best free photo is the floor.
        allowance = max(cap - len(protected), 0) if protected else cap
        anchor = protected[0] if protected else ranked[0]
        if not protected:
            stats["floor"] += 1
        for index, row in enumerate(ranked, 1):
            kept = index <= allowance
            marker = dict(version=1, role="keep" if kept else "reserve", series_id=sid,
                          position=len(protected) + index, cause=None if kept else "CAP",
                          anchor_id=None if row is anchor else _id(anchor),
                          anchor_name=None if row is anchor else anchor.asset.path.name)
            row.quality_evidence[KEY] = marker
            if not kept:
                stats["reserved_cap"] += 1
            elif row is not anchor:
                extras.append((marker["position"], anchor, row))
    keep_after = keep_before - stats["reserved_cap"]
    limit = floor(total * options["target_max_percent"] / 100)
    if keep_after > limit:
        extras.sort(key=lambda e: (-e[0], -_similarity(e[1], e[2]), _relative_quality(e[1], e[2]), _id(e[2])))
        for _, _, row in extras:
            if keep_after <= limit:
                break
            check(should_cancel)
            row.quality_evidence[KEY].update(role="reserve", cause="CEILING")
            stats["reserved_ceiling"] += 1
            keep_after -= 1
    summary = dict(version=1, series=len(series), floor=stats["floor"], protected=stats["protected"],
                   extras_kept=keep_after - stats["floor"] - stats["protected"],
                   reserved_cap=stats["reserved_cap"], reserved_ceiling=stats["reserved_ceiling"],
                   keep_before=keep_before, keep_after=keep_after, denominator=total,
                   target_min=options["target_min_percent"], target_max=options["target_max_percent"],
                   over_ceiling=keep_after > limit,
                   below_min=total > 0 and keep_after * 100 < options["target_min_percent"] * total,
                   per_series_cap=cap, elapsed_ms=round((perf_counter() - start) * 1000, 2))
    _sync_final([row for row in records if id(row) in touched or KEY in row.quality_evidence])
    if records:
        records[0].quality_evidence[SUMMARY_KEY] = summary
    from ..diagnostics import timing
    timing.mark("KEEP_BUDGET_SUMMARY", **summary)
    return summary


def budget_status(records):
    summary = next((r.quality_evidence.get(SUMMARY_KEY) for r in records
                    if r.quality_evidence.get(SUMMARY_KEY)), None)
    if not summary or not summary.get("denominator"):
        return ""
    from ..core import policy_disposition
    reserve = sum(policy_disposition(r.status, r.decision, r.quality_evidence) == ("reject", REASON)
                  for r in records if r.quality_evidence.get("policy_result"))
    keep = sum(policy_disposition(r.status, r.decision, r.quality_evidence)[0] == "keep"
               for r in records if r.quality_evidence.get("policy_result"))
    total = summary["denominator"]
    text = f"Ngân sách: Đạt {keep}/{total} ({keep * 100 / total:.1f}%) · Dự phòng {reserve}"
    if summary.get("over_ceiling"):
        text += " · vượt trần do phủ loạt"
    if summary.get("below_min"):
        text += " · dưới mốc"
    return text
