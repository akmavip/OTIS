# Tra cứu thiết lập

| Thiết lập | Ý nghĩa khi dùng |
|---|---|
| Xác thực ảnh | Mặc định bật. Tắt dùng metadata ở nguồn được hỗ trợ. |
| Boost tốc độ lọc ảnh | Thay đổi chiến lược dùng tài nguyên. Không điều chỉnh Gu. |
| Chế độ nguồn | JPG + RAW, Chỉ RAW, hai gốc riêng ở luồng đơn. |
| Gu | Ít duyệt và Thận trọng có trong danh mục hiện hành. Mã cũ vẫn có thể dùng để mở lịch sử. |
| Lọc lại | Dùng bằng chứng đã lưu nếu tương thích. |
| Phân tích mới | Tạo lượt mới theo đường chạy riêng. Không suy ra mọi lớp cache đều trống. |

[Xác thực](../../src/otis_culling/sources/verification.py) · [Gu](../../src/otis_culling/otis_profiles.py) · [Thiết lập lưu](../../src/otis_culling/domain/settings.py) · [Model và chính sách](../../SPEC/04_MODELS_VA_THUAT_TOAN.md).

Giá trị mặc định của lớp dữ liệu dùng cho tương thích có thể khác lựa chọn khởi tạo trong cửa sổ mới. Ưu tiên snapshot của lượt khi phân tích hành vi.

Nếu cấu hình cũ không đọc được, ứng dụng có thể hiện mặc định tạm thời. Lưu thư mục xuất hoặc thay đổi thiết lập sẽ bị từ chối khi cấu hình vẫn lỗi. [Cách xử lý](../guides/troubleshooting.md).
