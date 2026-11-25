"""Counts and predicates for the same collection of gallery records."""
from collections import Counter
from typing import NamedTuple

from ..core import disposition, policy_disposition, record_outcome
from .issue_presentation import ISSUE_MEANINGS, _LABEL, dominant_issue

LABELS = {
    **_LABEL,
    "MANUAL_KEEP": "Bạn đã giữ", "MANUAL_REJECT": "Bạn đã bỏ",
    "REPRESENTATIVE": "Ảnh đại diện", "MERGE_PROTECTED": "Giữ làm nguồn ghép",
    "VARIANT": "Biến thể khác", "COORDINATED_POSE": "Động tác đồng loạt",
    "NO_ISSUE": "Chưa phát hiện lỗi", "NO_CONFIRMED_DEFECT": "Chưa thấy lỗi rõ ở chủ thể",
    "SHARP_SUBJECT": "Mặt chủ thể đủ nét",
    "OPEN_EYES": "Chủ thể mở mắt", "REVIEW_PAIR": "Cùng cảnh cần so",
    "SIMILAR_REVIEW": "Hai ảnh tương tự cần so", "CONFIRMED_DUPLICATE": "Trùng đã xác nhận",
    "PENDING": "Chờ phân tích", "UNSUPPORTED": "Định dạng chưa hỗ trợ",
    "STALE_SOURCE": "Nguồn đã đổi", "STALE_MEASUREMENTS": "Cần cập nhật phép đo",
    "KEPT": "Giữ theo kết quả lọc", "REJECTED": "Bỏ theo kết quả lọc", "UNDECIDED": "Chưa quyết định",
}
MEANINGS = {
    **ISSUE_MEANINGS,
    "SHARP_SUBJECT": "Độ nét các vùng mặt chủ thể đã đo đều đạt ngưỡng của phiên.",
    "OPEN_EYES": "Các chủ thể được xét đều có phép đo mặt hợp lệ và tín hiệu mắt mở.",
    "MANUAL_KEEP": "Bạn đã chọn Giữ cho tấm này.", "MANUAL_REJECT": "Bạn đã chọn Bỏ cho tấm này.",
    "REPRESENTATIVE": "Tấm đang giữ để đại diện cho các ảnh có thể thay thế được.",
    "VARIANT": "Máy ghi nhận khác biệt về dáng, cử chỉ, nét mặt hoặc bố cục.",
    "REVIEW_PAIR": "Cần so trực tiếp hai tấm trước khi chọn một tấm thay cho tấm kia.",
}
POSITIVE = {"REPRESENTATIVE", "MERGE_PROTECTED", "VARIANT", "COORDINATED_POSE", "OPEN_EYES",
            "NO_ISSUE", "NO_CONFIRMED_DEFECT", "MANUAL_KEEP", "KEPT", "SHARP_SUBJECT"}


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
        return codes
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
    return codes


HIDDEN_GALLERY_SIGNS = {"SHARP_SUBJECT", "OPEN_EYES", "REPRESENTATIVE"}


def gallery_tags(record):
    return tags(record) - HIDDEN_GALLERY_SIGNS


def matches(record, key):
    if key == "DUPLICATE" and record.quality_evidence.get("burst_v3", {}).get("set_id"):
        return True
    if key.startswith("why/"):
        return primary_reason(record) == key[4:]
    if key.startswith("tag/"):
        return key[4:] in tags(record)
    return record.decision.matches_review_issue(key)


def breakdown(records):
    reasons, signs = Counter(), Counter()
    for record in records:
        reasons[primary_reason(record)] += 1
        signs.update(tags(record))
    return reasons, signs


QUICK_FILTERS = {
    "KEEP": ("VARIANT", "MANUAL_KEEP"),
    "REVIEW": ("EYE_UNCERTAIN", "SIMILAR_REVIEW"),
    "REJECT": ("CONFIRMED_DUPLICATE", "MANUAL_REJECT"),
}
OVERVIEW_FILTERS = ("BLUR", "EYES_CLOSED", "DUPLICATE", "SAME_MOMENT")


class IndexedPhoto(NamedTuple):
    category: str
    keys: frozenset[str]
    signs: frozenset[str]


class ReviewFilterIndex:
    """Freeze each asset's contribution so in-place edits can subtract its previous counts."""

    def __init__(self):
        self.photos = {}
        self.counts = {category: Counter() for category in ("ALL", *QUICK_FILTERS)}
        self.extra_keys = set()

    def update(self, record):
        category = {"keep": "KEEP", "review": "REVIEW", "reject": "REJECT"}.get(disposition(record), "")
        reason = primary_reason(record)
        signs = tags(record, reason=reason) - HIDDEN_GALLERY_SIGNS
        keys = {"ANY", "why/" + reason, *record.decision.issues}
        keys.update("tag/" + code for code in signs)
        keys.update(key for key in OVERVIEW_FILTERS if matches(record, key))
        entry = IndexedPhoto(category, frozenset(keys), frozenset(signs))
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
