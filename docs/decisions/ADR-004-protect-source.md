# ADR-004 · Giữ ảnh gốc khi xuất

[Danh mục ADR](README.md) · Ghi nhận 28/12/2026 · Đang áp dụng tại mốc source `55a8469` · Chưa có bản thay thế.

## Bối cảnh

Quyết định Loại hoặc Dự phòng là kết quả duyệt. Người dùng cần kiểm soát việc ghi file.

## Lựa chọn và lý do

Dùng xem trước và xác nhận COPY cho giao dịch mới. Giữ chức năng khôi phục giao dịch cũ.

## Phương án so sánh

MOVE trực tiếp giảm nhu cầu dung lượng nhưng làm thay đổi nguồn.

## Hệ quả và cách kiểm chứng

Cần vùng đích riêng và xử lý xung đột. Kiểm tra cặp JPG/RAW, tệp đi kèm và trường hợp gián đoạn. Đối chiếu [transfer_mode_for_new_job](../../src/otis_culling/desktop/transfer_dialog.py) và [sổ rủi ro](../RISKS.md).
