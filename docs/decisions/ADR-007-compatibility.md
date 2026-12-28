# ADR-007 · Giữ hợp đồng phiên và worker

[Danh mục ADR](README.md) · Ghi nhận 28/12/2026 · Đang áp dụng tại mốc source `55a8469` · Chưa có bản thay thế.

## Bối cảnh

Thiết lập lưu và cấu hình worker có tập trường khác nhau. Thêm mặc định có thể làm thay đổi khóa cache.

## Lựa chọn và lý do

Giữ phiên bản và phép chiếu trường có chủ đích. Kiểm tra trước khi đọc lại hoặc áp dụng bản nháp.

## Phương án so sánh

Đổi đồng loạt sang một kiểu mới đơn giản hóa mã nhưng cần migration được duyệt.

## Hệ quả và cách kiểm chứng

Kiểm tra cấu hình cũ, chế độ xác thực và hình dạng dữ liệu worker. Xem R03. Đối chiếu [JobInputs.worker_settings](../../src/otis_culling/workflows/folder_queue.py) và [sổ rủi ro](../RISKS.md).
