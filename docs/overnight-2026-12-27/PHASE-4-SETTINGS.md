# Phase 4 · Lưu và mở lại Gu

[Hợp đồng v1.1](../engineering-contract/00-START-HERE.md) · [Plan v2](PLAN-V2.md) · [Checkpoint](EVIDENCE-LOG.md)

PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · GUI_PENDING_OWNER. Đọc AGENTS, hợp đồng 00–04, 06–07, brief, phạm vi QC và checkpoint. G0 tại 2f6fd7b, overnight/2026-12-27-quality-perf sạch, trùng upstream. Dùng một checkout và Python .venv-build. Chỉ SQLite giả, AppData và TEMP riêng dưới build/overnight-20261227. Không Qt, không phiên thật hoặc ảnh. Không đổi thuật toán, Gu mặc định, trần, schema DB, cache, model dùng chung, lịch sử hay EXE. Không có blocker ở G0.

## Q9 · Chế độ trên bản lưu

G1 EDIT otis_profiles.saved_profile_title, desktop/profile_editor.py ProfileController.show_history và show_snapshot, tests/unit/test_gu_copy.py. READ_ONLY ProfileStore.save/set_default/snapshot, mode_key, template của describe_diff và đường ghi phiên. Giữ nguyên tên, version và chế độ máy lưu. Chỉ nhãn người dùng phải khớp mode_key như thanh trạng thái. Rủi ro hiển thị sai phiên cũ hoặc đổi nhầm cơ sở so sánh thông số. Không di trú dữ liệu.

- Trước sửa, probe.py trong q9-history-before lưu bản sao Thận trọng selector 4 vào SQLite giả, đặt mặc định rồi đóng và mở kết nối mới. default trả cautious, snapshot có mode less_review và cautious_review_version=1. Đánh giá riêng hai biểu thức tiêu đề từ AST trên chính snapshot cho “Ảnh thử · Bản lưu 1 · Ít duyệt” cả hai chỗ. Assertion yêu cầu Thận trọng thất bại, exit 1, không nạp Qt. Lỗi ở phần hiển thị, chưa thấy mất chế độ đã lưu.
- G3 chạy python -B -m pytest -q -p no:cacheprovider, timeout 90 giây, test_saved_profile_title_after_reopen và test_legacy_profile_titles trong test_gu_copy.py. AST hai chỗ dùng chung hàm, git diff --check. G4/G6 bỏ qua. G5 chủ đối chiếu nhãn khi rê chuột trên Chi tiết và tiêu đề khi mở ở hai chế độ.

- Sau sửa, hai chỗ gọi saved_profile_title(saved) dùng mode_key. AST kiểm đúng cả hai caller, ba tệp Python LF, git diff --check sạch. q9-history-after/receipt.json exit 0, 3 qua trong 0,61 giây. So lại tên, version, default và nội dung snapshot thật của DB giả sau mở lại. Chưa kiểm hiển thị GUI.
