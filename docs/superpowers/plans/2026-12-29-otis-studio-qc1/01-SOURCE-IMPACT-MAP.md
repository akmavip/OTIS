# G1 · Ma trận hành vi và tác động

## Bước 13 · G4 · DEV_CANDIDATE

- EDITABLE master, impact, PROGRESS và CURRENT_STATE. Commit và push đúng phạm vi đã duyệt đến R1/R2, giữ R3. Sau đó chỉ tạo thư mục mới dưới build và dist cùng biên nhận riêng ngoài Git. Giữ EXE gốc, các bản cũ và models dùng chung.
- READ_ONLY code, test, build.cmd, tools/package_windows.py, models/installed.py, workflows/queue_receipt.py và các tệp khóa. Kiểm nguồn sạch, SHA trên remote, môi trường ghim, hash và giấy phép, resolver nhúng, PE x64, kích thước, SHA256 và report. Dừng khi sai layout hoặc sai mã nguồn, không thay model hay bỏ qua kiểm tra. G5 chủ dự án chạy GUI, giữ log theo đúng bản thử.

## Sau bước 12 · R1–R2 · 29/12/2026 · ST04–05, QC10–12

- EDITABLE R1 · src/otis_culling/photo_grid.py, PhotoGrid._hit_card_action được gọi khi nhấn, thả và nhấp đúp. Bỏ riêng vùng Giữ/Bỏ phụ tại (5, 35) trong GRID. Vùng thật theo PhotoCardDelegate.card_action_rects kể cả ảnh hẹp, tag và +N giữ nguyên. Cập nhật điểm bấm cũ trong tests/ui/test_photo_card_hover_actions.py và test_pending_manual_override_actions.py. Kiểm điểm trống không phát keepRequested.
- EDITABLE R2 · src/otis_culling/app.py, MainWindow._append_live_scene nhận từ _analysis_live_groups và _analysis_done. desktop/detail_dialog.py, PhotoDetailDialog.__init__, append_scene_records, _update_labels và trạng thái hai nút. Chuyển số ảnh đến muộn từ Ảnh sau sang nhãn riêng gắn với ảnh đang xem. Bổ sung ca trong tests/ui/test_detail_compare033.py. Giữ neo theo ID và không báo khi thêm ảnh từ hàng Cần duyệt.
- READ_ONLY R3, checkpoint phục hồi, lựa chọn, thuật toán sắp tên và nhóm, quyết định, lịch sử, COPY, worker, nguồn, cache, model và đóng gói. Không đổi dữ liệu hay phiên cũ. Nếu sai vùng hoặc sai ID, dừng phần liên quan và chỉ lùi thay đổi R1/R2 được phép. Tài liệu gồm master, impact, QA, PROGRESS, 12-REGRESSION, SPEC/02 và CURRENT_STATE.

## Bước 12 · G3 · Rà hồi quy

- READ_ONLY với source, test và bản sao phiên 576. Đối chiếu diff và tệp mới của các bước 5–11 với B01–24, gồm sự kiện chuột, điều hướng, quyết định, phạm vi COPY, worker và khôi phục. Dùng lại biên nhận đúng phạm vi, không chạy lại nhóm cũ. Chỉ đo sắp xếp tên tổng hợp bằng filename_key theo Q66. Không khởi chạy ứng dụng.
- EDITABLE trong bước này gồm báo cáo [hồi quy](12-REGRESSION.md), liên kết từ master, impact, checkpoint và CURRENT_STATE.md. Giữ phát hiện trong báo cáo để chủ dự án duyệt trước khi sửa. Giữ dữ liệu và biên nhận chi tiết ngoài Git.

## Bước 11 · QC12 · EDITABLE

- desktop/gallery_order.py mới, chỉ dùng dữ liệu đã có. Khóa tên tăng tự nhiên theo stem, đường dẫn tương đối và ID. Chiếu tập ảnh và ID đối chiếu của review_order lên thứ tự hiển thị. tests/unit/test_studio_qc1.py::test_filename_order kiểm tên trùng, chèn muộn, thành viên, loại trừ và thứ tự duyệt.
- ../photo_grid.py PhotoListModel._signature, _row_key, _insertion_row, album_order, _visible_rows (thay _category_rows), _set_order, _sync_order và đường cập nhật qua append (chèn vào thứ tự đã tính), upsert, replace, refilter, _apply_filter. V và S dùng capture_key khi chèn và review_order khi có liên kết. Studio dùng chung thứ tự tên cho hàng hiện và khoảng chọn gồm ảnh ẩn. Không sắp tại chỗ analyses, không thay _by_asset_id, quyết định hoặc quy tắc chọn ẩn. Giữ workflow cũ.
- ../app.py MainWindow.open_photo, _review_now và _append_live_scene. desktop/detail_dialog.py PhotoDetailDialog.__init__, _review_records và cập nhật nút trước/sau khi bổ sung ảnh. Trước đây overlay áp review_order lần nữa. Giữ neo theo ID, lấy đúng thứ tự khi mở ảnh ngoài bộ lọc và khi nhận ảnh mới. Không đổi điều kiện hàng duyệt hoặc quy tắc kết thúc.
- READ_ONLY với desktop/large_review.py (navigate và _decide_v5 lấy hàng từ model), desktop/review_order.py, scene_review, so sánh, ghép, _refilter_preserving_selection, _restore_refilter_position, worker, engine, dữ liệu nguồn, cache, lịch sử và giao dịch COPY. Kiểm hàng 11 của QA. Nếu có sai lệch ngoài phạm vi, dừng phần đó và giữ thay đổi 1–10.

## Bước 10 · QC08 · EDITABLE

- desktop/review_filters.py BATCH_ACTIONS và batch_variant_mask mới. V chỉ có variants ở KEEP. S thêm Giữ/Bỏ cho ALL. Thêm variants vào ALL khi chọn nhiều, chỉ xét ID đang chọn có category KEEP, thuộc VARIANT_KEY của v9 và chưa bị loại. Dùng lại variant_mask, scoped_mask và keep_excluded. Không đổi định nghĩa thành viên, quyết định hay điều kiện COPY.
- ../photo_grid.py PhotoGrid.__init__, _batch_menu và _show_card_keyboard_menu. Dùng selectedIndexes hiện tại, khóa và giải thích khi không áp dụng được. Giữ lệnh đơn, menu bàn phím, lựa chọn ẩn và signal batchRequested. PhotoMenu.close_variant_menu chỉ đóng menu đang có lệnh biến thể khi model reset.
- ../app.py MainWindow.apply_gallery_batch giữ kiểm tra danh sách lệnh, tab, trạng thái và đúng tập ID lúc bấm. desktop/otis_shell.py make_gallery nối điều kiện sẵn sàng của GalleryFilterControls. Chỉ apply_variant_batch cho phép loại trừ cục bộ tại ALL. Tách phần ghi của _set_exclusions để tái dùng một bước lịch sử, cập nhật số đếm và COPY. Giữ _editable chỉ ở KEEP, không cho popup sửa tại ALL, không dùng replay để bỏ qua ghi lịch sử.
- tests/unit/test_gallery_selection.py hai ca trong QA kiểm chọn hỗn hợp, ID ngoài vùng, không hợp lệ, loại trừ chồng nhau, hoàn tác và làm lại. READ_ONLY với engine, worker, menu đơn, catalog, ledger, cache, model và giao dịch tệp. Nếu có xung đột, dừng tại QC08 và giữ thay đổi các nhóm trước.

## Bước 9 · QC04/09/10/11 · EDITABLE

- ../photo_grid.py PhotoCardDelegate.card_action_rects, badge_layout, badge_at, helpEvent, paint và _paint_grid_caption. Dùng một hình học cho vẽ, hover, bấm tag và nút chọn ở GRID. Giữ dải 28px, khoảng cách, tỷ lệ, màu và bốn vector result_icons.py có sẵn. Khi tắt kết quả, ẩn cả chữ quan hệ và vùng bấm tương ứng trong LIST và LARGE. Không đổi cột hoặc dữ liệu ảnh.
- desktop/result_icons.py thêm cỡ dùng chung. desktop/otis_shell.py _result_filter_icon và make_toolbar lấy cùng cỡ với dải tên, giữ tỉ lệ điểm ảnh và hành vi các tab. Tách _card_relation khỏi paint để dùng chung nội dung cũ.
- desktop/card_tags.py mới tách xếp ưu tiên, bỏ trùng và tính hàng khỏi Qt. Giữ mã và màu v9 từ issue_presentation.py. tests/unit/test_studio_qc1.py::test_tag_priority kiểm dữ liệu tổng hợp. tests/ui/test_issue_badge_click_action.py cập nhật thứ tự được duyệt, chỉ kiểm cú pháp.
- PhotoGrid._hit_card_action và sự kiện chuột → desktop/otis_shell.py nối riêng detailsRequested với MainWindow.open_photo(show_details=True) cho +N. Giữ ID, chọn ẩn, kéo, phím, Giữ/Bỏ, mở nhóm và bằng chứng theo mã. Chặn thao tác xuyên tag. Không đổi app.py, review_filters, logic nhóm hoặc menu QC08.

## Bước 8 · QC05 · EDITABLE

- desktop/profile_editor.py ProfileController.edit → ProfileEditor.__init__, change_selection, reject, save, persist và loại bỏ examples. V và S đều có hai lệnh lưu chung persist, khác cờ default. Dùng một hàng trong footer của dialog_layout, giữ primary và đường ×/Esc → reject. So nháp sau khi nạp và lựa chọn học gu khi đóng. Tạo, nhân bản, đổi tên vẫn không tự đặt mặc định. Giữ tham số default của save cho caller offscreen_automation.py (chỉ đọc).
- desktop/profile_save.py mới tách giao dịch hiện tại khỏi Qt để kiểm bằng tests/unit/test_studio_qc1.py::test_save_default với SQLite cô lập. Không sửa ProfileStore, settings, template, validation, preview, commit_preview hay thuật toán. tests/ui/test_profile_editor032.py chỉ thích nghi thao tác đóng nháp đang mở, không chạy Qt.

## Bước 7 · QC03/13 · EDITABLE

- desktop/otis_shell.py make_gallery, ShellState._flags và sync → desktop/folder_queue_panel.py QueuePanel, QueueRow, QueueSession.refresh và FolderPicker._refresh_selection/_submit. Panel nổi trên vùng trung tâm, không thêm hàng layout. Giữ bảng xác nhận, lệnh hủy theo ticket, phục hồi và outbox. Chỉ đọc lô chưa kết thúc để đếm, không xóa thẻ trong DB. Chỉ nhận lựa chọn nhiều thư mục từ picker.
- ../app.py MainWindow._activate_notification, reopen_history_entry, _selection_changed → PendingAlbum trong folder_queue_panel.py, thay defer_open và clear_request của QueueSession. Không phụ thuộc việc có controller hay build receipt. Không hủy load đang chạy. Không sửa chuông, lịch sử hay COPY.
- MainWindow._apply_history_snapshot, _analysis_idle, _stop_finished, _worker_error, _analysis_done, refilter_saved_run, resume_analysis và đường dọn phiên. Chỉ ghi nhận khóa checkpoint hiện có trong AnalysisWorker._analyze_with làm metadata cho UI. Không thay logic worker, scheduler, cách lưu hay tái sử dụng checkpoint. desktop/progress_visibility.py mới tách quy tắc hiển thị, kiểm tra chỉ đọc và yêu cầu chờ cho tests/unit/test_studio_qc1.py::test_pending_and_resume.
- Đối chiếu a8e29a3 → c2b524f. Cả hai để Mở khi rảnh trong queue. S còn thêm detail vào layout và giữ hàng đã kết thúc. _apply_history_snapshot có thể mang Tiếp tục sang phiên đã lưu. Giữ nguyên khi thao tác mở thất bại trước khi thay phiên.

## Bước 6 · QC06–07 · EDITABLE

- desktop/otis_actions.py GalleryActions._refresh_gates, can_transfer, analyze, can_analyze và kiểm tra khi nhấn. desktop/gallery_action_policy.py mới tách điều kiện theo đúng đối tượng worker, quyết định chuyển phân tích và neo tên để kiểm phi Qt. Giữ _idle nghiêm cho lệnh khác và can_queue_analysis khi dừng.
- ../app.py MainWindow khởi tạo, _start_history_batch, _request_live_thumbnail, refilter_saved_run và hàm hỗ trợ chờ, khôi phục neo. Không thay _active_workers, _verified_reclassification, _commit_settings, start_analysis, scheduler hoặc _history_loading. Sau chờ phải kiểm lại phiên, nguồn và xung đột. Dùng API hiện có của PhotoGrid và LargeReview.
- ../app.py _prepare_transfer_dialog → desktop/transfer_dialog.py TransferPlanDialog._selection. Bắt buộc gọi validator của Studio khi chọn Đạt kể cả chưa loại tag. _decision_matches kiểm hai phía xác nhận. Giữ cơ chế ràng buộc bản ghi, task manager và ghi file.
- tests/unit/test_studio_qc1.py và tests/unit/test_fast_refilter.py. Ca cũ mặc định chạy phân tích đầy đủ khi thiếu số đo trái QC06. Thay bằng ca xác nhận và từ chối trên chính hàm điều phối phi Qt.

## Bước 5 · QC01 · EDITABLE sau duyệt demo

- desktop/otis_shell.py make_sidebar → SidebarGrip mới nằm trong lề phải, SourceDirectoryProxy.data và header cây nguồn ở workflow 3+. Giữ SourceFolders.__init__ nhận layout dọc và parentWidget, không đổi Enter, double-click mở nguồn, tìm kiếm và history.
- desktop/accessibility.py CompactReviewLayout.update_width và xử lý kéo → desktop/sidebar_width.py mới để tách quy tắc thuần khỏi Qt, kiểm bằng tests/unit/test_studio_qc1.py::test_sidebar_restore. MainWindow.resizeEvent chỉ đọc. Không ghi giá trị bị kẹp tạm khi đổi cửa sổ.
- desktop/general_settings.py GeneralSettingsDialog.__init__ → đọc gallery/sidebar-width và nối lưu qua _store khi thả hoặc reset. Giữ nguyên _show_sidebar, _toggle_sidebar và khóa thu gọn. Các nhóm sau vẫn CONDITIONAL.

V = origin/v9/update a8e29a3, S = c2b524f. Đối chiếu tĩnh. Đường dẫn từ src/otis_culling/desktop, dấu ../ chỉ thư mục cha. Ngoài nhóm đã mở rõ ở trên, toàn bộ source READ_ONLY. Sau duyệt chỉ các điểm CONDITIONAL sau mới có thể chuyển EDITABLE trong checkpoint nhóm tương ứng. Mở rộng phải ghi lý do và kiểm caller trước.

|Nhóm|V → S và thao tác|Điểm tác động có điều kiện|Đích và rủi ro cần kiểm|
|---|---|---|---|
|5|CompactReviewLayout.update_width giống nhau, gọi setFixedWidth 164/206/222/242. S có thu/mở|accessibility.py update_width, otis_shell.py make_sidebar, general_settings.py _show_sidebar, _toggle_sidebar|Áp giới hạn 180 chỉ khi kéo. Cấu hình cũ thiếu khóa vẫn tự động. Không kẹp vĩnh viễn hoặc đổi lề footer|
|6|Cả hai GalleryActions._idle và _refresh_gates xét worker. Bấm Lọc lại hoặc Chuyển ảnh Đạt khi cuộn|otis_actions.py can_analyze, can_transfer, analyze, transfer và hai điểm trên → ../app.py refilter_saved_run, _prepare_transfer_dialog, _exec_transfer_dialog|Chỉ phân loại worker tại cổng hai lệnh. _active_workers vẫn liệt kê đủ khi shutdown. Giữ khóa history, nguồn, giao dịch. Xác nhận tại thời điểm nhấn và thực thi|
|7|V và S chuyển mở bận qua defer_open. S có vùng queue riêng|../app.py _activate_notification → folder_queue_panel.py QueueSession.defer_open, _retry_open, refresh, QueuePanel.render, _set_expanded → otis_shell.py make_gallery, ShellState.sync|Yêu cầu chờ độc lập với job. Đọc trạng thái thực khi hoàn tất, đối chiếu nơi bật resume_button trước khi sửa. Không suy ra checkpoint từ phần trăm|
|8|Hai đường lưu và Xem ảnh ví dụ còn hiện trong S|profile_editor.py ProfileEditor.__init__, save, persist, preview, _apply_state, examples|Dùng luồng default=True, kiểm lỗi ghi và Gu nhà máy. Không đổi validation, tham số hoặc tự áp dụng|
|9|V có lý do và quan hệ. S thêm icon riêng và dải tên, vẫn vẽ nhãn trạng thái|../photo_grid.py PhotoCardDelegate.paint, badge_layout, badge_at, helpEvent và PhotoGrid nhận chuột, result_icons.py RESULT_SVG dùng chung otis_shell.py|Một bộ tọa độ cho vẽ và click. Giữ tab, hit-test, ID, high contrast, phép kéo. issue_presentation.py chỉ đọc|
|10|V chỉ KEEP có variants. S thêm ALL keep/reject|desktop tính từ trên · review_filters.py BATCH_ACTIONS, scoped_mask → ../photo_grid.py PhotoGrid.contextMenuEvent → ../app.py apply_gallery_batch. Đối chiếu otis_shell.py _editable|Chỉ mở ngoại lệ cho menu ALL, không mở toàn bộ bộ lọc. Kiểm lại ID và tab khi menu đang mở|
|11|S dùng review_order khi dựng hàng liên quan. Thứ tự tên chưa được bảo đảm|../photo_grid.py PhotoListModel.replace, album_order, _category_rows, _set_order, _sync_order, _apply_filter. Kiểm caller large_review.py, detail_dialog.py và ../app.py _refilter_preserving_selection|Sắp sau khi tính membership, giữ context_ids. Không sửa desktop/review_order.py hay thứ tự riêng scene_review, so sánh, ghép. Điều hướng ảnh lớn theo cùng danh sách|

READ_ONLY ngoài bảng, đặc biệt core, models, policy, cache, catalog, scheduler, transfer transaction, logo, QC02, ST06 và ST08. Bảo toàn cài đặt cũ, RAW/JPG trùng stem, lựa chọn ẩn, undo/redo và kết quả tay. Chưa cấp quyền đổi hành vi chuyên biệt. Kiểm thử có điều kiện trong tests/unit/test_gallery_selection.py và tests/unit/test_studio_qc1.py (mới) ở gốc repo.
