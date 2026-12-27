"""Non-Qt checks for Vietnamese labels and the effective gallery disposition."""
import pytest

from otis_culling.core import policy_disposition
from otis_culling.culling.keep_budget import KEY6
from otis_culling.desktop import issue_presentation as ui
from otis_culling.desktop.detail_decision import detail_summary
from otis_culling.desktop.review_filters import indexed_photo
from v3_records import photo


def test_reserve_labels_follow_effective_decision(tmp_path):
    r = photo(tmp_path)
    r.quality_evidence["policy_result"] = dict(profile=dict(delivery_selector_version=4),
                                              action="keep", winning="NO_ISSUE")
    r.quality_evidence[KEY6] = dict(version=9, role="reserve", cause="RANGE", signal="OVER")
    assert indexed_photo(r).category == "RESERVE"
    assert ui.decision_label(r) == "Dự phòng"
    assert ui.comparison_status_text(r).startswith("DỰ PHÒNG")
    assert ui.policy_explanation(r)[0].startswith("Dự phòng")
    assert policy_disposition(r.status, r.decision, r.quality_evidence) == ("reject", "KEEP_BUDGET_RESERVE")
    r.decision.set_manual(False)
    assert ui.decision_label(r) == "Bỏ"
    assert ui.comparison_status_text(r) == "BỎ · Bạn đã bỏ"
    r.decision.set_manual(True)
    assert ui.decision_label(r) == "Giữ lại"
    assert ui.comparison_status_text(r) == "ĐẠT · Bạn đã giữ"


def test_real_rejection_takes_priority_over_leftover_reserve_marker(tmp_path):
    r = photo(tmp_path)
    r.quality_evidence["policy_result"] = dict(profile=dict(delivery_selector_version=4),
                                              action="reject", winning="BLUR")
    r.quality_evidence[KEY6] = dict(version=9, role="reserve", cause="POSE")
    assert ui.decision_label(r) == "Bỏ"
    assert ui.comparison_status_text(r) == "BỎ · Máy loại"


def test_cautious_pose_is_review_even_with_reserve_marker(tmp_path):
    r = photo(tmp_path)
    profile = dict(delivery_selector_version=4, cautious_review_version=1)
    r.quality_evidence["policy_result"] = dict(profile=profile, action="keep", winning="NO_ISSUE")
    r.quality_evidence[KEY6] = dict(version=9, role="reserve", cause="POSE")
    assert indexed_photo(r).category == "REVIEW"
    assert ui.decision_label(r) == "Cần duyệt"
    assert ui.comparison_status_text(r).startswith("DUYỆT")


def test_damaged_raw_is_not_evidence_of_an_unsupported_format(tmp_path):
    r = photo(tmp_path, "Hỏng.ARW")
    r.status = "UNSUPPORTED"
    r.diagnostics.append("RAW_PREVIEW_UNAVAILABLE:LibRawIOError")
    r.quality_evidence["policy_result"] = dict(profile={}, action="technical", winning="UNSUPPORTED")
    assert ui.decision_label(r) == "Chưa đo được"
    assert "Không đọc được" in detail_summary(r, None)
    assert "không hỗ trợ" not in ui.issue_badges({"RAW_UNSUPPORTED"})[0].label
    assert ui.raw_preview_label(r) == "Không đọc được RAW"
    r.diagnostics.clear()
    assert ui.raw_preview_label(r) == "RAW không hỗ trợ"


def test_model_blocker_keeps_technical_payload_out_of_summary():
    from otis_culling.desktop.error_messages import analysis_message

    msg = analysis_message('MODEL_HEALTH_BLOCKED:[{"path":"private","status":"MISSING"}]')
    assert "mô hình" in msg and "private" not in msg
    assert analysis_message("Lỗi khác") == "Lỗi khác"


@pytest.mark.parametrize("code, hint", [
    ("DESTINATION_NOT_WRITABLE", "ghi"),
    ("DESTINATION_EXISTS", "đã có"),
    ("CASEFOLD_DESTINATION_COLLISION", "trùng"),
])
def test_copy_blocker_explains_why_the_plan_stopped(code, hint):
    from otis_culling.desktop.error_messages import transfer_message
    from otis_culling.transfers.preflight import TransferPreflightError

    message = transfer_message(TransferPreflightError(code))
    assert hint in message and code in message
    assert transfer_message(ValueError("Lỗi khác")) == "Lỗi khác"
