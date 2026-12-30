# Bước 10 · Đối chiếu hồi quy Studio

PLAN_CONTRACT_ACK=v1.2 · D001–D018 · ST01–08 · NO_BUILD. So origin/v9/update a8e29a3 với Studio d8e1b51 theo [ma trận](03-BEHAVIOR.md). Chủ dự án đồng ý chuyển bước sau smoke. CSV vẫn có 36 cặp NOT_TESTED, chưa có PNG hoặc log ở thư mục bước 9 khi kiểm tra. Không dùng đánh giá tổng thể làm kết quả từng ca.

## Kết quả theo phạm vi

Python 3.12.10, chặn import PySide6 và tắt plugin tự nạp. PASS 11 kiểm thử đích danh trên Studio. Ba ca test_folder_queue kiểm định danh model đóng gói, FIFO và quyền chạy foreground. Ba ca test_folder_queue_catalog kiểm kết quả nguyên tử, khởi động lại và lịch sử thông báo. Hai ca test_undo_redo_persistence kiểm khôi phục và rollback. Hai ca test_merge_pair_review kiểm cặp ghép và bảo vệ ảnh lân cận. Một ca test_review_history_sqlite kiểm nhiều quyết định và xóa nhánh Redo. Test fast_refilter cần otis_actions có Qt, dừng khi thu thập và tách khỏi lượt chạy, NOT_TESTED.

Mô phỏng dùng thân hàm trích bằng AST, thay đối tượng Qt bằng đối tượng giả. PASS chỉ áp dụng tới nhánh được kích thích. Kiểm tĩnh không xác nhận GUI. Toàn bộ cột cuối còn NOT_TESTED theo từng ca.

|ID|Kết quả đối chiếu|Còn kiểm trực tiếp|
|---|---|---|
|B01|Esc vẫn xóa chọn, Studio xóa thêm thao tác nút đang chờ.|Click và Esc thật|
|B02|Có chuyển tiếp mouseMoveEvent cho lớp cha. Hình học hàng đã thay đổi.|Kéo hai chiều, đối chiếu ID|
|B03|Giữ ngoại lệ Q đã duyệt, hủy nút khi vượt ngưỡng kéo của Qt.|Kéo quay lại nút|
|B04|Mock phải trong tập giữ chọn và NoUpdate.|Menu cụm trên B|
|B05|Mock phải ngoài tập xóa chọn ẩn rồi chọn C.|Đích lệnh thật|
|B06|Tách trạng thái hover và chọn, giữ SVG mới.|Hover A, focus B, viền và tích|
|B07|DetailOverlay giống AST v9. 6 mock gồm nhả, double click, di chuyển, timeout, khác thiết bị, ngoài cửa sổ.|Enter, Esc, focus, cuộn và click xuyên thật|
|B08|Giữ keyPressEvent và navigate của Xem lớn.|Đầu cuối và nơi trở về|
|B09|So AST keyPressEvent của grid, khác ở Esc. Giữ guard Space/Delete.|Auto-repeat và ô nhập|
|B10|PASS Undo/Redo, restart, xung đột giao dịch và nhánh Redo.|Ctrl+Y trên đúng ảnh|
|B11|review_filters chỉ thêm ALL vào BATCH_ACTIONS. Giữ _prepare_transfer_dialog và confirm_copy.|Bỏ tích, hai ảnh trùng stem và danh sách COPY|
|B12|5 mock mỗi bản gồm giữ ẩn, phải trong/ngoài tập, Esc, loại ID khỏi nguồn. Cùng tập ID khi hiện lại.|Menu mở giữa lúc đổi bộ lọc, Undo và COPY|
|B13|GroupReviewDialog thay khởi tạo và hiển thị lại. Không đổi mã xếp hạng.|So sánh, đổi đại diện rồi hủy|
|B14|PASS cặp ghép và bảo vệ ảnh lân cận. Không thay thuật toán.|Hủy, xác nhận và hoàn tác trên dữ liệu giả|
|B15|HistoryDialog chỉ đổi khởi tạo. PASS lịch sử SQLite.|Mở lại đúng phiên, Gu và quyết định|
|B16|PASS FIFO và kết quả nguyên tử. Nút compact thay mũi tên, thu/mở không gọi hủy.|Lỗi việc đầu, việc sau tiếp tục, vị trí ảnh|
|B17|Controller giống AST. Mock chạy, rút trước cấp quyền, lỗi trước start, lỗi start và teardown lỗi. PASS restart trên catalog thử.|QThread thật, hủy có xác nhận và phục hồi DEV|
|B18|Giữ nhánh Menu và Shift+F10, khác style menu.|Tooltip, focus ô nhập|
|B19|Nút nhật ký và bộ nhớ dùng command nối slot. Không mất hai lệnh. Lọc lại nhanh chưa chạy.|Gu, thử/hủy, lỗi và toast|
|B20|Chỉ chọn tab ban đầu sau lưu kết quả mới. Không ép ALL khi cập nhật đếm.|Lịch sử và chọn Tất cả thủ công|
|B21|ALL có Giữ và Bỏ. Giữ các category khác.|So menu phải với thanh chọn|
|B22|Giữ cỡ GRID, thêm tùy chọn sidebar theo Q25–26. Xem F06.|Khởi động lại, đổi số cột|
|B23|Giữ khoảng trống thanh thao tác theo Q32.|Tọa độ, cuộn và focus ở ba DPI|
|B24|PASS 160 tổ hợp của nhánh chọn tab, 16 tập kết quả × 5 tab × 2 workflow. Chỉ Dự phòng hoặc rỗng giữ tab.|Tab sau lượt phân tích thực|

Không phát hiện hồi quy trong phạm vi đã chạy. Chưa xác nhận độ mượt, thao tác Qt hoặc hiệu quả trên album. Nếu queue khóa ở source, giữ khóa và ghi ngoại lệ chờ DEV. Chưa build.
