# Đổi tốc độ lấy mức xác minh nào?

Khi bật Xác thực ảnh, OTIS có thể đối chiếu nội dung bằng SHA-256. Khi tắt, đường nhanh nhận diện theo thông tin gốc, tệp và ổ đĩa. Khóa cache của đường nhanh cũng có thể là chuỗi băm nhưng đầu vào chỉ là metadata. Nó không cho biết hai tệp có cùng nội dung hay không.

Điều này phù hợp với quy trình giữ nguyên thư mục gốc. Nếu nội dung thay đổi nhưng định danh, kích thước và thời gian sửa được giữ nguyên, đường nhanh có thể bỏ sót. Bản sao lỗi cùng kích thước cũng có thể không bị phát hiện. Bật lại tùy chọn không thể bổ sung bằng chứng nội dung cho một lượt đã kết thúc.

Xem [điều kiện áp dụng](../../SPEC/01_SAN_PHAM_VA_CHUC_NANG.md) và [cách COPY](../guides/export-photos.md).
