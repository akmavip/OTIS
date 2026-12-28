# 02 · Giao diện và tương tác

[Brief](../PROJECT_BRIEF.md) · [Trạng thái](../CURRENT_STATE.md) · [Mục lục](../docs/README.md) · [Bản lịch sử](history/02_GIAO_DIEN_VA_TUONG_TAC.md)

## Cửa sổ chính

[Shell](../src/otis_culling/desktop/otis_shell.py) bố trí thanh nguồn, chế độ, hành động, vùng kết quả và thanh trạng thái. [Menu](../src/otis_culling/desktop/otis_actions.py) nối các lệnh với workflow đang mở. Không suy hành vi workflow 3 từ cửa sổ cũ.

1. Chọn nguồn, chế độ và Gu. Với hai gốc, chọn đủ thư mục JPG và RAW trước khi bắt đầu.
2. Trong cài đặt chung, **Xác thực ảnh** nằm dưới **Boost tốc độ lọc ảnh**. Boost ảnh hưởng cách dùng tài nguyên. Xác thực ảnh thay đổi cách kiểm tra tệp. Người dùng cần lưu lựa chọn trước khi tạo công việc mới.
3. Sau phân tích, dùng bộ lọc để xem các nhóm, mở ảnh để xem chi tiết hoặc đối chiếu, rồi chỉnh quyết định. Danh sách hiển thị và phạm vi xuất có thể khác nhau. Đọc bản xem trước COPY.
4. Mở lịch sử để xem đúng lượt. Nếu ảnh nguồn không còn khớp, xử lý cảnh báo trước khi dùng lại kết quả. Báo cáo nhật ký có thể chứa tên ảnh, chỉ giữ cục bộ.

## Lọc nhiều thư mục

Lệnh **Lọc nhiều thư mục…** trên menu thiết lập khởi đầu ở trạng thái khóa. [Kiểm tra bản chạy](../src/otis_culling/workflows/queue_receipt.py) và khả năng kiểm tra tiến trình quyết định khi nào mở được lệnh. Trước khi thêm hoặc nối việc, OTIS còn kiểm tra runtime và model. Khi lệnh bị khóa, kiểm tra bản cài hoặc DEV theo [SPEC 05](05_BUILD_KIEM_THU_VA_TAI_TAO.md).

1. Trong hộp chọn, chọn một hoặc nhiều hàng thư mục bằng Ctrl hoặc Shift. Chọn loại ảnh cho nhóm đang thêm rồi bấm **Thêm thư mục đã chọn**.
2. Xem thứ tự, loại và Gu đã chốt. Đọc phần báo bỏ qua khi thư mục trùng, lồng nhau, chứa dữ liệu ứng dụng hoặc không xác minh được. **Bỏ khỏi danh sách** chỉ sửa danh sách trước khi gửi.
3. Bấm **Lọc**. Một thư mục chạy tại một thời điểm. Tác vụ chính có thể làm hàng đợi tạm nhường tài nguyên.
4. Bảng nổi căn phải gần đáy, ưu tiên nằm trên thanh trạng thái. Thanh gọn và bảng mở rộng tính số mục kết thúc trên tổng số mục còn hiển thị của các lô còn việc chưa kết thúc. Lô vừa xong rời cả tử và mẫu số. Không tính mục đã rút hoặc ẩn. Lỗi của lô cũ không thay lời nhắc phục hồi. Mở bảng để xem tiến trình từng thư mục. Nút thu nhỏ chỉ gấp bảng. Số mục kết thúc có thể bao gồm lỗi hoặc hủy.

| Trạng thái thẻ | Hành động |
|---|---|
| Đang chờ | Rút khỏi hàng đợi |
| Đang lọc, nhường thao tác chính, đã gián đoạn | Hủy lọc theo xác nhận |
| Đang hủy | Chờ kết thúc, tránh gửi yêu cầu lặp |
| Hoàn tất | Thẻ tự ẩn. Mở đúng lượt qua thông báo hoặc lịch sử |
| Lỗi, đã hủy | Thẻ tự ẩn. Xem thông báo hoặc lịch sử để kiểm tra trạng thái |

Khi cửa sổ bận, nút **Mở khi rảnh** nằm ngoài vùng thu gọn và vẫn dùng được khi lô kết thúc. Bấm lại khi rảnh để mở đúng lượt. Lời nhắc mới nhất thay yêu cầu trước. Ẩn thẻ không xóa lịch sử. Khi mở lại ứng dụng, hộp phục hồi có thể cho **Tiếp tục**, **Để sau** hoặc **Hủy**. Nếu thiếu mốc đối chiếu hoặc runtime thay đổi, không ép tiếp tục. Hủy trong hộp này có thể bỏ toàn bộ phần chưa xong.

## Nguồn đối chiếu

[FolderPicker, QueuePanel và QueueSession](../src/otis_culling/desktop/folder_queue_panel.py) · [Phục hồi và điều phối](../src/otis_culling/desktop/folder_queue_controller.py) · [Cài đặt chung](../src/otis_culling/desktop/general_settings.py) · [Bộ lọc](../src/otis_culling/desktop/review_filters.py).

Các ảnh minh họa trong bản lịch sử dùng dữ liệu tổng hợp của giao diện cũ. Chủ dự án xác nhận bố cục, DPI, khả năng đọc và cảm giác thao tác trên EXE hiện hành.

Khi duyệt thủ công, nếu ghi lịch sử thành công nhưng ghi bản sao JSON thất bại, thanh trạng thái báo riêng lỗi bản sao. Không lặp lại quyết định vừa lưu.
