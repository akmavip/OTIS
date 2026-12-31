"""Counts and predicates for the same collection of gallery records."""
from collections import Counter
from typing import NamedTuple

from ..core import disposition, policy_disposition, record_outcome
from .issue_presentation import DELIVERY_LABELS, ISSUE_MEANINGS, _LABEL, dominant_issue

VARIANT_KEY = "tag/VARIANT"
MOMENT_KEY = "tag/SAME_MOMENT"

BATCH_ACTIONS = {
    "ALL": ("keep", "reject"),
    "KEEP": ("reject", "variants", "moments"),
    "REVIEW": ("keep", "reject"),
    "REJECT": ("keep",),
    "RESERVE": ("keep",),
}


class MaskHistory:
    """Interleave temporary filter edits with catalog reviews without persisting filters."""

    def __init__(self):
        self.past = []
        self.future = []

    def record(self, before, after):
        if before != after:
            self.past.append((before, after))
            self.future.clear()

    def pending(self, undo):
        stack = self.past if undo else self.future
        return bool(stack and stack[-1] is not None)

    def step(self, undo):
        source, dest = (self.past, self.future) if undo else (self.future, self.past)
        change = source.pop() if source else None
        dest.append(change)
        if change is not None:
            return change[0 if undo else 1]

    def review_committed(self, undo, redo):
        if undo or redo:
            if self.past or self.future:
                self.step(undo)
        else:
            self.future.clear()
            if self.past:
                self.past.append(None)


_VARIANT_PREFIX = "variant:"  # Session-only, never a public filter row.


def _prefix(key):
    if key == VARIANT_KEY:
        return _VARIANT_PREFIX
    if key == MOMENT_KEY:
        return "moment:"
    return f"local:{key}:"


def scoped_mask(current, key, members, selected, *, included):
    """Assign one filter within a frozen selection, preserving all other filters."""
    affected = members.intersection(selected)
    if not affected or (key in current and not included):
        return frozenset(current)
    prefix = _prefix(key)
    if key in current:
        return (frozenset(current) - {key}).union(prefix + aid for aid in members - affected)
    tokens = {prefix + aid for aid in affected}
    return frozenset(current).difference(tokens) if included else frozenset(current).union(tokens)


def variant_mask(current, variants, selected, *, included):
    return scoped_mask(current, VARIANT_KEY, set(variants), selected, included=included)


def moment_mask(current, moments, selected, *, included):
    return scoped_mask(current, MOMENT_KEY, set(moments), selected, included=included)


def keep_excluded(entry, aid, mask):
    return entry.category == "KEEP" and (
        not entry.keys.isdisjoint(mask) or any(_prefix(k) + aid in mask for k in entry.keys)
    )


def batch_variant_mask(index, category, selected, current):
    """Preview or apply the same local exclusion for a visible multi-selection."""
    current = frozenset(current)
    if index is None or "variants" not in BATCH_ACTIONS.get(category, ()) or len(selected) < 2:
        return current
    variants = set()
    for aid in selected:
        entry = index.photos.get(aid)
        if entry is None:
            return current  # Stale selection. Do not partially apply it.
        if (entry.category == "KEEP" and VARIANT_KEY in entry.keys
                and not keep_excluded(entry, aid, current)):
            variants.add(aid)
    return variant_mask(current, variants, selected, included=False)


def batch_moment_mask(index, category, selected, current):
    """Preview or apply the same local exclusion for visible same-moment photos."""
    current = frozenset(current)
    if index is None or "moments" not in BATCH_ACTIONS.get(category, ()) or len(selected) < 2:
        return current
    moments = set()
    for aid in selected:
        entry = index.photos.get(aid)
        if entry is None:
            return current
        if (entry.category == "KEEP" and MOMENT_KEY in entry.keys
                and not keep_excluded(entry, aid, current)):
            moments.add(aid)
    return moment_mask(current, moments, selected, included=False)


def filter_counts(index, mask, scope=None):
    """Per-filter state is independent of overlapping exclusions."""
    totals, hidden = Counter(), Counter()
    for aid in index.photos if scope is None else scope:
        entry = index.photos.get(aid)
        if entry and entry.category == "KEEP":
            totals.update(entry.keys)
            hidden.update(k for k in entry.keys if k in mask or _prefix(k) + aid in mask)
    return totals, hidden


def variant_hidden(current, asset_id):
    return VARIANT_KEY in current or _VARIANT_PREFIX + asset_id in current


# v11.18 PD-02: variants are shown by default again (v11.2 had hidden them).
DEFAULT_KEEP_EXCLUSIONS = frozenset()


def completed_footer(title, total, kept, records):
    from ..culling.keep_budget import SUMMARY_KEY6

    text = f"{title} {total:,} ảnh".replace(",", ".")
    if not total:
        return text
    rate = f"{100 * kept / total:.1f}".removesuffix(".0").replace(".", ",")
    text += f" · Tỷ lệ Đạt {rate}%"
    summary = next((r.quality_evidence[SUMMARY_KEY6] for r in records
                    if r.quality_evidence.get(SUMMARY_KEY6)), {})
    if (summary.get("fit_mode") == "range" and isinstance(summary.get("target_min"), int)
            and isinstance(summary.get("target_max"), int)):
        maximum = summary["target_max"]
        limit = summary.get("range_hi", total * maximum // 100)
        target = f"{summary['target_min']}–{maximum}%"
    elif isinstance(summary.get("fit_target"), int):
        limit = summary["fit_target"]
        target = f"{limit} ảnh"
    else:
        return text
    if kept > limit:
        return text + f" · Vượt mục tiêu {kept - limit} ảnh"
    return text + f" · Mục tiêu {target}"


def reset_keep_exclusions(current, *, preserve_variant=False):
    """Reset the mask for a new display session or for a changed snapshot.

    ``preserve_variant`` keeps the photographer's own variant choice.
    """
    if preserve_variant:
        return frozenset(k for k in current if k == VARIANT_KEY or k == MOMENT_KEY
                         or k.startswith(_VARIANT_PREFIX) or k.startswith("moment:"))
    return DEFAULT_KEEP_EXCLUSIONS


LABELS = {
    **_LABEL, **DELIVERY_LABELS,
    "MANUAL_KEEP": "Giữ theo lựa chọn đã lưu", "MANUAL_REJECT": "Bỏ theo lựa chọn đã lưu",
    "REPRESENTATIVE": "Đại diện nhóm", "REPRESENTATIVE_MOMENT": "Đại diện nhóm",
    "MERGE_PROTECTED": "Nguồn ghép", "MERGE_SOURCE": "Nguồn ghép",
    "VARIANT": "Biến thể khác", "COORDINATED_POSE": "Động tác đồng loạt",
    "NO_ISSUE": "Ảnh đơn đạt", "NO_CONFIRMED_DEFECT": "Ảnh đơn đạt",
    "KEEP_BUDGET_RESERVE": "Dự phòng · vượt giới hạn số ảnh",
    "CAUTIOUS_POSE_REVIEW": "Cùng tư thế, khác khoảnh khắc · Thận trọng",
    "SHARP_SUBJECT": "Mặt chủ thể đủ nét", "OPEN_EYES": "Chủ thể mở mắt",
    "REVIEW_PAIR": "Cần chọn 1 trong nhóm", "SIMILAR_REVIEW": "Cần chọn 1 trong nhóm",
    "CONFIRMED_DUPLICATE": "Trùng",
    "COMPACT_SHOOT": "Thu gọn lượt chụp",
    "PENDING": "Chờ phân tích",
    "STALE_SOURCE": "Nguồn đã đổi", "STALE_MEASUREMENTS": "Cần cập nhật phép đo",
    "KEPT": "Đạt", "REJECTED": "Bỏ", "UNDECIDED": "Chưa quyết định",
    "SUSPECT_REJECT": "App tự bỏ vì nghi lỗi mắt", "SUSPECT_REVIEW": "Nghi lỗi · cần xem",
    "SUSPECT_OUTSIDE_QUOTA": "Nghi ngờ ngoài hạn mức", "POSED_CLOSED_EYES": "Nhắm mắt tạo dáng",
}
MEANINGS = {
    **ISSUE_MEANINGS,
    "TABLE_TOAST_UNCERTAIN": "Ảnh mời bàn được giữ, nhưng chưa xác minh được đôi chính hoặc chất lượng vùng mặt.",
    "COMPACT_SHOOT": "Đã giữ ảnh thay thế trong cùng lượt chụp được xác minh.",
    "KEEP_BUDGET_RESERVE": "Ảnh tương tự hoặc vượt giới hạn số lượng. Bấm Giữ để đưa về Đạt.",
    "CAUTIOUS_POSE_REVIEW": "Cùng tư thế, khác khoảnh khắc. Bạn muốn giữ ảnh này?",
    "SHARP_SUBJECT": "Độ nét các vùng mặt chủ thể đã đo đều đạt ngưỡng của phiên.",
    "OPEN_EYES": "Các chủ thể được xét đều có phép đo mặt hợp lệ và tín hiệu mắt mở.",
    "MANUAL_KEEP": "Có lựa chọn Giữ đã lưu cho tấm này.",
    "MANUAL_REJECT": "Có lựa chọn Bỏ đã lưu cho tấm này.",
    "REPRESENTATIVE": "Tấm đang giữ để đại diện cho các ảnh có thể thay thế được.",
    "LESS_REVIEW_BEST_AVAILABLE": "Ảnh đại diện do Ít duyệt chọn. Xem các dấu hiệu của ảnh trước khi giao.",
    "VARIANT": "Máy ghi nhận khác biệt về dáng, cử chỉ, nét mặt hoặc bố cục.",
    "REVIEW_PAIR": "Cần so trực tiếp hai tấm trước khi chọn một tấm thay cho tấm kia.",
    "DUPLICATE": "Ảnh dư: đã giữ một tấm khác cùng khoảnh khắc.",
    "SUSPECT_REJECT": "Nhiều số đo cùng cho thấy lỗi mắt nên app tự bỏ. Bạn vẫn đổi lại được.",
    "SUSPECT_REVIEW": "Có dấu hiệu lỗi nhưng chưa chắc; nằm trong hạn mức Duyệt.",
    "SUSPECT_OUTSIDE_QUOTA": "Có dấu hiệu lỗi nhẹ nhưng vượt hạn mức Duyệt nên vẫn để ở Đạt.",
    "SIMILAR_REVIEW": "Hai tấm gần giống nhau; chọn giữ một tấm.",
    "MERGE_SOURCE": "Cặp ảnh dùng để ghép mặt; giữ cả hai hoặc bỏ cả hai.",
    "POSED_CLOSED_EYES": "Nhắm mắt có chủ đích (tạo dáng, hôn, cả loạt đều nhắm).",
    "COORDINATED_POSE": "Cả nhóm cùng làm một động tác.",
}
DISPLAY_GROUPS = {
    "Bỏ": ("EYES_CLOSED", "BLUR", "DARK_IMAGE", "DUPLICATE", "SUSPECT_REJECT", "TURNED_AWAY", "UNREADABLE", "RAW_UNSUPPORTED"),
    "Cảnh báo": ("TABLE_TOAST_UNCERTAIN", "SIMILAR_REVIEW", "SUSPECT_REVIEW", "POSSIBLE_OUTSIDER", "FACE_REGION_UNCERTAIN",
                 "HEAD_DOWN_EYE", "AWAY_FROM_CAMERA", "SUSPECT_OUTSIDE_QUOTA", "FACE_CHECK_UNAVAILABLE", "PAIR_CONFLICT"),
    "Quan hệ nhóm": ("REPRESENTATIVE", "VARIANT", "COORDINATED_POSE", "MERGE_SOURCE", "POSED_CLOSED_EYES"),
    "Lựa chọn của bạn": ("MANUAL_KEEP", "MANUAL_REJECT"),
}
POSITIVE = {"REPRESENTATIVE", "MERGE_PROTECTED", "VARIANT", "COORDINATED_POSE", "OPEN_EYES",
            "NO_ISSUE", "NO_CONFIRMED_DEFECT", "MANUAL_KEEP", "KEPT", "SHARP_SUBJECT",
            "LESS_REVIEW_BEST_AVAILABLE", "TABLE_TOAST_KEEP"}
HIDDEN_CODES = frozenset({"NO_ISSUE", "NO_CONFIRMED_DEFECT", "SHARP_SUBJECT", "OPEN_EYES", "KEPT",
                          "REJECTED", "UNDECIDED", "FACE_NOT_VISIBLE", "EYE_UNCERTAIN", "TILT_WARNING"})
SIGN_ALIASES = {"SHOOT_CONTEXT_REDUNDANT":"COMPACT_SHOOT", "SMALL_POSE_VARIANT":"COMPACT_SHOOT", "CONTEXT_CAP":"COMPACT_SHOOT", "DELIVERY_BUDGET":"COMPACT_SHOOT",
                "BLUR_SUSPECTED_GLOBAL": "BLUR", "MOTION_BLUR": "BLUR", "SAME_MOMENT": "DUPLICATE",
                "CONFIRMED_DUPLICATE": "DUPLICATE", "REVIEW_PAIR": "SIMILAR_REVIEW",
                "EDGE_INTRUDER": "POSSIBLE_OUTSIDER", "REPRESENTATIVE_MOMENT": "REPRESENTATIVE",
                "NO_CONFIRMED_DEFECT": "NO_ISSUE", "MERGE_PROTECTED": "MERGE_SOURCE"}


def canonical(code):
    return SIGN_ALIASES.get(code, code)


def primary_reason(record):
    q, d = record.quality_evidence, record.decision
    if q.get("policy_result"):
        action, reason = policy_disposition(record.status, d, q)
        if reason == "MANUAL":
            return "MANUAL_KEEP" if action == "keep" else "MANUAL_REJECT"
        if action == "keep" and reason in {"CONFIRMED_DUPLICATE", "REPRESENTATIVE_MOMENT"} and (
                q.get("burst_v3", {}).get("representative_id") == record.asset.asset_id):
            return "REPRESENTATIVE"
        return reason
    if d.override is not None:
        return "MANUAL_KEEP" if d.override else "MANUAL_REJECT"
    if record.status != "OK":
        return record.status
    outcome = record_outcome(record)
    if outcome is True:
        return "KEPT" if d.issues else "NO_ISSUE"
    return dominant_issue(d.issues) or ("REJECTED" if outcome is False else "UNDECIDED")


def tags(record, *, reason=None):
    codes = set(record.decision.issues)
    if record.workflow_version != 3 and not record.quality_evidence.get("burst_v3"):
        return {canonical(c) for c in codes} - HIDDEN_CODES
    codes.add(reason if reason is not None else primary_reason(record))
    rel = record.quality_evidence.get("burst_v3", {})
    if rel.get("state") == "VARIANT":
        codes.add("VARIANT")
    elif rel.get("state") == "REVIEW":
        codes.add("REVIEW_PAIR")
    if rel.get("representative_id") == record.asset.asset_id and record_outcome(record) is True:
        codes.add("REPRESENTATIVE")
    if record.status == "OK" and not record.quality_evidence.get("source_requires_reanalysis") and (
            "METRICS_CACHE_STALE_REANALYZE" not in record.diagnostics):
        codes.update(record.quality_evidence.get("policy_result", {}).get("positive_signs", ()))
        chosen = set(record.quality_evidence.get("subject_context", {}).get("face_ids", ()))
        faces = [f for f in record.face_evidence.get("face_observations", ()) if f.get("face_id") in chosen]
        if chosen and {f["face_id"] for f in faces} == chosen and all(
                f.get("validity") == "VALID" and f.get("eye_status") == "OPEN" for f in faces):
            codes.add("OPEN_EYES")
    if record.quality_evidence.get("merge_protected"):
        codes.add("MERGE_SOURCE")
    if "table_toast" in record.quality_evidence and record_outcome(record) is True:
        from ..culling.table_toast import TABLE_TOAST_UNCERTAIN, enabled_for_profile, toast_lead_state

        profile = record.quality_evidence.get("policy_result", {}).get("profile", {})
        if enabled_for_profile(profile) and toast_lead_state(record.quality_evidence) == "uncertain":
            codes.add(TABLE_TOAST_UNCERTAIN)
    return {canonical(c) for c in codes} - HIDDEN_CODES


HIDDEN_GALLERY_SIGNS = {"SHARP_SUBJECT", "OPEN_EYES", "REPRESENTATIVE"}


def gallery_tags(record):
    if record.workflow_version != 3 and not record.quality_evidence.get("burst_v3"):
        return tags(record) - HIDDEN_GALLERY_SIGNS
    if disposition(record) == "keep":
        return set()
    reason = canonical(primary_reason(record))
    return set() if reason in HIDDEN_CODES else {reason}


def matches(record, key):
    if key == "DUPLICATE" and record.quality_evidence.get("burst_v3", {}).get("set_id"):
        return True
    if key.startswith("why/"):
        return canonical(primary_reason(record)) == key[4:]
    if key.startswith("tag/"):
        return key[4:] in tags(record)
    return record.decision.matches_review_issue(key)


def breakdown(records):
    reasons, signs = Counter(), Counter()
    for record in records:
        reasons[canonical(primary_reason(record))] += 1
        signs.update(tags(record))
    return reasons, signs


QUICK_FILTERS = {
    "KEEP": ("VARIANT", "MANUAL_KEEP"),
    "REVIEW": ("SUSPECT_REVIEW", "SIMILAR_REVIEW"),
    "REJECT": ("DUPLICATE", "COMPACT_SHOOT", "MANUAL_REJECT"),
    "RESERVE": (),          # v11.8 keep budget "Dự phòng"
}
OVERVIEW_FILTERS = ("BLUR", "EYES_CLOSED", "DUPLICATE")


class IndexedPhoto(NamedTuple):
    category: str
    keys: frozenset[str]
    signs: frozenset[str]


def indexed_photo(record):
    """Shared membership for gallery counts, exclusion and COPY selection."""
    category = {"keep": "KEEP", "review": "REVIEW", "reject": "REJECT"}.get(disposition(record), "")
    reason = canonical(primary_reason(record))
    if category == "REJECT" and reason == "KEEP_BUDGET_RESERVE":
        category = "RESERVE"
    signs = tags(record, reason=reason) - HIDDEN_GALLERY_SIGNS
    keys = {"ANY", "why/" + reason, *(canonical(c) for c in record.decision.issues)}
    keys.update("tag/" + code for code in signs)
    # The aggregate variant filter also includes scene pairs needing comparison.
    # Only membership changes: signs are used by the actual photo/card badges.
    if record.quality_evidence.get("burst_v3", {}).get("state") == "REVIEW":
        keys.add("tag/VARIANT")
    if record.quality_evidence.get("burst_v3", {}).get("state") == "MOMENT":
        keys.add(MOMENT_KEY)
    if VARIANT_KEY in keys and category == "KEEP":
        keys.add(_VARIANT_PREFIX + record.asset.asset_id)
    keys.update(key for key in OVERVIEW_FILTERS if matches(record, key))
    return IndexedPhoto(category, frozenset(keys), frozenset(signs))


def history_card_summary(entry, index=None):
    """Use unmasked tab counts. Catalog metadata combines rejects and reserves."""
    if index is None:
        kept, review = entry.kept, entry.review_count
        rest = f"Bỏ + dự phòng {entry.rejected}"
    else:
        kept, review, rejected, reserve = (
            index.counts[key]["ANY"] for key in ("KEEP", "REVIEW", "REJECT", "RESERVE")
        )
        rest = f"Bỏ {rejected} · Dự phòng {reserve}"
    return f"{entry.total} ảnh · Đạt {kept} · Duyệt {review}\n{rest}"


def eligible_keep_ids(index, excluded_keys):
    excluded = frozenset(excluded_keys) - {"ANY"}
    return frozenset(asset_id for asset_id, entry in index.photos.items()
                     if entry.category == "KEEP" and not keep_excluded(entry, asset_id, excluded))


def transfer_group_name(keep, has_reserves):
    if keep:
        return "ảnh đạt"
    return "ảnh bỏ và dự phòng" if has_reserves else "ảnh bỏ"


def select_export_records(records, *, keep, excluded_keys=(), expected_keep_ids=None):
    """Never use gallery visibility or modify a persisted decision."""
    selected = [r for r in records if record_outcome(r) is keep]
    excluded = frozenset(excluded_keys) - {"ANY"}
    if keep is not True or not excluded:
        if keep is True and expected_keep_ids is not None and (
                frozenset(r.asset.asset_id for r in selected)!=frozenset(expected_keep_ids)):
            raise ValueError("KEEP_SELECTION_CHANGED")
        return selected
    kept = {}
    for row in selected:
        entry = indexed_photo(row)
        if entry.category == "KEEP" and not keep_excluded(entry, row.asset.asset_id, excluded):
            kept.setdefault(row.asset.asset_id, row)
    if expected_keep_ids is not None and frozenset(kept) != frozenset(expected_keep_ids):
        raise ValueError("Tập ảnh Đạt đã thay đổi. Hãy đóng và mở lại kế hoạch sao chép.")
    return list(kept.values())


class ReviewFilterIndex:
    """Freeze each asset's contribution so in-place edits can subtract its previous counts."""

    def __init__(self):
        self.photos = {}
        self.counts = {category: Counter() for category in ("ALL", *QUICK_FILTERS)}
        self.extra_keys = set()

    def update(self, record):
        entry = indexed_photo(record)
        category, keys, signs = entry
        reason = next(key[4:] for key in keys if key.startswith("why/"))
        asset_id = record.asset.asset_id
        old = self.photos.get(asset_id)
        if entry == old:
            return
        if old:
            self.counts["ALL"].subtract(old.keys)
            if old.category:
                self.counts[old.category].subtract(old.keys)
        self.photos[asset_id] = entry
        self.counts["ALL"].update(keys)
        if category:
            self.counts[category].update(keys)
        if reason not in LABELS:
            self.extra_keys.add("why/" + reason)
        self.extra_keys.update("tag/" + code for code in signs if code not in LABELS)


class UnifiedFilterChoice(NamedTuple):
    key: str
    section: int
    label: str
    count: int
    included: bool


def filter_search_text(value):
    """Match Vietnamese names with or without tone marks, including đ."""
    from unicodedata import normalize, combining
    return "".join(c for c in normalize("NFD", value.casefold().replace("đ", "d"))
                   if not combining(c))


def unified_filter_choices(index, category, excluded_keys=(), selected_key="ANY", query=""):
    """One presentation row per exact key; do not alias different predicates."""
    counts = index.counts[category]
    excluded = frozenset(excluded_keys) - {"ANY"} if category == "KEEP" else frozenset()
    names = {
        "BLUR": (0, "Mờ / rung · nhóm"),
        "EYES_CLOSED": (0, "Mắt · nhóm"),
        "DUPLICATE": (0, "Trùng / cùng khoảnh khắc"),
    }
    for kind, section in (("why", 1), ("tag", 2)):
        for code, label in LABELS.items():
            if code in SIGN_ALIASES or (kind == "tag" and code in HIDDEN_CODES):
                continue
            if code in HIDDEN_GALLERY_SIGNS and (kind == "tag" or code != "REPRESENTATIVE"):
                continue
            if code == "REPRESENTATIVE":
                label = "Chọn từ nhóm trùng"
            names[f"{kind}/{code}"] = (section, label)
    for key in index.extra_keys | excluded | {selected_key}:
        if key not in names and "/" in key:
            kind, code = key.split("/", 1)
            if kind in {"why", "tag"}:
                names[key] = (1 if kind == "why" else 2, LABELS.get(code, code))
    terms = filter_search_text(query).split()
    choices = []
    for key, (section, label) in names.items():
        count = counts[key]
        if count <= 0 and key != selected_key and key not in excluded:
            continue
        # Distinguish exact reasons from similarly named signs and overview groups.
        if section == 1:
            label += " · lý do chính"
        searchable = filter_search_text(f"{label} {key.replace('/', ' ').replace('_', ' ')}")
        if all(term in searchable for term in terms):
            choices.append(UnifiedFilterChoice(key, section, label, count, key not in excluded))
    return tuple(sorted(choices, key=lambda r: (r.section, -r.count, r.label.casefold(), r.key)))


def updated_filter_exclusions(excluded_keys, key, included):
    """An explicit checkbox assignment, not a toggle inferred from stale state."""
    keys = set(excluded_keys) - {"ANY"}
    prefix = _prefix(key)
    keys = {k for k in keys if not k.startswith(prefix)}
    if key != "ANY":
        if included:
            keys.discard(key)
        else:
            keys.add(key)
    return frozenset(keys)
