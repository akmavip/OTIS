# Bước 3 · Ma trận hành vi

V = a8e29a3, S = 2f74449. A,B,C là ID giả, A và C trùng stem khác nguồn. [C01–C14](02-COMPONENTS.md) chỉ nơi tra. Mọi hàng GUI NOT_TESTED. “Mục tiêu” là điều phải kiểm, không phải kết quả. UNKNOWN chờ rà sâu bước 5 hoặc chủ dự án chạy. Không tự sửa bất tiện v9.

|ID và nơi tra|Điều kiện và thao tác|V hoặc mục tiêu đối chiếu|S và bằng chứng cần thu|
|---|---|---|---|
|B01 C05|Click thân A, rồi Esc|ExtendedSelection, Esc clearSelection|Cùng nhánh keyPressEvent, xác minh chọn A rồi rỗng|
|B02 C05|Kéo nền qua A,B|Mục tiêu chọn A,B không quyết định|UNKNOWN, ghi ID sau thả ở cả hai chiều|
|B03 C05|Nhấn nút A, kéo quá ngưỡng, trở lại nút rồi thả|mouseReleaseEvent kiểm cùng ID và action, có thể kích hoạt|S thêm _cancel_dragged_action theo startDragDistance. So số lần phát lệnh và ID|
|B04 C05|Chọn A,B rồi chuột phải B|_context_target giữ tập, chuyển current sang B|Cùng quy tắc, _batch_menu cần category hỗ trợ và ít nhất 2 ID|
|B05 C05|Đang chọn A,B, phải C|ClearAndSelect C|Cùng nhánh. Xác minh menu chỉ tác động C|
|B06 C05 C08|Rê A, focus B đã chọn và cần duyệt|Mục tiêu tách ID hover, focus, kết quả|S đổi viền và SVG, kiểm đồng thời ba dấu và kích thước|
|B07 C05 C11|Enter trên A, mở chi tiết, đóng overlay|openRequested A, không lặp phím|S cùng tín hiệu. UNKNOWN trả focus, cuộn và click xuyên|
|B08 C11|Xem lớn, trái/phải, Esc|large_review có phím điều hướng và Esc|UNKNOWN so thứ tự ID, đầu cuối và nơi trở về|
|B09 C05|Space và Delete trên B, thử giữ phím và ô nhập|Space theo keep_only_keyboard, Delete chỉ rejectOnly khi chế độ cho phép. Guard và chống lặp|S có cùng guard. Kiểm từng ID và không tác động ô nhập|
|B10 C03|Giữ A, Bỏ B, Undo, Redo|Mục tiêu đảo đúng thứ tự và tập COPY|UNKNOWN so từng ID, Ctrl+Y và phím chuẩn|
|B11 C04|Xem bộ lọc rồi bỏ tích trong phạm vi A,B|Xem chỉ đổi hiển thị, bỏ tích ảnh hưởng COPY|S đổi lời nhắc. Kiểm C trùng stem và ID ngoài phạm vi|
|B12 C04 C05|Chọn A,B, ẩn B rồi hiện lại|UNKNOWN giữ nguyên hành vi V kể cả bất tiện|Ghi riêng ID thấy, chọn, quyết định và COPY trước/sau|
|B13 C12|Mở nhóm A,B, so sánh, đổi đại diện rồi hủy|UNKNOWN đối chiếu đại diện và thứ tự|So ID nhóm, đích và thay đổi đã lưu|
|B14 C12|Mở ghép hai nhóm, hủy hoặc xác nhận trên fixture|UNKNOWN ghi trạng thái và bảo vệ lựa chọn tay|Chỉ chủ dự án thử dữ liệu giả. So từng nhóm và quyền hoàn tác|
|B15 C13|Mở lịch sử, quay lại phiên|UNKNOWN so phiên, Gu và quyết định A,B|Kiểm lỗi catalog, không ghi đè phiên khi lỗi|
|B16 C06 C07|Hai thư mục, thu/mở, lỗi việc 1|V panel riêng, mục tiêu việc 2 tiếp tục|S footer. So tiến độ, đích thông báo, lịch sử, không hủy khi thu|
|B17 C07|Dừng đơn, hủy job chạy, khôi phục|Dừng đơn trực tiếp, job chạy có xác nhận theo ST02|UNKNOWN so worker từ tạo đến kết thúc, hủy và phục hồi|
|B18 C03 C05|Hover nút, Menu hoặc Shift+F10|Tooltip và _show_card_keyboard_menu|Kiểm bàn phím trên A,B và khi focus thuộc ô nhập|
|B19 C09 C10 C14|Sửa Gu, thử, hủy, đóng toast hoặc lỗi|Mục tiêu không đổi phiên, không mất dữ liệu|UNKNOWN so bản nháp, focus, kết quả và trạng thái worker|

## Bổ sung bước 4 · đối chiếu workflow 3

|ID|V a8e29a3|S 2f74449|Nơi kiểm tra|
|---|---|---|---|
|B20|Ẩn Tất cả. Khi phân tích xong, nếu đang ALL và có kết quả, ưu tiên KEEP rồi REVIEW rồi REJECT. Dự phòng hiện nếu có hoặc đang chọn.|Có Tất cả. Bỏ nhánh ép từ ALL về nhóm đầu tiên.|otis_shell.make_toolbar và app.py gần reserve_btn.setVisible|
|B21|Menu nhiều ảnh trong Đạt có Bỏ ảnh và Tắt biến thể khác nếu có chỉ mục. Cần duyệt có Giữ ảnh/Bỏ ảnh. Bỏ hoặc Dự phòng có Giữ ảnh.|Thêm Giữ ảnh và Bỏ ảnh cho ALL.|review_filters.BATCH_ACTIONS, PhotoGrid._batch_menu. Phân biệt menu phải và thanh chọn.|
|B22|Dùng v9 làm đối chứng mở phiên và điều chỉnh kích thước.|Đích Q25–26, mở lần đầu rồi ghi nhớ sidebar và cỡ ảnh qua khởi động lại độc lập catalog. Chưa triển khai Qt.|So trước/sau khởi động, đổi phiên và cấu hình thiếu. Kiểm theo ID khi thay đổi số cột.|

### Vòng 6 · kỳ vọng đã duyệt, GUI chưa kiểm

B03 giữ guard Studio. B20 áp Q30B sau lọc nhưng vẫn cho chọn Tất cả chủ động. B21 bảo toàn menu ALL. B12 chờ bước 5, kiểm tập ID trước/sau khi chuyển tab và bỏ tích, đối chiếu riêng menu phải, thanh hàng loạt, Undo và COPY.

|ID|Thao tác|Đích|Kiểm|
|---|---|---|---|
|B23|Chọn từ 0 sang 1, nhiều, rồi bỏ chọn ở cùng vị trí cuộn|Thanh thao tác ẩn/hiện, hàng giữ chỗ|So tọa độ card đầu, vị trí cuộn và focus ở ba DPI|
|B24|Kết thúc lọc với lần lượt đủ ba nhóm, thiếu Đạt, chỉ Bỏ|Đạt, Cần duyệt, Bỏ|Kiểm tab và ID. Thử thêm chỉ Dự phòng và rỗng theo v9, chưa đặt mặc định mới|
B12 bước 5 · [F02](FINDINGS.md) xác định cơ chế chọn ẩn bằng mã ở cả hai SHA. Giữ v9, chờ GUI chủ dự án. B22 dùng cỡ lưới đã lưu của v9 theo F06.
