"""CM11: user-approved issue priority and distinct border/badge colors."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Iterable

from ..core import needs_review, record_outcome


ISSUE_ORDER=(
    "DUPLICATE","BLUR","BLUR_SUSPECTED_GLOBAL","EYES_CLOSED","HEAD_DOWN_EYE","EYE_UNCERTAIN",
    "TILT_WARNING","DARK_IMAGE","UNREADABLE","RAW_UNSUPPORTED"
)
_COLOR={
    "SAME_MOMENT":"#D7BA70",
    "DUPLICATE":"#F2C94C",
    "BLUR":"#F28A4B",
    "BLUR_SUSPECTED_GLOBAL":"#EDB75A",
    "EYES_CLOSED":"#EF5350",
    "EYE_UNCERTAIN":"#D99758",
    "FACE_CHECK_UNAVAILABLE":"#D99758",
    "HEAD_DOWN_EYE":"#A47AF4",
    "TILT_WARNING":"#D9A65C",
    "DARK_IMAGE":"#66A6DF",
    "UNREADABLE":"#9C9C9C",
    "RAW_UNSUPPORTED":"#8B919B",
    "MOTION_BLUR":"#F28A4B",
    "EDGE_INTRUDER":"#D99758",
    "TURNED_AWAY":"#D99758",
}
_LABEL={
    "SAME_MOMENT":"Trùng",
    "DUPLICATE":"Trùng",
    "BLUR":"Mờ / rung",
    "BLUR_SUSPECTED_GLOBAL":"Mờ / rung",
    "MOTION_BLUR":"Mờ / rung",
    "EYES_CLOSED":"Nhắm mắt",
    "EYE_UNCERTAIN":"Mắt chưa chắc",
    "HEAD_DOWN_EYE":"Cúi xuống / nhìn xuống",
    "TILT_WARNING":"Ảnh nghiêng",
    "FACE_CHECK_UNAVAILABLE":"Chưa kiểm tra được mặt và mắt",
    "FACE_NOT_VISIBLE":"Thấy người, chưa thấy mặt",
    "FACE_REGION_UNCERTAIN":"Vùng mặt bị che",
    "AWAY_FROM_CAMERA":"Hướng đầu hoặc mắt lệch máy",
    "POSSIBLE_OUTSIDER":"Có người/tay lọt khung",
    "EDGE_INTRUDER":"Có người/tay lọt khung",
    "TURNED_AWAY":"Có người quay lưng / quay ngang",
    "DARK_IMAGE":"Ảnh tối",
    "UNREADABLE":"Không đọc được",
    "RAW_UNSUPPORTED":"RAW không hỗ trợ",
    "PAIR_CONFLICT":"Trùng tên nguồn · cần xác nhận từng ảnh",
}

_COMPACT_LABEL = {
    "SAME_MOMENT": "Trùng",
    "DUPLICATE": "Trùng",
    "BLUR": "Mờ/rung",
    "BLUR_SUSPECTED_GLOBAL": "Mờ/rung",
    "MOTION_BLUR": "Mờ/rung",
    "EYES_CLOSED": "Nhắm mắt",
    "EYE_UNCERTAIN": "Mắt chưa chắc",
    "HEAD_DOWN_EYE": "Cúi đầu",
    "TILT_WARNING": "Nghiêng",
    "FACE_CHECK_UNAVAILABLE": "Chưa đo mặt/mắt",
    "FACE_NOT_VISIBLE": "Khuất mặt",
    "FACE_REGION_UNCERTAIN": "Mặt bị che",
    "AWAY_FROM_CAMERA": "Hướng nhìn",
    "POSSIBLE_OUTSIDER": "Lọt khung",
    "EDGE_INTRUDER": "Lọt khung",
    "TURNED_AWAY": "Quay lưng",
    "DARK_IMAGE": "Ảnh tối",
    "UNREADABLE": "Lỗi đọc",
    "RAW_UNSUPPORTED": "Lỗi RAW",
    "PAIR_CONFLICT": "Xung đột ghép",
}


@dataclass(frozen=True)
class IssueBadge:
    code: str
    label: str
    color: str
    compact_label: str | None = None


def issue_badges(issues:Iterable[str])->tuple[IssueBadge,...]:
    from .review_filters import LABELS, POSITIVE
    unique=set(issues)
    order={value:index for index,value in enumerate(ISSUE_ORDER)}
    return tuple(IssueBadge(
        code=code,label=LABELS.get(code,code),
        color=_COLOR.get(code,"#82D2AC" if code in POSITIVE else "#8B919B"), compact_label=_COMPACT_LABEL.get(code)
    ) for code in sorted(unique,key=lambda c:(order.get(c,len(order)),c)))


def displayed_outcome(record):
    if record.status == "PENDING":
        return record.decision.override
    return record_outcome(record)


def decision_label(record):
    if needs_review(record):
        return "Cần duyệt"
    return {True: "Giữ lại", False: "Bỏ", None: "Chưa duyệt"}[displayed_outcome(record)]


def dominant_issue(issues:Iterable[str])->str|None:
    badges=issue_badges(issues)
    return badges[0].code if badges else None


def measured_face_rectangles(*,issues:Iterable[str],
                             face_regions:Iterable[tuple[float,float,float,float]],
                             bounds:tuple[float,float,float,float]
                             )->tuple[tuple[float,float,float,float],...]:
    evidence=set(issues)
    if not evidence.intersection({"BLUR","EYES_CLOSED","HEAD_DOWN_EYE","EYE_UNCERTAIN"}):
        return ()
    bx,by,bw,bh=bounds
    if bw<=0 or bh<=0:
        return ()
    result=[]
    for x,y,w,h in face_regions:
        if not all(isfinite(v) for v in (x,y,w,h)):
            continue
        if x<0 or y<0 or w<=0 or h<=0 or x+w>1 or y+h>1:
            continue
        result.append((bx+bw*x,by+bh*y,bw*w,bh*h))
    return tuple(result)

# Definitions describe the measurement independently of the action selected by a profile.
ISSUE_MEANINGS = {
    "SAME_MOMENT": "Các ảnh ghi cùng khoảnh khắc. Có thể tra tệp đại diện ở phần ảnh liên quan.",
    "DUPLICATE": "Một đại diện khác được chọn trong bộ trùng đã xác nhận.",
    "BLUR": "Độ nét tại vùng mặt hoặc chủ thể đo được thấp.",
    "BLUR_SUSPECTED_GLOBAL": "Điểm nét toàn khung thấp. Phông mờ có chủ ý cũng có thể tạo tín hiệu này.",
    "EYES_CLOSED": "Bộ đo mắt ghi nhận tín hiệu nhắm mắt ở chủ thể.",
    "EYE_UNCERTAIN": "Bằng chứng mắt thiếu hoặc các phép đo chưa đồng thuận.",
    "HEAD_DOWN_EYE": "Đầu cúi hoặc mắt nhìn xuống có thể làm khe mắt trông hẹp.",
    "TILT_WARNING": "Độ nghiêng ước lượng của ảnh vượt giới hạn đang dùng.",
    "FACE_CHECK_UNAVAILABLE": "Bộ đo mặt và mắt chưa trả được kết quả.",
    "FACE_NOT_VISIBLE": "Đã thấy thân người nhưng chưa định vị được mặt.",
    "FACE_REGION_UNCERTAIN": "Một phần vùng mặt thiếu chi tiết hoặc có thể bị che.",
    "AWAY_FROM_CAMERA": "Đầu hoặc mắt lệch máy. Xét theo ý đồ chụp.",
    "POSSIBLE_OUTSIDER": "Có người đứng tách khỏi nhóm chính.",
    "DARK_IMAGE": "Phép đo độ sáng ghi nhận ảnh tối theo ngưỡng của phiên.",
    "UNREADABLE": "App chưa giải mã được tệp nguồn này.",
    "RAW_UNSUPPORTED": "Định dạng RAW này chưa có bộ giải mã phù hợp.",
    "PAIR_CONFLICT": "Tên trùng khiến việc ghép JPG, RAW hoặc XMP chưa xác định.",
    "MOTION_BLUR": "Ảnh bị nhòe theo một hướng do máy hoặc người chuyển động.",
    "EDGE_INTRUDER": "Có người hoặc tay không thuộc nhóm chạm mép khung.",
    "TURNED_AWAY": "Trong ảnh nhóm từ 3 người, có chủ thể quay lưng hoặc quay ngang.",
}

RELATION_MEANINGS = {
    "Ảnh dư của cùng khoảnh khắc": "Tấm thay thế được bằng ảnh đại diện đã chọn. Tên đại diện xuất hiện cùng quyết định.",
    "Tạm gom": "Nhóm sơ bộ trong lúc phân tích. Thành viên và quan hệ có thể đổi.",
    "Cùng cảnh": "Các tấm thuộc cùng loạt chụp.",
    "Cùng cảnh · cần so": "Chưa đủ bằng chứng để thay tấm này bằng một tấm khác.",
    "Biến thể riêng": "Đã đo được khác biệt về tay, dáng, nét mặt hoặc bố cục ở cặp đối chiếu.",
    "Giữ · Có N ảnh trùng": "Đây là tấm đại diện cho N tấm khác trong bộ.",
    "Bỏ · Trùng với …": "Tên đi kèm chỉ tấm đại diện được chọn.",
    "Bạn đã giữ": "Lựa chọn thủ công của bạn có ưu tiên khi lọc lại.",
    "Bạn đã bỏ": "Bạn đã bỏ tấm này khỏi danh sách giao ảnh.",
    "Bạn đã giữ · Nhiều đại diện": "Người dùng đã chọn giữ nhiều tấm trong bộ trùng.",
    "Bỏ cả bộ theo lựa chọn tay": "Tất cả tấm trong bộ đã được người dùng chọn bỏ.",
    "Nguồn ghép · được bảo vệ": "Ảnh nền hoặc ảnh cho mặt được giữ làm nguồn hậu kỳ.",
    "Ảnh đối chiếu": "Tấm liên quan nằm ngoài bộ lọc hiện tại và không được tính vào số của tab.",
}

def policy_explanation(record):
    result = record.quality_evidence.get("policy_result")
    if not result:
        return []
    from ..core import policy_disposition
    from ..otis_profiles import ACTIONS, MODE_LABELS, RULES
    profile = result.get("profile") or {}
    final, reason = policy_disposition(record.status, record.decision, record.quality_evidence)
    actions = {**ACTIONS, "keep":"Giữ theo cài đặt", "source":"Vấn đề nguồn"}
    if reason == "MANUAL":
        action = "Giữ tay" if final == "keep" else "Bỏ tay"
    elif reason == "MERGE_PROTECTED":
        action = "Giữ nguồn ghép"
    else:
        action = actions.get(final, final)
    names = {**RULES, **_LABEL, "NO_ISSUE":"Không có dấu hiệu",
             "MERGE_PROTECTED":"Nguồn ghép", "MANUAL":"Lựa chọn của người dùng",
             "SAME_MOMENT":"Ảnh dư của cùng khoảnh khắc", "REPRESENTATIVE_MOMENT":"Đại diện khoảnh khắc",
             "CONFIRMED_DUPLICATE":"Bộ trùng xác nhận", "STALE_SOURCE":"Nguồn đã thay đổi",
             "COORDINATED_POSE":"Động tác chung của cả nhóm", "NO_CONFIRMED_DEFECT":"Chưa thấy lỗi rõ trên chủ thể",
             "STALE_MEASUREMENTS":"Phép đo cần cập nhật", "PENDING":"Chờ phân tích"}
    lines = [action + " · " + names.get(reason, reason)]
    profile_info = [profile.get("name"), MODE_LABELS.get(profile.get("mode"))]
    if profile.get("version") is not None:
        profile_info.append(f"v{profile['version']}")
    if parts := list(filter(None, profile_info)):
        lines.append("Hồ sơ · " + " · ".join(parts))
    for row in result.get("rules", ()):
        code = row["code"]
        text = names.get(code, code) + " · " + ACTIONS.get(row["action"], row["action"])
        if not row.get("enabled", True):
            text += " · đã tắt"
        elif code != reason:
            text += " · quy tắc khác được ưu tiên"
        if not row.get("sufficient", True):
            text += " · thiếu bằng chứng"
        lines.append(text)
    return lines


def record_explanation(record, lookup=None):
    from ..culling.scenes import relation_label
    rel = record.quality_evidence.get("burst_v3") or {}
    lines = policy_explanation(record)
    if label := relation_label(record):
        lines.append(label)
    if rel.get("set_id"):
        lines.append("Mã nhóm trùng · " + rel["set_id"])
    if reason := rel.get("reason"):
        lines.append(reason)
    peer = lookup(rel["peer_id"]) if lookup and rel.get("peer_id") else None
    peer_name = (peer.quality_evidence.get("burst_v3", {}).get("display_name")
                 or peer.asset.path.name) if peer else rel.get("peer_name")
    if peer_name:
        lines.append("So với " + peer_name)
    from .review_filters import tags, MEANINGS
    for badge in issue_badges(tags(record)):
        lines.append(badge.label + (" · " + MEANINGS[badge.code] if badge.code in MEANINGS else ""))
    if record.decision.issues.intersection({"EYE_UNCERTAIN", "EYES_CLOSED", "HEAD_DOWN_EYE"}):
        for i, face in enumerate(record.face_evidence.get("face_observations", ()), 1):
            values = []
            for key, label in (("left_ear", "độ mở trái"), ("right_ear", "độ mở phải"),
                               ("left_blink_score", "BlinkCNN thô trái"), ("right_blink_score", "BlinkCNN thô phải")):
                value = face.get(key)
                if type(value) in (float, int) and isfinite(value):
                    values.append(f"{label} {value:.3f}")
            if values:
                lines.append(f"Người {i} · " + ", ".join(values))
    return "\n".join(lines)


def open_glossary(parent):
    from PySide6.QtWidgets import QDialog, QDialogButtonBox, QTextBrowser, QVBoxLayout
    from html import escape
    dialog = QDialog(parent)
    dialog.setWindowTitle("Ý nghĩa các nhãn")
    layout = QVBoxLayout(dialog)
    browser = QTextBrowser()
    sections = [
        ("Dấu hiệu", {(_LABEL[key] if _COMPACT_LABEL[key] == _LABEL[key] else
                          f"{_LABEL[key]} ({_COMPACT_LABEL[key]})"): value
                       for key, value in ISSUE_MEANINGS.items()}),
        ("Quan hệ", RELATION_MEANINGS),
        ("Người và vùng đo", {
            "Vùng mặt / mắt đã đo": "Vị trí phép đo. Trái và phải thuộc về người trong ảnh.",
            "Mở / Nhắm rõ / Nheo khi cười / Nhìn xuống / Khó xác định": "Tín hiệu mắt của từng người.",
            "Mốc mở mắt từ loạt / Mốc chung": "Tham chiếu của riêng người đó trong loạt hoặc tham chiếu chung.",
            "Đầu hướng máy / quay ngang / cúi": "Hướng đầu được đánh giá riêng với hướng nhìn của mắt.",
            "Thuộc nhóm / Ghim chủ thể / Người nền": "Vai trò người dùng chỉ định cho người trong cảnh.",
            "Ảnh nhóm nhìn máy / Tạo dáng / Tự nhiên / Phóng sự": "Ý đồ cảnh chi phối cách xét hướng nhìn.",
            "Tóc / Tay / Bó hoa / Vật tiền cảnh": "Vật được đánh dấu tại vùng mặt. Nhãn Nghi… cần đối chiếu.",
            "Ảnh nền / Mặt cần thay / Ảnh cho mặt": "Nguồn và đích của vùng mặt trong kế hoạch ghép.",
            "JPG / RAW · Ngang / Dọc / Vuông": "Định dạng tệp và chiều khung ảnh.",
        }),
    ]
    browser.setHtml("".join("<h3>" + title + "</h3>" + "".join(
        "<p><b>" + escape(k) + "</b> · " + escape(v) + "</p>" for k, v in entries.items())
        for title, entries in sections))
    layout.addWidget(browser)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)
    dialog.resize(610, 520)
    dialog.exec()
