# Kiểm tra G3

Mỗi lệnh tối đa 120 giây, giới hạn thử lại D014. Kiểm tra cú pháp, diff, TOML, quy tắc Ruff trên Python mới, liên kết nội bộ và đủ D001–032. Chạy riêng tests/architecture/test_boundaries.py và tests/regression/test_settings_contract.py với dữ liệu giả, không Qt. Kiểm tra công cụ với đầu vào tốt và xấu, quét riêng tư trên nội dung dự kiến. So sánh Git tại 3ae7f49 cho toàn bộ tệp runtime và phần cấu hình cũ, đối chiếu hash candidate, model với report khi có. Không full suite, không benchmark hay thử trên album. Ghi rõ công cụ tùy chọn chưa có.
