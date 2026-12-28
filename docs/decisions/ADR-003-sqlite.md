# ADR-003 · Catalog có phiên bản

[Danh mục ADR](README.md) · Ghi nhận 28/12/2026 · Đang áp dụng tại mốc source `55a8469` · Chưa có bản thay thế.

## Bối cảnh

Người dùng cần mở lại lượt và giữ lựa chọn cũ khi chuyển workflow.

## Lựa chọn và lý do

SQLite lưu catalog. Workflow 3 có catalog riêng, khởi tạo từ nguồn cũ khi phù hợp. Bảo toàn mirror quyết định và giao dịch.

## Phương án so sánh

Nâng trực tiếp trên DB cũ có thể làm bản trước mất khả năng đọc.

## Hệ quả và cách kiểm chứng

Cần kiểm tra khởi tạo lần đầu và mở lại bằng dữ liệu giả. Tránh xóa hoặc nâng cấp DB người dùng để thử. Đối chiếu [catalog_for_workflow](../../src/otis_culling/storage/workflow_catalog.py) và [sổ rủi ro](../RISKS.md).
