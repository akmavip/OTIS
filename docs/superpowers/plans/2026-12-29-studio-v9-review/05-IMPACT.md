# Bước 5 · Bản đồ tác động tĩnh

[Ca kiểm](03-BEHAVIOR.md) · [Phát hiện](FINDINGS.md) · [Checkpoint](README.md). So V a8e29a3 và S 2f74449. Phạm vi 26 file Python có diff và 9 phụ thuộc, logo nhị phân chỉ đọc. Chỉ mục bên dưới ghi số dòng theo từng mốc. Không nhập Qt. Bảng này giới hạn phạm vi có thể sửa sau duyệt, không cấp quyền sửa logic. Tên module thuộc src/otis_culling/desktop trừ app, photo_grid ở thư mục cha. Phần chưa liệt kê mặc định chỉ đọc.

|Nhóm và ca|Giới hạn trình bày|Đường gọi và vùng bảo vệ|Kiểm trước khi đóng nhóm|
|---|---|---|---|
|Nền C08–10|theme, switch_control, photo_actions, table_toast_dialog|ThemeTokens.dark/light/high_contrast → dialog_style, filter_style, review_style, dialog_layout. Giữ motion_enabled, focus, hitButton, tín hiệu toggle và label_choices. Không thay theme sáng hoặc tương phản cao bằng màu tối.|So font Việt, 4 SVG, fallback, focus, disabled, giảm chuyển động. Kiểm package SVG ở gate build.|
|Gallery C05 B01–06, B09, B12, B18, B23|photo_grid.PhotoCardDelegate, otis_gallery_layout sau F01|make_gallery → PhotoGrid → PhotoListModel, GalleryRows.size → sizeHint → paint. Khớp card_action_rects, _hit_card_action, badge_layout và _paint_grid_caption. Không đổi preview_ratio, decoder, model, ID, cache hay cơ chế reset. _cancel_dragged_action trước thả. Menu/Shift+F10 → _show_card_keyboard_menu. Esc clearSelection, Enter openRequested, Space/Delete có guard và chặn lặp.|Tỉ lệ cực đoan, vùng bấm cạnh caption, kéo đi rồi về, đổi rộng cửa sổ, chọn ẩn rồi hiện lại. Không đổi LIST/LARGE.|
|Toolbar C03–04 B04–05, B09–12, B18, B20–24|otis_shell.make_heading, make_toolbar, make_gallery, ShellState và GalleryFilterControls|grid.keepRequested → toggle_keep, keepOnlyRequested/rejectOnlyRequested → set_manual_choice, batchRequested → apply_gallery_batch. bind_history kiểm review_shortcut_allowed, giữ Ctrl+Y. selectedIndexes → bulk_set_selected → _record_review → _commit_review. undo_review/redo_review và _step_mask chỉ đọc. Bảo vệ review_filters.BATCH_ACTIONS, eligible_keep_ids, mask và index.|So ID sau Undo/Redo, ô nhập không kích phím, menu cũ sau đổi tab/vùng chọn, kiểm không nhảy lưới. Q30B là ngoại lệ hẹp tại app._analysis_done, không sửa bộ máy lọc.|
|Footer C06–07 B16–17|otis_shell.make_gallery, folder_queue_panel.QueuePanel/QueueRow, live_lanes, progress_page|QueueButton.clicked → _set_expanded, QueueSession.timer.timeout → refresh → render. row.action → panel.action → act, opened → open_result. RuntimeCheck.finished → _ready, BuildCheck.finished → finished qua queued connection. Bảo vệ enqueue, controller.cancel, prompt_restart, workflows/folder_queue.Runtime.from_health và receipt.|So đóng danh sách với hủy, lỗi một việc, restart, thông báo, worker thoát và không xuyên click. Không đổi danh tính model.|
|Sidebar C02 C13 B15 B22|otis_shell.make_sidebar, accessibility.CompactReviewLayout, general_settings cho khóa sidebar mới, history_dialog|build_shell → make_sidebar, giữ folder_model, đường nguồn RAW, open_history và _history_batch_finished. Không thay catalog. GeneralSettingsDialog._restore_width, _gallery_width_changed dùng thumb_steps. Kiểm tương tác setFixedWidth, resize nhỏ và restore mode.|Lần đầu mở, thu rồi mở lại, GRID/LIST/LARGE, thay phiên, cài đặt cũ thiếu khóa và lỗi lưu.|
|Dialog C09–14 B07–08 B13–15 B19|general_settings, storage_dialog, subject_controls, profile_editor, evidence_validation_dialog, detail_dialog, large_review, group_review, scene_review, merge_review, history_dialog|otis_actions → ProfileController.edit → ProfileEditor; giữ hai tab, thử/hủy, validation worker. openRequested → open_photo, groupRequested → open_group_review. DetailOverlay, detail_decision, errors_page, transfer_dialog và app._prepare_transfer_dialog chỉ đọc. GroupReviewDialog._refresh theo asset_id. Không sửa xếp hạng, quota, merge hay giao dịch.|So label, focus, Esc/Enter, trái/phải, đích sau đổi thứ tự, hủy xác minh, trường bị khóa, phiên cũ và nhấp xuyên.|
|Header C01 C10 B18–19|otis_shell.make_header, background_tasks phần hiển thị|Giữ brand.application_icon, tài nguyên logo, NotificationBell.activated → _activate_notification, bộ quản lý task và lỗi.|Kiểm thông báo, giới hạn chiều rộng và bàn phím.|

### Giới hạn kết luận

Đây là bản đồ rủi ro, không phải chứng nhận tương đương. Trước từng nhóm chốt lại diff các caller, slot động và điều kiện enable theo phiên bản. Chưa xác nhận thao tác native, hiệu năng, kết quả album hay đóng gói. Không lấy demo làm chuẩn logic.

## Chỉ mục AST hai mốc

V/S là dòng khai báo a8e29a3 và 2f74449. = cùng AST, Δ khác hoặc thêm/bớt. Cột cuối đếm lời gọi connect/emit khác nhau theo tập biểu thức trong hàm, không khẳng định mất kết nối. Không bao gồm hằng cấp module, receiver động hoặc các đường chạy Qt.

|File và symbol|V/S|AST|−/+|
|---|---|---|---|
|app.py · MainWindow._analysis_done|1947/1942|Δ|0/0|
|app.py · MainWindow._commit_review|2575/2574|=|0/0|
|app.py · MainWindow._prepare_transfer_dialog|3587/3586|=|0/0|
|app.py · MainWindow._refilter_preserving_selection|2452/2451|=|0/0|
|app.py · MainWindow._refresh_counters|2176/2177|Δ|0/0|
|app.py · MainWindow._step_mask|2654/2653|=|0/0|
|app.py · MainWindow.apply_gallery_batch|2467/2466|=|0/0|
|app.py · MainWindow.bulk_set_selected|2482/2481|=|0/0|
|app.py · MainWindow.open_group_review|2395/2394|=|0/0|
|app.py · MainWindow.open_history|2914/2913|=|0/0|
|app.py · MainWindow.open_photo|2808/2807|=|0/0|
|app.py · MainWindow.redo_review|2669/2668|=|0/0|
|app.py · MainWindow.set_filter|2124/2125|=|0/0|
|app.py · MainWindow.undo_review|2662/2661|=|0/0|
|app.py · SettingsDialog.__init__|598/599|Δ|0/1|
|app.py · ensure_windows_fonts|55/55|Δ|0/0|
|desktop/background_tasks.py · NotificationBell.__init__|445/450|Δ|0/0|
|desktop/background_tasks.py · NotificationBell.refresh|526/531|=|0/0|
|desktop/background_tasks.py · Toast.__init__|382/382|Δ|0/0|
|desktop/background_tasks.py · Toast.mouseReleaseEvent|429/434|=|0/0|
|desktop/background_tasks.py · Toast.reposition|403/403|Δ|0/0|
|desktop/detail_dialog.py · PhotoDetailDialog.__init__|118/118|Δ|0/0|
|desktop/detail_dialog.py · PhotoDetailDialog._make_pane|367/377|Δ|0/0|
|desktop/detail_dialog.py · PhotoDetailDialog._update_labels|534/544|Δ|0/0|
|desktop/detail_dialog.py · PhotoDetailDialog.keyPressEvent|1046/1062|=|0/0|
|desktop/evidence_validation_dialog.py · EvidenceValidationDialog.__init__|6/8|Δ|0/0|
|desktop/folder_queue_panel.py · FolderPicker._add|125/127|Δ|0/0|
|desktop/folder_queue_panel.py · FolderPicker._refresh_selection|-/121|Δ|0/0|
|desktop/folder_queue_panel.py · FolderPicker._remove|118/114|Δ|0/0|
|desktop/folder_queue_panel.py · QueueButton.keyPressEvent|185/186|=|0/0|
|desktop/folder_queue_panel.py · QueueCompactBar.mouseReleaseEvent|278/-|Δ|1/0|
|desktop/folder_queue_panel.py · QueuePanel.__init__|291/285|Δ|1/0|
|desktop/folder_queue_panel.py · QueuePanel._animate_visibility|424/-|Δ|4/0|
|desktop/folder_queue_panel.py · QueuePanel._place|465/-|Δ|0/0|
|desktop/folder_queue_panel.py · QueuePanel._place_detail|-/381|Δ|0/0|
|desktop/folder_queue_panel.py · QueuePanel._set_arrow|381/-|Δ|0/0|
|desktop/folder_queue_panel.py · QueuePanel._set_expanded|394/407|Δ|3/0|
|desktop/folder_queue_panel.py · QueuePanel._update_caption|-/425|Δ|0/0|
|desktop/folder_queue_panel.py · QueuePanel.eventFilter|482/391|Δ|0/0|
|desktop/folder_queue_panel.py · QueuePanel.render|492/439|Δ|0/0|
|desktop/folder_queue_panel.py · QueuePanel.resizeEvent|531/-|Δ|0/0|
|desktop/folder_queue_panel.py · QueuePanel.sizeHint|487/-|Δ|0/0|
|desktop/folder_queue_panel.py · QueueRow.__init__|197/198|Δ|0/0|
|desktop/folder_queue_panel.py · QueueRow.render|229/233|Δ|0/0|
|desktop/folder_queue_panel.py · QueueSession.enqueue|666/618|=|0/0|
|desktop/folder_queue_panel.py · QueueSession.refresh|578/530|=|0/0|
|desktop/general_settings.py · GeneralSettingsDialog.__init__|62/50|Δ|2/3|
|desktop/general_settings.py · GeneralSettingsDialog._gallery_mode_changed|344/347|=|0/0|
|desktop/general_settings.py · GeneralSettingsDialog._gallery_width_changed|348/351|=|0/0|
|desktop/general_settings.py · GeneralSettingsDialog._restore_width|331/334|=|0/0|
|desktop/general_settings.py · GeneralSettingsDialog.show_settings|235/237|Δ|0/0|
|desktop/group_review.py · GroupReviewDialog.__init__|18/18|Δ|0/0|
|desktop/group_review.py · GroupReviewDialog._refresh|128/129|Δ|0/0|
|desktop/history_dialog.py · HistoryDialog.__init__|30/30|Δ|0/0|
|desktop/history_dialog.py · HistoryDialog.refresh|106/106|=|0/0|
|desktop/history_dialog.py · HistoryList.keyPressEvent|20/20|=|0/0|
|desktop/large_review.py · LargeReview.__init__|83/83|Δ|0/0|
|desktop/large_review.py · LargeReview.keyPressEvent|393/397|=|0/0|
|desktop/large_review.py · LargeReview.refresh|252/256|=|0/0|
|desktop/large_review.py · _info_section|64/64|Δ|0/0|
|desktop/live_lanes.py · LiveLanePanel.__init__|62/62|Δ|0/0|
|desktop/live_lanes.py · LiveLanePanel.open_photo|701/701|=|0/0|
|desktop/merge_review.py · MergeDialog.__init__|159/160|Δ|0/0|
|desktop/merge_review.py · MergeDialog.reload|239/246|Δ|0/0|
|desktop/merge_review.py · open_active_merge_review|463/470|Δ|0/0|
|desktop/otis_actions.py · FolderResults.keyPressEvent|37/37|=|0/0|
|desktop/otis_actions.py · GalleryActions.refresh|387/387|=|0/0|
|desktop/otis_gallery_layout.py · GalleryRows._add_row|65/66|=|0/0|
|desktop/otis_shell.py · GalleryFilterControls.__init__|443/492|Δ|0/0|
|desktop/otis_shell.py · GalleryFilterControls._render_popup|588/647|Δ|0/0|
|desktop/otis_shell.py · GalleryFilterControls._row_for|559/616|Δ|0/0|
|desktop/otis_shell.py · GalleryFilterControls.refresh|700/764|=|0/0|
|desktop/otis_shell.py · ShellState.selection|999/1067|=|0/0|
|desktop/otis_shell.py · SourceTree.keyPressEvent|308/313|=|0/0|
|desktop/otis_shell.py · _FilterCheckBox.hitButton|-/457|Δ|0/0|
|desktop/otis_shell.py · _FilterCheckBox.paintEvent|-/460|Δ|0/0|
|desktop/otis_shell.py · _FilterCheckBox.sizeHint|-/454|Δ|0/0|
|desktop/otis_shell.py · action|144/147|Δ|0/0|
|desktop/otis_shell.py · make_gallery|860/922|Δ|0/0|
|desktop/otis_shell.py · make_header|179/182|Δ|0/0|
|desktop/otis_shell.py · make_heading|359/364|Δ|0/0|
|desktop/otis_shell.py · make_sidebar|317/322|=|0/0|
|desktop/otis_shell.py · make_sourcebar|394/408|=|0/0|
|desktop/otis_shell.py · make_toolbar|721/785|Δ|0/0|
|desktop/otis_shell.py · style_shell_button|128/131|Δ|0/0|
|desktop/photo_actions.py · label_choices|11/19|Δ|0/0|
|desktop/photo_actions.py · style_decision|5/5|Δ|0/0|
|desktop/profile_editor.py · ProfileController.refresh|359/360|=|0/0|
|desktop/profile_editor.py · ProfileController.show_snapshot|409/410|Δ|0/0|
|desktop/profile_editor.py · ProfileEditor.__init__|449/453|Δ|0/1|
|desktop/profile_editor.py · ProfileEditor._preview|1162/1239|Δ|0/0|
|desktop/profile_editor.py · ProfileEditor.examples|1032/1100|Δ|0/1|
|desktop/profile_editor.py · ProfileEditor.scroll|651/710|Δ|0/0|
|desktop/profile_editor.py · ProfileEditor.update_diff|879/941|Δ|0/0|
|desktop/progress_page.py · percent_text|15/15|Δ|0/0|
|desktop/review_filters.py · eligible_keep_ids|302/303|=|0/0|
|desktop/scene_review.py · SceneReviewDialog.__init__|92/92|Δ|0/0|
|desktop/storage_dialog.py · StorageDialog.__init__|11/11|Δ|0/0|
|desktop/subject_controls.py · EyeThreshold.refresh|81/81|=|0/0|
|desktop/subject_controls.py · SceneSubjectDialog.__init__|146/146|Δ|0/0|
|desktop/switch_control.py · SettingsSwitch.__init__|-/53|Δ|0/2|
|desktop/switch_control.py · SettingsSwitch._move_knob|-/70|Δ|0/0|
|desktop/switch_control.py · SettingsSwitch._transition|-/74|Δ|0/0|
|desktop/switch_control.py · SettingsSwitch.hideEvent|-/84|Δ|0/0|
|desktop/switch_control.py · SettingsSwitch.paintEvent|-/89|Δ|0/0|
|desktop/switch_control.py · SettingsSwitch.sizeHint|-/66|Δ|0/0|
|desktop/table_toast_dialog.py · TableToastController.refresh|166/180|=|0/0|
|desktop/table_toast_dialog.py · TableToastDialog.__init__|82/82|Δ|0/0|
|desktop/table_toast_dialog.py · TableToastWorker.cancel|33/33|=|0/0|
|desktop/theme.py · ThemeTokens.dark|17/26|Δ|0/0|
|desktop/theme.py · ThemeTokens.high_contrast|13/21|Δ|0/0|
|desktop/theme.py · dialog_card|-/247|Δ|0/0|
|desktop/theme.py · dialog_layout|-/160|Δ|0/1|
|desktop/theme.py · dialog_style|-/52|Δ|0/0|
|desktop/theme.py · filter_style|-/87|Δ|0/0|
|desktop/theme.py · motion_enabled|-/37|Δ|0/0|
|desktop/theme.py · review_style|-/140|Δ|0/0|
|photo_grid.py · PhotoCardDelegate.__init__|357/359|Δ|0/0|
|photo_grid.py · PhotoCardDelegate._grid_overlay_height|-/392|Δ|0/0|
|photo_grid.py · PhotoCardDelegate._paint_grid_caption|-/837|Δ|0/0|
|photo_grid.py · PhotoCardDelegate._paint_list_labels|789/887|Δ|0/0|
|photo_grid.py · PhotoCardDelegate.badge_layout|470/481|Δ|0/0|
|photo_grid.py · PhotoCardDelegate.card_action_rects|413/422|Δ|0/0|
|photo_grid.py · PhotoCardDelegate.image_rect|390/396|Δ|0/0|
|photo_grid.py · PhotoCardDelegate.minimum_image_height|381/383|Δ|0/0|
|photo_grid.py · PhotoCardDelegate.paint|564/578|Δ|0/0|
|photo_grid.py · PhotoCardDelegate.scene_caption_rect|785/879|Δ|0/0|
|photo_grid.py · PhotoCardDelegate.sizeHint|546/560|Δ|0/0|
|photo_grid.py · PhotoCardDelegate.status_height|400/407|Δ|0/0|
|photo_grid.py · PhotoCardDelegate.status_rect|404/411|Δ|0/0|
|photo_grid.py · PhotoGrid._batch_menu|1125/1236|Δ|0/0|
|photo_grid.py · PhotoGrid._begin_selection_reset|1008/1116|Δ|0/0|
|photo_grid.py · PhotoGrid._cancel_dragged_action|-/1385|Δ|0/0|
|photo_grid.py · PhotoGrid._context_target|1116/1227|=|0/0|
|photo_grid.py · PhotoGrid._hit_card_action|1220/1329|Δ|0/0|
|photo_grid.py · PhotoGrid._pending_context_menu|1296/1427|Δ|0/0|
|photo_grid.py · PhotoGrid._remember_selection|995/1103|=|0/0|
|photo_grid.py · PhotoGrid._restore_selection|1012/1122|=|0/0|
|photo_grid.py · PhotoGrid._set_hover_position|1248/1363|Δ|0/0|
|photo_grid.py · PhotoGrid._show_card_keyboard_menu|1161/1271|Δ|0/0|
|photo_grid.py · PhotoGrid.clearSelection|1058/1168|=|0/0|
|photo_grid.py · PhotoGrid.focusOutEvent|-/1381|Δ|0/0|
|photo_grid.py · PhotoGrid.keyPressEvent|1082/1192|Δ|0/0|
|photo_grid.py · PhotoGrid.mouseMoveEvent|1263/1392|Δ|0/0|
|photo_grid.py · PhotoGrid.mousePressEvent|1271/1400|Δ|0/0|
|photo_grid.py · PhotoGrid.mouseReleaseEvent|1314/1445|Δ|0/0|
|photo_grid.py · PhotoGrid.set_thumbnail_size|1069/1179|=|0/0|
|photo_grid.py · PhotoListModel._apply_filter|317/319|=|0/0|
|photo_grid.py · PhotoListModel.refilter|326/328|=|0/0|
|photo_grid.py · PhotoListModel.set_filter|306/308|=|0/0|
|photo_grid.py · PhotoMenu.__init__|-/931|Δ|0/0|
|photo_grid.py · PhotoMenu.initStyleOption|833/941|Δ|0/0|
|workflows/folder_queue.py · Runtime.from_health|36/36|Δ|0/0|
|desktop/detail_decision.py · review_shortcut_allowed|248/248|=|0/0|
|desktop/folder_queue_controller.py · FolderQueueController.cancel|287/287|=|0/0|
|desktop/thumb_steps.py · snap_thumbnail_width|7/7|=|0/0|

Bước 6 · giới hạn theme.py, otis_shell.py (tooltip), background_tasks.py (Toast), photo_actions.py (style_decision), thêm desktop/result_icons.py chứa bốn vector custom đã duyệt dùng chung. Nhóm 1 chỉ photo_grid.py và desktop/otis_gallery_layout.py. Kiểm AST handler, SVG, style, fixture layout. Đồng bộ SPEC 02, CURRENT_STATE, ST03–04 và checkpoint. Không thay packaging.
Nhóm 4 · otis_shell.make_header thêm nút thu/mở workflow 3 cạnh wordmark để không phụ thuộc việc sidebar đang ẩn. general_settings.GeneralSettingsDialog dùng QSettings hiện có, không ghi khi khởi động. Chỉ đổi SIDEBAR_STYLE tại otis_actions và hình thức HistoryDialog.__init__ tại history_dialog. Không đổi xử lý catalog, xóa, mở lại, ánh xạ thư mục, phím hoặc CompactReviewLayout. Đồng bộ SPEC 02, CURRENT_STATE, findings, checkpoint.
Nhóm 5 · Chỉ presentation trong desktop/theme.py (dialog_style, filter_style, màu giao file), transfer_dialog.py (QSS và lề hai dialog), detail_dialog.py (panel và toolbar), large_review.py (màu và chữ). Đồng bộ SPEC 02, CURRENT_STATE, checkpoint và findings. KEEP detail_overlay, dialog_layout, bản nháp Cài đặt/Gu, quản lý bộ nhớ, nhóm, ghép, so sánh. PROTECT phím, event filter, modality, ID, worker, journal, COPY và khôi phục.
Nhóm 6 · Chỉ trình bày header workflow 3 trong desktop/otis_shell.py, nút Cài đặt chung ở general_settings.install_general_settings và chuông, popup tại background_tasks.NotificationBell.__init__. Đồng bộ SPEC 02, CURRENT_STATE, checkpoint và findings. Khóa tài nguyên brand, logo 34 px, wordmark, vị trí lệnh, activation, lịch sử thông báo, task manager, focus và giới hạn popup v9.
