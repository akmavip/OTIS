# Findings · V a8e29a3 → S 2f74449

Tất cả là quan sát tĩnh hoặc fixture được ghi rõ. GUI_OWNER, REAL_RUN_EFFECTIVENESS, PERFORMANCE_EVIDENCE đều NOT_TESTED. [Dòng theo mốc](05-IMPACT.md).

## F01 · OWNER_DECISION · Q22, B02, B06, B22

Cả hai dùng GalleryRows._add_row với chiều rộng theo tỷ lệ. PhotoCardDelegate.sizeHint S:560–567 gọi gallery_rows.size. Fixture phi Qt, 9 ảnh giả lặp tỷ lệ 3:2, 2:3, 1:1, viewport 1000, target 180, ràng buộc tối thiểu giả bằng 0. Ba ô đầu V rộng 274/132/188 cao 221, S rộng 278/128/188 cao 208. Không phải số đo màn hình. Demo dùng ô bằng nhau. Q22 có điều kiện bảo toàn v9. Đổi sang ô đều sẽ đổi điểm xuống hàng, vùng kéo và cuộn. Chờ chủ dự án chọn. Không đổi pipeline ảnh.

## F02 · PROTECT · Q33C, B12

PhotoListModel.set_filter → _apply_filter → reset/refilter. PhotoGrid._begin_selection_reset ngăn ghi đè bộ nhớ trong reset. _restore_selection giao ID với model.asset_ids(), chọn lại các ID thuộc model.visible. Tập ID qua lọc tồn tại trong bộ nhớ, không đồng nghĩa tập đang hiển thị. “Hiện” ở đây là qua bộ lọc, gồm cả hàng ngoài viewport. clearSelection xóa cả bộ nhớ. _context_target trên ảnh ngoài tập gọi clearSelection, trong tập chỉ chuyển current. AST hai mốc giống ở _remember_selection, _restore_selection, clearSelection, _context_target.

Menu chụp ID từ selectedIndexes, apply_gallery_batch kiểm lại nhóm, tập ID, trạng thái đóng/tải và số lượng. bulk_set_selected lấy selectedIndexes, từ chối cả vùng khi một record không OK. COPY trong _prepare_transfer_dialog căn cứ kết quả và mask, không lấy tập bôi chọn làm danh sách giao. Giữ nguyên. Chủ dự án kiểm A,B chọn → ẩn B → thao tác A → hiện B → Undo; lặp với Esc, phải C và menu mở trước đổi bộ lọc. So ID, không so tổng. Chặn mô phỏng khi chọn ẩn trong HTML không phải hành vi yêu cầu cho Qt.

## F03 · RESTORE · Q30B, B20–21, B24

V ép ALL → KEEP/REVIEW/REJECT trong _refresh_counters khi compact đã phân tích. S bỏ nhánh này, thêm ALL trong BATCH_ACTIONS và make_toolbar. Hàm đếm S:2177 cũng được gọi sau sửa quyết định (2649), mở lịch sử (3047) và lọc lại từ phép đo (3412). Không chép nguyên nhánh cũ. Chỉ khởi tạo một lần sau kết quả mới ở _analysis_done (completed nối tại app:1659, cập nhật 2036–2043). Giữ Tất cả sau khi người dùng chọn. Kiểm rỗng, chỉ dự phòng, lịch sử và queue riêng. Không tự đổi lựa chọn ở luồng khác.

## F04 · KEEP · Q29, Q31, B03–05, B18

Giữ ALL, kiểm menu theo category và tập ID. Giữ _cancel_dragged_action theo QApplication.startDragDistance, cả khi quay lại nút. Giữ guard undo/redo và Ctrl+Y trong make_heading. Không thay ngưỡng Qt bằng 10px HTML.

## F05 · REDESIGN · Q16–21, Q32

S đặt caption trong ảnh và có đường vàng dưới; otis_gallery_layout.CAPTION_HEIGHT=20, GRID_MARGIN=4. Chuyển sang dải riêng 28, khe 8, viền trong 2, bỏ nét phụ. Không cộng hai lần margin. Đồng bộ đo, vẽ và vùng bấm. ShellState tại otis_shell:1071 và 1115 điều khiển batch_bar bằng visibility; cần giữ chỗ khi chuyển 0↔n trong gallery, không tạo khoảng trống trên trang tiến trình.

## F06 · KEEP / REDESIGN · Q25–26

V đã có lưu gallery/width-GRID. GeneralSettingsDialog dùng general-settings.ini, valueChanged và sliderReleased, QSignalBlocker khi khôi phục. Hai hàm đọc/ghi cùng AST. Không thêm khóa cỡ ảnh. Fixture thumb_steps ở hai mốc: None, 194, 159, 999 → 188, 188, 130, 420. Sidebar thêm khóa riêng mặc định mở, tách lựa chọn người dùng khỏi compact tự động, không truy cập catalog.

## F07 · REDESIGN · Q13, B16–17

QueuePanel.detail là QFrame(window), _place_detail S:381–389 di chuyển lên trên footer rồi raise_. Có nguy cơ che gallery, chưa kết luận xảy ra trên máy thật. Giữ footer cố định, dành vùng chi tiết riêng như demo, bảo toàn anchor cuộn và không đổi thứ tự khi cập nhật. Xác minh mở/thu, DPI và không che vùng thao tác. Nút compact thay đường phát clicked cũ, không tự nối lại arrow gây kích hai lần.

## F08 · PROTECT · B15–19

Không coi thay đổi connect dạng text là mất handler. general_settings:80,118,122 chuyển nhật ký và bộ nhớ sang command nối clicked với slot. Bảo vệ xử lý sqlite3.Error khi refresh Gu và identity model nhúng đã ghim trong Runtime.from_health. Không thay cache, model, worker hoặc giao dịch. Chưa chứng minh đầy đủ các slot động lúc chạy.
29/12 · F01 đã giải quyết bằng Q37A, giữ GalleryRows. F03 và F07 đã chốt đích Q38–39, chờ nhóm toolbar và footer. F09 REDESIGN · paint đang dùng KeepAspectRatioByExpanding, phủ đen ảnh Bỏ và vẽ caption bên trong dù đã trừ CAPTION_HEIGHT. F10 · spec không liệt kê SVG ngoài repo assets/icons, dùng dữ liệu vector trong module Python để tránh đường dẫn ngoài khi đóng gói.
F11 · Nhóm 1, ô hẹp 96px có vùng Giữ/Bỏ chồng chọn ở góc. Đưa nút xuống hàng hai nếu vùng ảnh hẹp hơn 132px, dùng cùng QRect cho vẽ và hit-test. F12 · Dự phòng có thể trả outcome False; ưu tiên category RESERVE sẵn có khi vẽ, không đổi kết quả. F09–12 đã sửa mã, cần kiểm GUI.
F03 và phần Q32 của F05 · Nhóm 2 đặt ưu tiên duy nhất sau model.replace(results) trong _analysis_done sau lưu, giữ nguyên _refresh_counters. Dùng retainSizeWhenHidden trong gallery workflow 3 có dữ liệu. Giữ nút ẩn khỏi focus khi chưa chọn. Kiểm nhánh phi Qt, chưa chứng minh kích thước thật. B12 và COPY không đổi.
F07 · Nhóm 3 thay move/raise_ bằng vùng riêng 152px trên footer cố định, chiều cao không thay theo số hàng. Thu gọn chỉ còn thanh 6px và tooltip. Khôi phục offset trong đơn vị thanh cuộn ngay sau kích hoạt layout. Qt có thể giới hạn offset khi thu ở cuối album. Kiểm owner B16–17 với nhiều hàng, mở/thu từ bàn phím, Esc, click ngoài, xác nhận hủy riêng, cuối album, thông báo và ba DPI. Không thay runtime gate hoặc chu kỳ worker.

### Nhóm 4 · F06, B15, B22

Chỉ thêm kết nối clicked của nút sidebar. Các phương thức mở lại, xóa và xử lý nguồn giữ nguyên. Mô phỏng khóa thiếu, hai boolean, chuỗi true/false và giá trị lỗi. Không ghi khi khởi động, giữ cỡ GRID sau 12 lượt đổi. Chưa kiểm QSettings trên đĩa, co giãn cửa sổ, focus, click xuyên overlay hay DPI thật.

## F09 · KEEP / REDESIGN · Nhóm 5, B07–08, B19, COPY

Chi tiết ảnh dùng bo 14 px và lề không đều, COPY có bảng màu riêng. Đổi về 12/20 px, tái sử dụng review_style cho COPY và đồng bộ Xem lớn. Giữ dialog_layout, các trường và cách đóng. So a8e29a3, detail_overlay giống nguyên văn sau chuẩn hóa xuống dòng. Chi tiết, Xem lớn, overlay và giao file giữ connect/emit và các handler keyPressEvent, eventFilter, reject, accept, closeEvent, _restore_origin có ở v9. Các phương thức lớp giao file ngoài khởi tạo giữ nguyên AST.

Kiểm phi Qt 4 kiểu QSS × 2 palette ở mức chuỗi, 6 ca trả focus/cuộn (ảnh còn thấy, ngoài vùng, mất index, widget ẩn, cửa sổ đóng, widget tái sử dụng), 4 ca phím trái/phải và 6 ca chặn COPY (thiếu plan, sai mode, bận, quyết định cũ, từ chối, quyết định đổi khi xác nhận). Chưa chạy Qt hoặc sao chép thật. Chủ dự án kiểm thêm click xuyên, focus, độ vừa chữ, phím và bản nháp ở 100/125/150%.

## F10 · KEEP / REDESIGN · Nhóm 6, C01/C08/C10, B18–19

Tại fba4a2f mở chuông, đối chiếu QSS với Q3/Q11. Nền xanh xám cũ và viền focus vàng khó phân biệt với chọn. Đồng bộ header, chuông, bảng thông báo và nút Cài đặt chung. Phân biệt chưa đọc bằng vạch trái. Giữ logo, wordmark, lệnh, chiều rộng tối đa 350 và giới hạn danh sách 420.

Compile bốn module, so AST signal với fba4a2f. NotificationBell ngoài khởi tạo và kết nối activated giữ nguyên so a8e29a3. So logo và thứ tự widget với fba4a2f. Mock hai palette, đếm 0/1/99/100/999, bốn vị trí popup gồm màn hình hẹp và tọa độ âm, ba trạng thái rỗng/có mục/chọn. Chưa xác minh hiển thị thực tế, bàn phím, DPI hay click xuyên.

## F11 · B01–B24 · d8e1b51

[Đối chiếu bước 10](10-REGRESSION.md). Không phát hiện sai khác ngoài dự kiến trong 11 test và các nhánh mô phỏng. Nút compact thay arrow, các kết nối animation cũ được bỏ. Nhật ký và bộ nhớ chuyển sang command. Chưa có bằng chứng theo ca về click xuyên và QThread thực.
