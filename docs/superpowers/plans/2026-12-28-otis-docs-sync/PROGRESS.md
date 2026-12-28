# Checkpoint đồng bộ tài liệu · 28/12/2026

G0–G1 theo PLAN_CONTRACT_ACK=v1.1 · D001–D016. Đã đọc và áp dụng bản mới cho khâu chốt thay đổi, PLAN_CONTRACT_ACK=v1.2 · D001–D018. NO_BUILD. Xem phạm vi và điều kiện dừng tại [kế hoạch](00-README.md).

- G2 hoàn tất. Đã tách SPEC lịch sử, cập nhật tài liệu hiện hành, phân loại hồ sơ cũ và thêm bước rà index. Chỉ dẫn v1.1 trước đây thuộc phạm vi lịch sử.
- G3 kiểm tra 33 tài liệu, 708 đích liên kết nội bộ theo đường dẫn tệp/thư mục, 6 bản SPEC lưu lại (điều chỉnh liên kết tương đối, tiêu đề và khoảng trắng cuối dòng), D001–D018 và các SHA trong CURRENT_STATE. Liên kết cũ trong thân hồ sơ nhiều thư mục và overnight không thuộc bằng chứng cho phiên bản mới. Kiểm tra không xác nhận độ chính xác của các số dòng lịch sử.
- AST và 19 tình huống tổng hợp đạt. Đã sửa cảnh báo nhầm khi chuỗi biến môi trường trông giống thư mục cá nhân. Kiểm tra index 35 tệp, không phát hiện mẫu cần chặn. Git diff --cached --check đạt. Không đổi src, tests, model, công cụ build, hoặc EXE so với 55a8469.
- G4–G5 không yêu cầu. GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED.
- G6 chỉ áp dụng cho lần đồng bộ được duyệt này. Biên nhận đồng bộ là SHA commit chứa checkpoint trên ba nhánh đích, xác minh bằng git ls-remote sau khi push. Không suy ra quyền push mới từ ghi chép này. Không có việc chạy lại tự động.
