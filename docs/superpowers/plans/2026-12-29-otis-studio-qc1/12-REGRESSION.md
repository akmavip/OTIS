# QC1 · Bước 12 · Rà hồi quy

29/12/2026 · PLAN_CONTRACT_ACK=v1.2 · D001–D018 · NO_BUILD · G3 REVIEWED WITH FINDINGS

Đối chiếu [B01–B24](../2026-12-29-studio-v9-review/03-BEHAVIOR.md) theo [quyết định QC1](02-OWNER.md) và [QA](QA-MANIFEST.md). Mốc V là origin/v9/update a8e29a3. Mốc S là Studio c2b524f cùng upstream. Bản rà gồm S và các thay đổi chưa commit đến bước 11 trên feature/2026-12-29-ui-studio. Chủ dự án đã duyệt code bước 11. Bước 12 chỉ đọc source, test và bản sao bằng chứng.

## Cập nhật sau rà soát · 29/12/2026

Chủ dự án duyệt sửa R1 và R2. R1 đã bỏ vùng phụ, giữ vùng Giữ/Bỏ theo nút vẽ. R2 đã tách nhãn khỏi hai nút, giữ ảnh theo ID và ẩn nhãn khi đổi ảnh hoặc nhóm. Kiểm tĩnh đạt, GUI_PENDING_OWNER. R3 giữ nguyên chờ kiểm chứng. Xem [checkpoint](PROGRESS.md) và [ca nghiệm thu](QA-MANIFEST.md).

## Phát hiện tại thời điểm rà trước sửa

1. **R1 · Ưu tiên cao · B01–03, B10. Có vùng bấm Giữ/Bỏ không vẽ nút.** V đặt nút tại (5, 35) tính từ góc ảnh, rộng 67, cao 27. S đã dời nút và giữ vùng cũ. Trong GRID, `photo_grid.py` dòng 449 và 1428, `card_action_rects` vẽ phía trên bên phải với thẻ rộng từ 136px. Sau khi loại trừ tag, `_hit_card_action` vẫn trả về keep tại vùng trái cũ. Nhấn và thả cùng điểm như (20, 45) ở vùng trống có thể phát `keepRequested` đến `toggle_keep` và đổi quyết định tay. Bắt đầu kéo từ đây cũng có thể mất thao tác chọn. Đã xác định đường gọi trong mã. Chưa có bằng chứng người dùng đã đổi nhầm ảnh. Đề xuất bỏ duy nhất vùng phụ sau khi được duyệt. Thử điểm cũ, nút thật, ảnh dọc hẹp, kéo đi rồi trở lại và kiểm ID, Undo, tập COPY trên dữ liệu thử.
2. **R2 · B08 · Hướng báo ảnh mới có thể sai.** `app.py` dòng 1802, `_append_live_scene` luôn gắn số ảnh cùng cảnh mới vào “Ảnh sau”. `PhotoDetailDialog._order_navigation` sắp lại theo tên và giữ ID hiện tại. Nếu đang ở ảnh 10 cuối danh sách và nhận thêm ảnh 2, nút “Ảnh trước” khả dụng trong khi “Ảnh sau” có thể bị khóa mà vẫn báo +1. Chưa tái hiện qua Qt. Đề xuất đặt số ảnh mới ở nhãn chung và giữ nguyên hai nút điều hướng, thử cả khi ảnh đến trước, sau và hai phía.
3. **R3 · B17 · Giới hạn đã ghi ở bước 7.** `has_checkpoint` dò tối đa ba bản ghi cùng khóa. Khi DB bận hoặc cả ba hỏng, Tiếp tục có thể ẩn dù bản ghi sau hợp lệ. Giữ kiểm tra nguồn khi phục hồi, không xóa checkpoint. Thử thêm khóa DB tạm thời và bản ghi thứ tư hợp lệ trước khi quyết định có cần đổi cách dò.

Không tự sửa R1–R3. Ưu tiên chốt R1 trước khi dùng bản thử để duyệt ảnh. QC02 giữ nguyên. Chưa có lệnh commit, push hay G4.

## Phạm vi đã kiểm

- **CODE** Đã rà diff S tới bản làm việc và tệp mới. AST đọc được 23/23 tệp Python, gồm 18 source và 5 test. SHA256 từng tệp khớp biên nhận gần nhất trong bảy nhóm. So các lời gọi `.connect` tường minh trên 12 tệp source đã theo dõi, có ba kết nối cũ bị bỏ. Một kết nối chuyển từ queue sang PendingAlbum, hai kết nối thuộc Xem ảnh ví dụ đã bỏ theo QC05. Kiểm này không chứng minh sự kiện Qt thực tế.
- **TARGETED_CHECKS** Bảy biên nhận bước 5–11 ghi 13/13 ca phi Qt đạt tại từng bước. Không chạy lại pytest ở bước 12. Hàm dùng chung có thể đã được chỉnh ở bước sau. Kiểm mới gồm AST, đối chiếu handler, mã băm, phép chiếu ID, sắp tên và kiểm tài liệu. Bảo toàn CRLF gốc của accessibility.py khi kiểm diff toàn nhánh bằng core.whitespace=cr-at-eol.
- **Bản sao 576** Đã đọc snapshot lưu trữ ở chế độ chỉ đọc và danh sách ID của 100%, 125%, 150%. Dùng `filename_key` và `gallery_rows` hiện tại với thành viên có sẵn, không bật ngữ cảnh hay loại trừ. Cả ba cho cùng thứ tự ID trên từng tab, không mất hoặc lặp ảnh. Tất cả 576, Đạt 172, Cần duyệt 68, Bỏ 96, Dự phòng 240. Không tính lại phân nhóm. 15 ảnh chụp và 99/99 kiểm tra đã lưu thuộc S trước QC1. Thiếu bộ ảnh sau sửa cùng trạng thái.
- **PERFORMANCE_EVIDENCE · Q66** Python 3.12.10, 3.000 tên giả DSC0.ARW đến frame2999.ARW, trộn với seed 66. Đo `sorted(rows, key=filename_key)` bằng perf_counter_ns, gồm tạo khóa và sắp xếp trong bộ nhớ. Một lượt làm nóng, mười lượt đo, kiểm thứ tự đủ 3.000 ID sau từng lượt ngoài thời gian đo. Trung vị **16,57 ms**, khoảng 15,46–20,20 ms. Thời gian mở album, tải thumbnail, cập nhật Qt và hiệu năng lọc thật NOT_TESTED.
- **BUILD** NOT_REQUESTED. **GUI_OWNER** từng ca sau QC1 và **REAL_RUN_EFFECTIVENESS** NOT_TESTED. Không chạy Qt, COPY, worker hay lọc lại 576 ảnh. Không suy ra hết nhấp nháy, không xuyên click hoặc phục hồi thành công từ kiểm tra tĩnh.

## Đối chiếu theo hành vi

Mỗi dòng là kết quả đọc mã và điều cần kiểm khi chạy ứng dụng. A, B, C là ID giả. Những hàm ghi “như V” được đối chiếu trong mã nguồn. Không gắn PASS cho thao tác GUI.

|ID|Kết quả rà|Ca nghiệm thu còn thiếu|
|---|---|---|
|B01|Thân ảnh dùng chọn mở rộng. Esc và clearSelection còn đường xử lý. R1 chặn một phần thân ảnh.|Bấm A, Esc, thử riêng điểm cũ và nút thật.|
|B02|Kéo từ vùng thường chuyển cho Qt. Điểm bắt đầu trùng action được xử lý riêng.|Kéo hai chiều qua A, B, kiểm không phát quyết định.|
|B03|Giữ guard Studio theo ngưỡng kéo, đối chiếu ID và action lúc thả. Nút chọn đảo ngay lúc nhấn.|Kéo khỏi Giữ, +N, quay lại và thả. Thử riêng nút chọn.|
|B04|_context_target như V, phải B đang chọn giữ A, B. Menu nhận tập ID nhìn thấy.|Kiểm current B và đúng hai ID khi gọi lệnh.|
|B05|Phải C ngoài tập gọi clearSelection rồi ClearAndSelect C như V.|Kiểm không áp lệnh cho A, B.|
|B06|QC04/09–11 tách icon 20px, tag bo góc và nút chọn khi hover khỏi viền, tên, focus.|Rê A, focus B, cuộn khi chuột đứng yên, tắt kết quả và thử tương phản cao.|
|B07|Enter đi qua openRequested. +N dùng detailsRequested theo ID. Chặn nhấp đúp trên bộ đếm và nút chọn.|Mở, đóng overlay, xem focus, cuộn, chọn nhiều và xuyên click.|
|B08|Xem lớn đi theo hàng hiển thị, quay vòng như V. Chi tiết sắp tên, giữ neo theo ID. next_unresolved_id như V.|Kiểm đầu cuối, rời tab, Esc và ảnh cùng cảnh đến muộn theo R2.|
|B09|keyPressEvent của grid giữ nhánh Studio, kiểm chế độ và tự lặp cho Space, Delete.|Giữ phím, chuyển focus sang ô nhập, kiểm ID.|
|B10|toggle_keep, _record_review, _commit_review, undo_review, redo_review và _step_mask như V.|Giữ A, Bỏ B, xen thay đổi loại trừ, Undo, Redo và so ID COPY.|
|B11|Xem tách khỏi loại trừ. _prepare_scope như V, khoảng đầu–cuối dùng thứ tự tên mới và có thể gồm ảnh Đạt ẩn.|So phạm vi chọn với khoảng và toàn bộ, thêm C trùng stem.|
|B12|_restore_selection như V, giữ ID ẩn còn trong model. Menu và bulk_set_selected lấy selectedIndexes đang thấy.|Ẩn B, thao tác A, hiện B, so lựa chọn, quyết định, Undo và COPY riêng.|
|B13|QC1 không sửa nhóm và so sánh. review_order và choose_representative như V. Lưới có thể tách nhóm theo tên.|Đổi đại diện rồi hủy, đối chiếu thành viên và ảnh đã lưu.|
|B14|QC1 không sửa ghép hoặc lịch sử ghép. Chỉ đổi thứ tự ở lớp hiển thị.|Hủy, xác nhận trên dữ liệu thử, kiểm khóa tay và hoàn tác.|
|B15|Mở lịch sử và thông báo đi qua reopen_history_entry. Phiên thành công dọn tiến trình. Chờ mở tách khỏi queue.|Thử phiên cũ, thiếu nguồn, lỗi catalog, đổi yêu cầu và hủy chờ.|
|B16|Bộ chọn cần ít nhất hai thư mục. active_cards lấy lô còn việc, giữ kết quả cùng lô. Popup thu riêng, chuông giữ thông báo.|Lỗi việc đầu và cuối, kiểm toast, việc kế, ẩn khi xong, Esc và click ngoài cả hai nút chuột.|
|B17|_active_workers, pause_analysis, closeEvent và _complete_shutdown_if_idle như V. Phục hồi sau dừng xét nguồn và checkpoint. Giữ xác nhận hủy queue.|Dừng đơn, tạm dừng thật, hủy queue, khởi động lại, kiểm R3 và không mang Tiếp tục sang phiên mới.|
|B18|Tooltip và hit-test tag dùng chung hình học. Menu bàn phím giữ đường gọi, đóng menu biến thể khi model reset.|Menu, Shift+F10, tooltip chữ cắt và lệnh khóa, focus ô nhập.|
|B19|write_profile lưu và đặt mặc định cùng giao dịch. Thử và Áp dụng tách riêng. Thành công đóng và báo toast.|Nháp sạch, bẩn, ×, Esc, hủy tên, lỗi ghi và mở lại mặc định.|
|B20|Studio cho chọn Tất cả. Chỉ sau khi lưu phân tích mới thành công mới ưu tiên nhóm đầu có ảnh.|Chủ động về Tất cả rồi lọc lại, mở lịch sử, Undo.|
|B21|Giữ menu ALL của Studio. QC08 thêm biến thể cho ALL, kiểm lại tab, ID, trạng thái và chỉ loại biến thể Đạt. Popup chỉnh lọc vẫn giới hạn ở Đạt.|Chọn hỗn hợp, đổi tab khi mở menu, kiểm một lần hoàn tác và tập COPY.|
|B22|QC01 lưu chiều rộng riêng, kẹp tạm theo cửa sổ, nhấp đúp về tự động. Độc lập với cỡ ảnh.|Cây sâu, tooltip, cuộn ngang, thu mở, đổi số cột và khởi động lại.|
|B23|ShellState.selection giữ chỗ thanh thao tác khi đang duyệt. Popup queue nổi trên lưới.|Chọn 0, 1, nhiều rồi bỏ chọn, so vị trí card đầu, focus và cuộn.|
|B24|Sau lưu phiên mới, xét Đạt → Cần duyệt → Bỏ. Không thêm nhánh mặc định khi rỗng hoặc chỉ Dự phòng.|Thử đủ nhóm, thiếu Đạt, chỉ Bỏ, chỉ Dự phòng và rỗng.|

## Kiểm chéo các nút và worker

- QC06–07 dùng _result_idle cho hai nút. Chỉ bỏ qua đúng worker thumbnail lịch sử và preview trực tiếp. _active_workers vẫn quản lý vòng đời. Lọc lại yêu cầu nhường tài nguyên, chờ callback kết thúc, kiểm lại phiên và nguồn sau khi chờ hoặc xác nhận. Cần thử cuộn nhanh, bấm lặp, hủy chờ, mất neo, thiếu số đo và khóa thật.
- QC07 kiểm ID Đạt giữa catalog và gallery cùng trạng thái loại trừ trước và sau xác nhận. Phải thử thay một ID nhưng giữ nguyên số lượng trước khi COPY trên dữ liệu thử.
- QC03/13 tách yêu cầu chờ, queue và tiến trình đơn. Khi rảnh vẫn cần bấm Mở. Sau hoàn tất phải kiểm thanh biến mất ở từng đường lọc mới, lọc lại, lịch sử, chuông và queue. Kiểm mốc thời gian và log đúng lượt khi có bản DEV.
- Khi được phép sang G4, cần chốt phát hiện, kiểm nguồn sạch và quyền commit riêng theo [master](00-README.md). Khi nghiệm thu, đối chiếu cùng phiên, tab, cỡ lưới, ID, cuộn và trạng thái hiển thị tại 100%, 125%, 150%. Lưu chứng cứ ngoài Git.
