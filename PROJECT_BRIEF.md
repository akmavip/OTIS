# OTIS CULLING · Mục tiêu và phạm vi

[Trạng thái đã kiểm chứng](CURRENT_STATE.md) · [Đặc tả và lịch sử](docs/README.md) · [Quy tắc agent](AGENTS.md)

## Bài toán

Sau một buổi chụp, studio cần tìm ảnh dùng được, chọn đại diện giữa nhiều khoảnh khắc gần giống và duyệt các trường hợp còn nghi ngờ. OTIS hỗ trợ công việc đó trên Windows bằng phân tích cục bộ. Người dùng quyết định cuối cùng và chủ động sao chép ảnh sang thư mục giao.

## Một bộ ảnh đi qua hệ thống như thế nào?

| Bước | Kết quả người dùng cần | Điều phải bảo toàn |
|---|---|---|
| Nhập nguồn | Một danh sách ảnh logic từ JPG, RAW hoặc cặp đi kèm | Phân biệt ảnh và tệp vật lý. Không ghép tùy tiện chỉ vì trùng tên. |
| Chuẩn bị lượt | Gu, chế độ, xác thực và cấu hình cho chính lượt đó | Thay đổi tùy chọn sau khi xếp hàng không được sửa công việc đã chốt. |
| Phân tích | Đánh giá chất lượng, chủ thể, cảnh, chuỗi và đại diện | Dữ liệu thiếu hoặc lỗi cần được xử lý theo chính sách. Không mặc định ảnh đẹp chỉ vì phép đo thất bại. |
| Duyệt và lọc lại | Quyết định cuối, lý do và khả năng mở lại đúng lượt | Giữ quyết định tay, bảo vệ nguồn, kiểm tra tương thích khi tái sử dụng dữ liệu. |
| Giao ảnh | Xem trước và xác nhận COPY | Giữ nguồn, tệp đi kèm, cảnh báo xung đột và nhật ký giao dịch. |

## Phạm vi hiện có

- Luồng đơn phục vụ phân tích, duyệt và lịch sử. Hàng đợi workflow 3 xử lý tuần tự từng thư mục độc lập. Mỗi mục hoàn thành có kết quả riêng. Không tự sao chép cả lô sau khi lọc.
- Gu lưu lựa chọn và phiên bản chính sách. Kết quả phụ thuộc nguồn, bằng chứng khả dụng và thiết lập. Không cam kết tỷ lệ Đạt hay chất lượng thẩm mỹ từ số đếm.
- Xác thực mặc định bật. Khi tắt, chỉ dùng nguồn được giữ nguyên và hiểu giới hạn đối chiếu metadata. Xem [điều kiện nguồn](SPEC/01_SAN_PHAM_VA_CHUC_NANG.md).
- Hiệu năng phụ thuộc máy, loại ảnh, cache và cách chạy. Chỉ báo con số của lượt đã xác minh. Chủ dự án nghiệm thu GUI, chất lượng và hiệu năng thực tế.

## Ranh giới phát triển

Đọc thiết kế [giao diện](SPEC/02_GIAO_DIEN_VA_TUONG_TAC.md), [dữ liệu](SPEC/03_KIEN_TRUC_SOURCE_VA_DU_LIEU.md), [thuật toán](SPEC/04_MODELS_VA_THUAT_TOAN.md) và [đóng gói](SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md) theo phần bị tác động. Thay đổi ngưỡng, model, hành vi cũ, xóa dữ liệu hoặc phát hành cần phạm vi được duyệt riêng. Dùng fixture tổng hợp khi cần minh họa. Không ghi ảnh khách hàng hay thông tin truy ngược album vào tài liệu.

## Tiêu chí đánh giá

Một lượt đạt yêu cầu khi người dùng hiểu kết quả, kiểm soát được quyết định cuối, mở lại đúng lượt và xác nhận được thành viên trước khi COPY. Đánh giá hiệu năng cần cùng điều kiện nguồn, Gu, máy và cache. [Kiến trúc](docs/architecture/README.md) liên kết các mục tiêu với tình huống kiểm chứng. Xem [sổ rủi ro](docs/RISKS.md) trước khi chọn việc tiếp theo.
