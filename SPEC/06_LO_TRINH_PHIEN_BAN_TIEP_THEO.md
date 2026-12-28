# 06 · Nghiệm thu và thay đổi tiếp theo

[Brief](../PROJECT_BRIEF.md) · [Trạng thái](../CURRENT_STATE.md) · [Mục lục](../docs/README.md) · [Bản lịch sử](history/06_LO_TRINH_PHIEN_BAN_TIEP_THEO.md)

Trang này ghi các điểm cần xác nhận, không tự cấp quyền triển khai tính năng hay chạy lại một chiến dịch QA. [Trạng thái](../CURRENT_STATE.md) ghi mốc đã tích hợp và phạm vi còn mở.

## Nghiệm thu thủ công của chủ dự án

Chỉ thực hiện khi có bản DEV phù hợp và bộ ảnh được phép dùng. Dùng đích COPY riêng. Không thử xóa hoặc sửa ảnh gốc để tạo lỗi.

| Tình huống | Quan sát mong đợi | Trạng thái của lần chuẩn hóa |
|---|---|---|
| Duyệt ảnh | Kiểm tra độ mượt khi rê chuột, cuộn, kéo chọn, phím trong ô nhập và khi xem ảnh ở ba mức hiển thị. So danh sách ảnh theo từng ID sau Giữ, Bỏ, hoàn tác và làm lại. | Chờ chủ dự án |
| Bộ lọc Đạt | Thử Xem, bỏ tích trên ảnh chọn, cả khoảng và toàn bộ. Đối chiếu ảnh còn lại với danh sách COPY, cả khi hai ảnh trùng tên. | Chờ chủ dự án |
| Luồng đơn | Chọn nguồn, chế độ, phân tích và mở lịch sử không bị bảng hàng đợi che thao tác | Chờ chủ dự án |
| Hộp nhiều thư mục | Chọn nhiều hàng, loại riêng theo nhóm, bỏ mục, báo trùng và giữ đúng thứ tự | Chờ chủ dự án |
| Bảng tiến trình | Mặc định chỉ thanh không viền trong thanh dưới. Bấm để mở/thu, không che lưới hoặc làm giật khi cập nhật ở 100%, 125%, 150% | Chờ chủ dự án |
| Từng công việc | Phân biệt rút, hủy, đóng thẻ và mở đúng kết quả. Thông báo khớp trạng thái từng mục | Chờ chủ dự án |
| Cài đặt | Xác thực ảnh dưới Boost. Lượt đã chốt không bị thay đổi theo lựa chọn mới | Chờ chủ dự án |
| Cài đặt lọc và Gu | Ở 100%, 125%, 150%, thử tên dài, cuộn hai tab, kiểm khóa và sáu nút. Xem ví dụ và Thử rồi Hủy phải giữ nguyên phiên. So sánh hai cách lưu với Áp dụng. Kiểm tra Hủy khi đang xác minh. | Chờ chủ dự án |
| Gu, lịch sử, COPY | Giữ lựa chọn tay, hiển thị đúng cảnh báo nguồn và xác nhận đúng đích trước khi ghi | Chờ chủ dự án |

## Khi có báo lỗi

Ghi riêng tình huống, mong đợi, quan sát và mốc ứng dụng. Nếu cần định danh lượt hoặc ảnh để điều tra, giữ chúng trong phiếu riêng ngoài Git. Chỉ đưa kết luận đã ẩn danh và mức độ xác minh vào checkpoint. Không tái tạo log cũ hoặc kết luận hiệu năng từ giao diện.

## Khi mở kế hoạch mới

Bắt đầu từ [AGENTS](../AGENTS.md), [mẫu kế hoạch](../docs/engineering-contract/04-PLAN-TEMPLATE.md) và phạm vi được chủ dự án duyệt. Nêu rõ mục tiêu, ảnh hưởng đến dữ liệu cũ, tình huống không được làm hỏng, cách quay lui, phần cần người dùng xác nhận và điều kiện dừng. Cập nhật brief khi mục tiêu thay đổi, SPEC khi giao diện hoặc hành vi thay đổi, và trạng thái khi tích hợp. Không tái sử dụng quyền từ brief overnight.
