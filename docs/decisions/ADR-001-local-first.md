# ADR-001 · Xử lý ảnh cục bộ

[Danh mục ADR](README.md) · Ghi nhận 28/12/2026 · Đang áp dụng tại mốc source `55a8469` · Chưa có bản thay thế.

## Bối cảnh

Bộ ảnh khách hàng có thông tin riêng tư. Phân tích cần hoạt động với dữ liệu trên máy.

## Lựa chọn và lý do

Dùng nguồn, model và catalog cục bộ. Giữ bằng chứng thật ngoài Git theo D006 và D017.

## Phương án so sánh

Đưa album lên dịch vụ bên ngoài sẽ thay đổi quyền truy cập và yêu cầu kết nối.

## Hệ quả và cách kiểm chứng

Chi phí tính toán và bảo vệ dữ liệu thuộc máy sử dụng. Rà các đường đọc, xuất và log khi thêm tính năng. Đối chiếu [default_data_dir](../../src/otis_culling/app.py) và [sổ rủi ro](../RISKS.md).
