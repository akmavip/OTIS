# QA giới hạn

D014, mỗi lệnh tối đa 60 giây. Không Qt, album, benchmark hay full suite. G0 đối chiếu metadata hạn mức phiên hiện tại. G3 kiểm git diff --check, UTF-8, liên kết và tools/check_quality.py. Kiểm AST và Ruff cho phần Python thay đổi. Ghi selector trước khi chạy.

- R12 dùng SQLite bộ nhớ cho cấu hình hợp lệ, chưa có, trường lạ, sai schema, sai giá trị, giữ nguyên payload lỗi sau thao tác lưu đích.
- R13 đối chiếu điều kiện đóng app, thời điểm tạo, mốc 30 ngày và dữ liệu còn lại. Không chạy dọn.
- R15 đối chiếu writer, khôi phục, gallery và tập chọn COPY cho version 2, 3 và thiếu phiên bản. Không ghi ảnh.
- R01 dùng lô cũ kết thúc, lô mới đang chạy, nhiều lô cùng hoạt động, hủy, rút, phục hồi. Giữ tổng kết theo lô. GUI chờ chủ dự án.

Dùng Python môi trường build, PYTHONPATH=src, -B -m pytest -q --disable-plugin-autoload -p no:cacheprovider với từng tệp tests/regression/test_p1_settings.py, test_p1_export.py, test_p1_queue.py. Chỉ fixture tạm, kiểm tra hỏng trước và đối chứng sau. Dùng python -B tools/check_quality.py cho phiên bản, D-ID, liên kết và Python mới. So lint phần cũ với HEAD. G5 chủ dự án thử lưu đích, mở lại, chọn COPY, thêm lô sau lỗi và xem phục hồi. Chỉ xem log đúng lượt khi được cung cấp.

R15 bổ sung tests/unit/test_v9_ui_export_hotfix.py::test_tag_exclusion_export_exact_ids_and_revalidation (cùng lệnh non-Qt, 60 giây). Lý do là select_export_records dùng chung đường loại trừ theo tag, cần giữ ID và kiểm lại phạm vi.
