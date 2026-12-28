# ADR-006 · Xếp hàng tuần tự

[Danh mục ADR](README.md) · Ghi nhận 28/12/2026 · Đang áp dụng tại mốc source `55a8469` · Chưa có bản thay thế.

## Bối cảnh

Nhiều thư mục cần giữ kết quả riêng và chia sẻ tài nguyên với thao tác chính.

## Lựa chọn và lý do

Chốt đầu vào, giới hạn một công việc RUNNING trong hàng đợi, lưu trạng thái và sự kiện để có thể phục hồi.

## Phương án so sánh

Phân tích đồng thời nhiều thư mục làm phức tạp việc giới hạn tài nguyên và quyền ghi.

## Hệ quả và cách kiểm chứng

Một thư mục nặng có thể làm lô chờ lâu. Kiểm tra nhường tài nguyên, hủy, mở lại và phạm vi lô theo R01. Đối chiếu [FolderQueue](../../src/otis_culling/storage/folder_queue.py) và [sổ rủi ro](../RISKS.md).
