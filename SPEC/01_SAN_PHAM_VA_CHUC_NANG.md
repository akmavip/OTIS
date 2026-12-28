# 01 · Sản phẩm và chức năng

[Brief](../PROJECT_BRIEF.md) · [Trạng thái](../CURRENT_STATE.md) · [Mục lục](../docs/README.md) · [Bản lịch sử](history/01_SAN_PHAM_VA_CHUC_NANG.md)

OTIS giúp người duyệt giảm ảnh lỗi và ảnh lặp, rồi chọn bộ ảnh giao. Mỗi kết quả gắn với một nguồn, một cấu hình và một lượt phân tích. Cùng thư mục có thể có nhiều lượt. Chọn đúng lượt khi mở lại.

## Chọn nguồn

| Mục đích | Luồng đơn | Hàng đợi workflow 3 |
|---|---|---|
| Chọn JPG và giữ RAW đi kèm nếu ghép hợp lệ | JPG + RAW | JPG + RAW đi kèm |
| Phân tích RAW độc lập | Chỉ RAW | RAW độc lập |
| Nguồn JPG và RAW ở hai gốc riêng | JPG + RAW · Hai thư mục | Không có trong hộp thêm thư mục |

Một ảnh logic có thể đại diện nhiều tệp. Ghép theo phạm vi nguồn, đường dẫn tương đối và quy tắc thành viên. Khi có nghi vấn ghép cặp, xem chẩn đoán trước khi COPY. Không lấy tổng tệp vật lý làm mẫu số cho số ảnh Đạt. Xem [quy tắc ghép](../src/otis_culling/sources/pairing.py).

## Phân tích và duyệt

- **Phân tích** lấy thiết lập cho lượt sắp chạy. Trong hàng đợi, từng mục chốt cấu hình khi thêm. Hai thư mục cùng lô có thể có cấu hình khác nhau. Kết quả từng mục được lưu độc lập.
- **Phân tích mới** dùng đường chạy mới, không tiếp tục quyết định cũ như lượt thông thường. Cần kiểm tra từng lớp cache trước khi gọi đó là một lần chạy hoàn toàn lạnh.
- **Lọc lại** đánh giá lại bằng chứng có sẵn theo thay đổi Gu được hỗ trợ. Khi nguồn thay đổi, thiếu bằng chứng hoặc không tương thích, có thể cần phân tích mới. Không tự biến việc mở lịch sử thành quét lại.
- **Đạt, Loại, Xem lại** biểu thị kết quả duyệt. Xem thêm lý do, cảnh, ảnh tương tự, ảnh dự phòng hoặc lỗi kỹ thuật khi phù hợp. Quyết định tay cần được duy trì trong đúng phạm vi lượt và nguồn. Chọn Loại không xóa tệp.

**Lịch sử workflow 3 được giữ theo thời điểm tạo lượt.** Sau hơn 30 ngày, OTIS có thể tự xóa lượt khi đóng ứng dụng bình thường. Mở lại hay chỉnh quyết định không gia hạn. Hãy hoàn tất duyệt và COPY trước hạn. Ảnh gốc không bị xóa. Xem [dữ liệu còn lại](03_KIEN_TRUC_SOURCE_VA_DU_LIEU.md#thời-hạn-lịch-sử).

## Xác thực ảnh

| Tùy chọn | Cách đối chiếu | Giới hạn |
|---|---|---|
| Bật, mặc định | SHA-256 nội dung và thông tin nguồn | Đọc thêm dữ liệu. Lượt cũ chỉ có metadata cần được phân tích với xác thực bật trước COPY có SHA-256. |
| Tắt | Khóa metadata có phiên bản, gồm gốc, đường dẫn, định danh tệp và ổ, kích thước, thời gian sửa | Chỉ dùng khi gốc bất biến. Có thể bỏ sót thay đổi giữ nguyên metadata và bản sao lỗi cùng kích thước. Windows yêu cầu ổ cố định NTFS hoặc ReFS cho đường nhanh. |

Nếu không lấy được định danh tin cậy, bật Xác thực ảnh và phân tích lại. Đổi chế độ không bổ sung SHA cho lượt đã lưu. Đừng ép nối lượt khác chế độ. [Mã kiểm tra](../src/otis_culling/sources/verification.py) phân biệt khóa băm metadata với băm nội dung.

## Xuất và khôi phục

Chuyển ảnh Đạt mở kế hoạch COPY. Kiểm tra phạm vi ảnh Đạt sau loại trừ, đích, cặp tệp và xung đột. Xác nhận mới bắt đầu sao chép. Khi danh sách thay đổi, lập lại kế hoạch. Với hai gốc, kiểm tra các nhánh JPG và RAW đích. Nếu gián đoạn, đối chiếu nhật ký giao dịch trước khi thử lại. Luồng mới chỉ cho COPY. Chức năng phục hồi MOVE cũ phục vụ giao dịch đã tồn tại.

Nếu quyết định theo phiên bản cũ và kết quả chính sách trên cùng ảnh không khớp, OTIS chặn lập hoặc xác nhận kế hoạch COPY. Giữ lịch sử, kiểm tra lượt và phân tích mới nếu cần.

Xem [giao diện](02_GIAO_DIEN_VA_TUONG_TAC.md) và [giao dịch](../src/otis_culling/desktop/transfer_dialog.py).
