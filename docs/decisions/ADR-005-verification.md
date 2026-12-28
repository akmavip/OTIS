# ADR-005 · Hai mức xác thực

[Danh mục ADR](README.md) · Ghi nhận 28/12/2026 · Đang áp dụng tại mốc source `55a8469` · Chưa có bản thay thế.

## Bối cảnh

Đọc toàn tệp để xác minh nội dung tạo thêm I/O trên album lớn.

## Lựa chọn và lý do

Bật xác thực theo mặc định. Đường nhanh dùng bằng chứng metadata riêng khi gốc bất biến và được hỗ trợ.

## Phương án so sánh

Luôn băm nội dung bỏ lựa chọn tiết kiệm đọc đĩa. Trộn khóa hai chế độ làm mất ý nghĩa bằng chứng.

## Hệ quả và cách kiểm chứng

Giữ giới hạn R06. Thử thay đổi chế độ và trường hợp không đủ định danh bằng fixture. Đối chiếu [require_same_mode](../../src/otis_culling/sources/verification.py) và [sổ rủi ro](../RISKS.md).
