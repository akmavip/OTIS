# Kiểm tra giới hạn

D014, từng lệnh tối đa 60 giây. Xem AST Python 3.12 và import tĩnh của src/otis_culling, tra đường gọi và đối chứng với SPEC, test sẵn có. Khi cần phân biệt giả thuyết, dùng phép chiếu dữ liệu giả trong bộ nhớ, SQLite giả hoặc hàm thuần non-Qt. Không dùng dữ liệu người dùng, không chạy bộ test, benchmark hoặc build. Kiểm tra UTF-8, liên kết, mã rủi ro, ký hiệu, nội dung riêng tư, git diff --check, tools/check_quality.py và trạng thái Git. Không đo chất lượng ảnh, hiệu năng hoặc tuyên bố GUI đạt. Ghi kết quả tại PROGRESS.
