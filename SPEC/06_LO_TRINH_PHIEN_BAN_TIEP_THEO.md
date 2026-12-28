# 06 · Nghiệm thu và thay đổi tiếp theo

[Brief](../PROJECT_BRIEF.md) · [Trạng thái](../CURRENT_STATE.md) · [Mục lục](../docs/README.md) · [Bản lịch sử](history/06_LO_TRINH_PHIEN_BAN_TIEP_THEO.md)

Trang này ghi các điểm cần xác nhận, không tự cấp quyền triển khai tính năng hay chạy lại một chiến dịch QA. [Trạng thái](../CURRENT_STATE.md) ghi mốc đã tích hợp và phạm vi còn mở.

## Nghiệm thu thủ công của chủ dự án

Chỉ thực hiện khi có bản cài hoặc DEV phù hợp và bộ ảnh được phép dùng. Dùng đích COPY riêng. Không thử xóa hoặc sửa ảnh gốc để tạo lỗi.

| Tình huống | Quan sát mong đợi | Trạng thái của lần chuẩn hóa |
|---|---|---|
| Luồng đơn | Chọn nguồn, chế độ, phân tích và mở lịch sử không bị bảng hàng đợi che thao tác | Chờ chủ dự án |
| Hộp nhiều thư mục | Chọn nhiều hàng, loại riêng theo nhóm, bỏ mục, báo trùng và giữ đúng thứ tự | Chờ chủ dự án |
| Bảng tiến trình | Gọn ở góc dưới bên phải, mở/thu được, không che nội dung cần bấm khi đổi kích thước hoặc DPI | Chờ chủ dự án |
| Từng công việc | Phân biệt rút, hủy, đóng thẻ và mở đúng kết quả. Thông báo khớp trạng thái từng mục | Chờ chủ dự án |
| Cài đặt | Xác thực ảnh dưới Boost. Lượt đã chốt không bị thay đổi theo lựa chọn mới | Chờ chủ dự án |
| Gu, lịch sử, COPY | Giữ lựa chọn tay, hiển thị đúng cảnh báo nguồn và xác nhận đúng đích trước khi ghi | Chờ chủ dự án |

## Khi có báo lỗi

Ghi riêng tình huống, mong đợi, quan sát và mốc ứng dụng. Nếu cần định danh lượt hoặc ảnh để điều tra, giữ chúng trong phiếu riêng ngoài Git. Chỉ đưa kết luận đã ẩn danh và mức độ xác minh vào checkpoint. Không tái tạo log cũ hoặc kết luận hiệu năng từ giao diện.

## Khi mở kế hoạch mới

Bắt đầu từ [AGENTS](../AGENTS.md), [mẫu kế hoạch](../docs/engineering-contract/04-PLAN-TEMPLATE.md) và phạm vi được chủ dự án duyệt. Nêu rõ mục tiêu, ảnh hưởng đến dữ liệu cũ, tình huống không được làm hỏng, cách quay lui, phần cần người dùng xác nhận và điều kiện dừng. Cập nhật brief khi mục tiêu thay đổi, SPEC khi giao diện hoặc hành vi thay đổi, và trạng thái khi tích hợp. Không tái sử dụng quyền từ brief overnight.

## Kiểm tra P1 trên bản có thay đổi v2.1

- Lưu đích hợp lệ, mở lại và kiểm tra các thiết lập khác. Chỉ dùng dữ liệu thử riêng cho trường hợp không tương thích.
- Kiểm tra cảnh báo lịch sử 30 ngày, đối chiếu danh sách Đạt và xem trước COPY. Với lượt thử mâu thuẫn, xác nhận ứng dụng chặn kế hoạch.
- Sau một lô có lỗi, thêm lô mới và so hai bộ đếm. Thêm tiếp khi đang bận, rút mục, kiểm tra lời nhắc phục hồi. Tổng kết và lịch sử từng lô vẫn độc lập.

## Quy chuẩn từ v2.1

Dùng [điều kiện hoàn thành](../docs/engineering-contract/10-DELIVERY.md) và [hướng dẫn đóng góp](../CONTRIBUTING.md). Đối chiếu R01 và R02 trong [sổ vấn đề](../docs/RISKS.md) khi kiểm tra bảng tiến trình. Các mong đợi về thẻ chưa phải xác nhận GUI. Không tự sửa theo danh sách này.

Trên máy thử sạch, cài từ Setup, mở khi không có source, kiểm tra mặc định, menu hàng đợi, mở qua thông báo lúc bận và sau khi hết hàng. Thử một lượt đơn, hai lô, phục hồi, sửa tay, undo/redo và COPY đến đích riêng. Đối chiếu nhật ký theo lượt và ghi riêng chất lượng, hiệu năng.
