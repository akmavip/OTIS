# Lọc lần lượt nhiều bộ ảnh

Cần bản cài hoặc DEV workflow 3 đủ điều kiện theo [SPEC 05](../../SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md). Dùng mỗi mục cho một thư mục nguồn độc lập. Muốn liên kết hai gốc JPG và RAW riêng biệt, dùng luồng đơn.

1. Thiết lập Gu, Boost và Xác thực ảnh. Mở menu **Lọc nhiều thư mục…**.
2. Dùng Ctrl hoặc Shift chọn các thư mục cùng loại. Chọn **JPG + RAW đi kèm** hoặc **RAW độc lập** rồi **Thêm thư mục đã chọn**.
3. Kiểm tra danh sách, thứ tự, Gu và cảnh báo trùng hoặc lồng nhau. Loại mục nhập sai rồi thêm lại với cấu hình đúng.
4. Bấm **Lọc**. Dùng mũi tên mở bảng tiến trình ở góc dưới bên phải. Thu bảng không hủy việc. Chỉ một thư mục được phân tích mỗi lần.
5. Đối chiếu thông báo và lịch sử theo từng thư mục trước khi xuất. Bộ đếm chỉ tính các lô còn việc. Ví dụ, khi lô đầu đã xong cả hai mục và lô sau vừa bắt đầu với hai mục, bộ đếm là 0/2. Mục đã rút hoặc ẩn không được tính. Không chạy lại chỉ vì bộ đếm khác dự kiến.

Khi khởi động lại, chỉ chọn Tiếp tục nếu có đủ mốc và phiên bản tương thích. Nếu chưa chắc, chọn Để sau. Hủy trong hộp phục hồi có thể bỏ mọi mục chưa xong.

Thẻ tự ẩn khi kết thúc. Dùng thông báo hoặc lịch sử để mở đúng lượt. Khi cửa sổ bận, bấm **Mở khi rảnh** sau khi thao tác hiện tại kết thúc, kể cả khi không còn hàng.
