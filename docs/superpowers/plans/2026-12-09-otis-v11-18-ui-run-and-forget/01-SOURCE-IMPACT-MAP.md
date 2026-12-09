# v11.18 Source impact map

Baseline `f7fa606`. Đường dẫn tính từ `src/otis_culling/`. Số dòng là tại baseline, chỉ để định vị.

## EDIT

| File / symbol | Caller / consumer | Thay đổi | Bất biến cần giữ | Kiểm |
|---|---|---|---|---|
| `desktop/otis_shell.py::SourceTree` (205) | `make_sidebar` 312–322, `SourceFolders` | `doubleClicked` → `confirm_selection` (PD-01) | `sourceSelected` chỉ phát khi thư mục hợp lệ (`can_confirm`); `expand_startup_path` vẫn dừng khi chọn | owner GUI A1 |
| `desktop/otis_actions.py::SourceFolders` (47–158) | `GalleryActions.__init__` | Bỏ `self.choose`; `results.itemDoubleClicked` → `select`; `_update_choice` / `_confirm` bỏ hoặc rút gọn | Enter trên cây / danh sách vẫn chọn; tìm kiếm thư mục giữ nguyên | owner GUI A1 |
| `desktop/review_filters.py::DEFAULT_KEEP_EXCLUSIONS`, `reset_keep_exclusions` (8–15) | `photo_grid.py` 85, 140; `otis_actions._refresh_outcomes` (`eligible_keep_ids`) | Mặc định rỗng; `VARIANT_KEY` cho `preserve_variant` (PD-02) | Không đổi `record_outcome`, catalog, `select_export_records` theo mask chủ đặt | test non-Qt + fence |
| `desktop/otis_actions.py::GalleryActions.__init__` menu (176–203), `prepare_menu` (377–386) | menu Cài đặt lọc | Bỏ `analyze`, `source-folders` khỏi menu; separator (PD-03). `prepare_menu` bỏ 2 dòng `menu_actions[...]` tương ứng | `rescan_button.clicked → analyze` giữ; `choose_sources` hàm giữ (không còn nút gọi) | py_compile; owner GUI A3 |
| `desktop/studio_menu.py::add_scene_actions` (5–9) | `GalleryActions.__init__` | Bỏ mục "Ý nghĩa các nhãn…" | `open_glossary` vẫn dùng ở `scene_review.py`, `issue_presentation.py` | py_compile |
| `desktop/otis_shell.py::make_toolbar` thumb slider (714–720), `ShellState.view` (885–889) | `general_settings`, `accessibility.py` 35/99 | 6 nấc, `setTracking(False)`, tick (PD-04); `view()` snap trước `setValue` | `set_thumbnail_size` clamp 130–420 giữ | test `snap_thumbnail_width`; owner A4 |
| `desktop/general_settings.py::_restore_width`, `_gallery_width_changed` (178–201, 88–89) | thumb slider | Snap giá trị lưu; bỏ điều kiện `isSliderDown` (tracking off) nhưng giữ lưu khi thả | Khoá QSettings `gallery/width-GRID` không đổi tên | owner A4 |
| `desktop/thumb_steps.py` (MỚI) | slider, general_settings | `THUMB_STEPS`, `snap_thumbnail_width` thuần Python | — | test non-Qt |
| `desktop/live_lanes.py::LiveLanePanel` | `make_progress`, app.py (1393, 1639–1640, 1764, 1785–1790, 1867, 1882–1886, 1941, 1990, 2009–2018, 2089, 2104–2109, 2659–2722) | `summary_only` (PD-05), `set_elapsed`, `set_source_line`; các API giữ chữ ký | `isHidden()` vẫn là cờ trang tiến độ của `ShellState`; `lane_counts` đúng | py_compile; owner A5 |
| `desktop/otis_shell.py::make_progress` (727–755) | `build_shell` | v3: `summary_only=True`, không nối 3 signal xem ảnh; bỏ `review_now_button` | v2 giữ wiring cũ (N5) | py_compile |
| `desktop/otis_shell.py::ShellState.sync` (924–955) | `counts`, timer state | Ẩn merge/group/rescan/transfer khi `progress_page` (PD-10) | Visibility analyze/rescan sau khi xong giữ logic cũ | owner A5 |
| `desktop/merge_review.py::update_merge_button` (120–127) | `ShellState.counts`, các nơi khác | thêm `and window.live_lanes.isHidden()` | Text/enable giữ | py_compile |
| `app.py` | — | (a) gỡ `review_now_button.setEnabled` ở 1621, 1769, 2809, 2913; (b) `_run_clock_started`, `_run_clock_timer` (PD-07) đặt ở chỗ bắt đầu worker (~1639) và chỗ bắt đầu Lọc lại (`refilter_saved_run`), dừng ở complete/fail/cancel; (c) `_open_live_photo` (2721) return khi đang chạy; (d) `_notify_committed_result` (3274) truyền `elapsed_s`, `folder`; (e) `cancel_analysis` (3503) ghi thông báo CANCELLED, trạng thái "Đang dừng…", timing mark; (f) `_task_finished` (3437) `QApplication.alert`; (g) `_start_after_stop` + `_analysis_idle` (1808) | Không đổi luồng lưu kết quả, `_discard_analysis_events`, resume/checkpoint; không hai worker | test hàm thuần; owner A5–A8 |
| `storage/notification_snapshot.py::_validated`, `result_snapshot`, `snapshot_lines` | `insert_notification`, `read_notifications`, bell | Khoá tuỳ chọn `elapsed_s`, `folder` (PD-08) | Bảng không đổi; bản ghi cũ hợp lệ (N2); khoá lỗi bị bỏ riêng khoá, không loại bản ghi | test non-Qt + fence |
| `desktop/background_tasks.py::notification_text` (308–322) | toast, bell, status | Câu có thời gian/thư mục; nhánh `CANCELLED` (PD-08, PD-09) | Câu copy/refilter thất bại giữ | test non-Qt + `test_v6_notification_text.py` |
| `desktop/elapsed_text.py` (MỚI) | live_lanes, background_tasks | `format_clock`, `format_elapsed` thuần | — | test non-Qt |
| `desktop/otis_actions.py::_refresh_gates`, `can_analyze` (338–375, 273–277) | gate timer 150 ms | cổng cho phép bấm Phân tích khi chỉ còn worker phân tích đã dừng (PD-12), qua hàm thuần `stop_gate` | Không mở cổng khi có worker khác (preview/settings/history/transfer) | test non-Qt `stop_gate` |
| `workflows/stream_analysis.py`, `performance/analysis_pool.py::close`, `_close_lanes` | worker phân tích | Chỉ timing marks (PD-11) ở T5; sửa PD-13 CONDITIONAL | Không đổi thứ tự/kết quả chấm ảnh; checkpoint | py_compile; log G5 |

## CONDITIONAL

| File | Điều kiện | Ghi chú |
|---|---|---|
| `performance/analysis_pool.py::_close_lanes`, `close` | Log G5 xác nhận H1 | đóng lane song song, cùng hạn |
| `workflows/stream_analysis.py` vòng chấm | Log G5 xác nhận H2 | không chấm serial phần còn lại sau `should_cancel()` |
| `performance/analysis_pool.py::_spawn_many` | Log G5 xác nhận H3 | bỏ chờ spawn khi stop |
| `tests/unit/test_v9_ui_export_hotfix.py` 323, 337 | PD-02 | đổi kỳ vọng mặc định ẩn biến thể |
| `tests/unit/test_v6_notification_text.py` | Nếu câu analysis COMMITTED khác chuỗi kỳ vọng | đổi kỳ vọng theo PD-08 |

## READ_ONLY

Engine/pipeline phân tích (`engine.py`, `culling/*`, `models/*`, `media/*`), policy/Gu/chế độ (`otis_profiles.py`, `domain/settings.py`, `desktop/profile_editor.py`), Gu studio (`learning/*`, `studio_preferences.py`), catalog/cache (`storage/session_catalog.py`, `analysis_checkpoints.py`), chuyển ảnh (`transfers/*`, `transfer_dialog.py`), cửa sổ chi tiết (`detail_dialog.py`), `photo_grid.py` (trừ khi cần import hằng), packaging (`tools/package_windows.py`, `build.cmd`).

## Qt tests liên quan (D004/D011: NOT_RUN, có thể lệch sau thay đổi)

`tests/ui/test_live_preview_workflow.py`, `test_main_live_lanes_wiring.py`, `test_live_lanes_full_interaction.py`, `test_live_lanes_thumbnail_preview.py`, `test_analysis_retry_and_live_groups.py`, `test_otis_actions.py`, `test_otis_general_settings.py`, `test_otis_progress.py`, `test_v3_source_confirmation.py`, `test_acceptance_filter_controls.py`, `test_keyboard_and_high_contrast.py`, `test_terminal_analysis_queue.py`, `tests/v5/test_g08_progress.py`, `tools/smoke_v3_windows.py`. Không sửa, không chạy trong plan này; ghi STALE_RISK. GUI do chủ nghiệm thu thay thế. Non-Qt `tests/unit/test_live_lane_counts.py`, `test_live_preview_size.py` nằm trong fence nếu import được không cần QApplication; nếu cần Qt thì NOT_RUN.

## Regression matrix (07)

| Vùng | Trạng thái |
|---|---|
| Source / RAW+JPG / stale | READ_ONLY (chọn nguồn chỉ đổi cách kích hoạt, `_confirm_source` giữ) |
| Model / worker lifecycle | EDIT nhẹ (timing marks, cờ tự chạy); PD-13 CONDITIONAL |
| Quality / grouping / variants | READ_ONLY (chỉ mask hiển thị biến thể) |
| Gu / settings / legacy | READ_ONLY; QSettings width giữ khoá |
| Manual / merge / ledger | READ_ONLY |
| Gallery / progress / reasons | EDIT (trang tiến độ, mask mặc định, nút đầu trang) |
| Cache / history | READ_ONLY; bảng thông báo thêm khoá JSON tuỳ chọn |
| Transfer | READ_ONLY (đếm theo mask như trước v11.2) |
| Packaging | READ_ONLY; DEV build T6 |
