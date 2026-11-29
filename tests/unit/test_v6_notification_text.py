from otis_culling.desktop.background_tasks import notification_text


def test_notification_text_is_readable_for_popup_toast_and_failed_action(tmp_path):
    destination = tmp_path / "Ảnh đã lọc"
    messages = [
        (dict(kind="copy", status="COMMITTED", dest=str(destination), copied=12),
         "Đã sao chép 12 tệp vào Ảnh đã lọc."),
        (dict(kind="copy", status="COMMITTED", copied=1), "Đã sao chép 1 tệp."),
        (dict(kind="copy", status="PARTIAL"), "Sao chép chưa hoàn tất. Mở Khôi phục để kiểm tra."),
        (dict(kind="copy", status="ABORTED"), "Không thể hoàn tất sao chép. Mở Khôi phục để kiểm tra."),
        (dict(kind="analysis", status="COMMITTED"), "Đã phân tích và lưu kết quả."),
        (dict(kind="analysis", status="FAILED"), "Phân tích chưa hoàn tất."),
        (dict(kind="refilter", status="COMMITTED"), "Đã lọc lại từ dữ liệu đã lưu."),
        (dict(kind="refilter", status="FAILED"), "Lọc lại chưa hoàn tất."),
    ]
    for event, expected in messages:
        assert notification_text(event) == expected
