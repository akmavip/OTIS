# V6 — Source Impact Map

**Mốc khảo sát:** d54b12126627f329a8e94d2aca94ff2b2d35b5af. **Loại bằng chứng:** đọc source, tên test, JUnit V5; chưa chạy code/test.

Các đường source dưới đây tương đối với src/otis_culling/. File test/tool tương đối với repo. Revision 4: “Dự kiến sửa” cho phép đúng symbol/hành vi được nêu, không cho phép refactor cả file. Cột dependency là READ_ONLY mặc định; chỉ sửa qua gate mục 4. Tên test ở đây là REFERENCE_ONLY; danh sách RUN_REQUIRED duy nhất ở 06. Owner kiểm GUI 100%.

## 1. Requirement → source → tác động

| ID / nhóm | Hiện trạng đọc được | File, class, method dự kiến sửa | Dependency cần giữ |
|---|---|---|---|
| V6.01 / G1 | make_sidebar đặt root ở Path.home(); SourceTree có timer single-click phát sourceSelected. SourceFolders còn tab/nút pin và itemClicked chọn nguồn | desktop/otis_shell.py: SourceTree, make_sidebar; desktop/otis_actions.py: SourceFolders.__init__, render, select, _choose_result; app.py: _tree_clicked, _tree_activated, _select_active_source | _confirm_source, source mode JPG/RAW/hai root, source preview generation; thao tác chọn không tự chạy phân tích |
| V6.02 / G1 | make_toolbar tạo QCheckBox; set_show_filter_results và mở history đã có đường OFF | desktop/otis_shell.py: make_toolbar; app.py: SettingsDialog._Switch, MainWindow.set_show_filter_results/start_analysis/_apply_history_snapshot | photo_grid.py painter, desktop/detail_dialog.py, desktop/large_review.py: kiểm đường hiển thị; chỉ sửa nếu còn overlay không tuân flag |
| V6.03, B1 / G2 | GalleryFilterControls._reorder xóa/chèn row; ReviewFilterIndex đã trừ đóng góp cũ theo asset ID | desktop/otis_shell.py: GalleryFilterControls; desktop/review_filters.py: ReviewFilterIndex.update; app.py: _sync_detail_filter, _refresh_issue_counts; photo_grid.py: PhotoListModel.append/replace/upsert/refilter | Bản sửa wrapper legacy d54b121 dùng picker.model().clear phải được bảo toàn; không mang lỗi lifetime trở lại |
| V6.04 / G5 | LiveProgressController lấy completed/elapsed từ đầu phase và số % nguyên; stream ban đầu gửi n=0, progress có tổng chỉ ở manifest cuối | desktop/progress_page.py: LiveProgressController; app.py: AnalysisWorker callbacks, _analysis_live_photo/_analysis_progress/_render_live_updates/_analysis_done/pause_analysis/resume_analysis; workflows/stream_analysis.py: analyze_stream; desktop/live_lanes.py; desktop/otis_shell.py: make_progress | engine.py: analyze_asset/analyze_folder chỉ thêm telemetry ở biên cần thiết; workflows/events.py thêm trạng thái/event nếu cần; không đổi thuật toán hoặc cache key |
| V6.05, B2 / G3 | HistoryDialog có nhiều nút; Mở thiếu nguồn chỉ báo lỗi; relink button chỉ cập nhật theo selection/refresh | desktop/history_dialog.py: __init__, reopen_selected, relink_selected, copy_selected_path, forget_selected; app.py: open_history/reopen_history_entry | storage/session_catalog.py: relink/load_run_snapshot; desktop/detail_overlay.py: DetailOverlay/_DismissSequence; _commit_settings và evidence worker chống stale |
| V6.06 / G2 | active_groups chỉ nhận PLAN có assignments và usable_pair, bỏ pending_pair và nguồn stale; UI chọn nhóm bằng combo | desktop/merge_review.py: NEW merge_review_entries, active_groups adapter, update_merge_button, open_active_merge_review, MergeDialog.__init__/reload/change | culling/merge_review.py: pending_pair/manual_scopes/plan_ids để đọc dữ liệu; app.py: keep_pair_as_merge_sources, _commit_review, undo_review/redo_review; catalog/review ledger; thumbnail service |
| V6.07 / G1 | NotificationBell.setText dùng emoji và số; popup QMenu chỉ một dòng notification_text | desktop/background_tasks.py: NotificationBell, notification_text; desktop/otis_shell.py: icon/_PATHS và style liên quan | TaskManager.notifications/unread_count/mark_read và MainWindow notification navigation; dữ liệu SQLite không đổi schema nếu không cần |
| V6.08 / G2 | PhotoGrid.keyPressEvent nuốt Delete; detail/large đã có Space keep-only nhưng chưa có nhánh Delete tương ứng | photo_grid.py: PhotoGrid.keyPressEvent và signal; desktop/detail_dialog.py: keyboard setup/keyPressEvent/_keep_from_keyboard; desktop/large_review.py: keyboard setup/keyPressEvent/_decide_v5; desktop/detail_decision.py | app.py: set_manual_choice/_commit_review; desktop/review_order.py; chặn focus nhập liệu, auto-repeat, modal không liên quan |
| V6.09 / G1 | Nhiều style nằm trong otis_shell, hộp thoại và general_settings; đã có vector icon helper | desktop/otis_shell.py: style/action/icon; desktop/theme.py; style cục bộ trong các dialog đang sửa; desktop/general_settings.py: apply_preview_surface nếu override font | Không thay scale hệ điều hành bằng CSS rồi gọi là native 125%; không đổi brand toàn cục ngoài yêu cầu |
| V6.10 / G4 | Có core.CullingSettings, domain.CullingSettings, ProfileStore và hai đường lưu/apply; một số params chỉ nằm trong policy | desktop/profile_editor.py: ProfileController.classic_settings/configure_run, ProfileEditor.fill/draft/persist/preview; app.py: SettingsDialog.apply, _commit_settings, _verified_reclassification; domain/settings.py; otis_profiles.py chỉ wiring/validation có bằng chứng | PARAMS/factory defaults READ_ONLY; engine.py; workflows/reclassify.py, reclassification_evidence.py; culling/decision_policy.py, scenes.py, review_quota.py; models trong bảng settings chỉ conditional; giữ default/fallback burst |
| V6.12 / G3 | SettingsDialog và TransferPlanDialog vẫn hiển thị MOVE/COPY, caption MOVE đang khóa; core/domain defaults vẫn MOVE | app.py: SettingsDialog._fill/apply; desktop/transfer_dialog.py: TransferPlanDialog.__init__/preview_plan/confirm_copy; core.py/domain/settings.py: mặc định mới nếu ảnh hưởng đúng luồng | Giữ MoveService/recovery của giao dịch cũ; COPY preflight/journal/task manager/notification; không bật MOVE |

## 2. Các thay đổi hạ tầng giới hạn

- tools/qa_v6.py (mới, G0): adapter chạy tập nhỏ, môi trường QA cách ly, timeout và summary; nhập lại run_child/pytest_child và helper phù hợp từ tools/qa_v5.py. Không sao chép cả campaign framework.
- tests/v6/test_qa_runner.py: U0 của manifest; tái dùng helper/fixture G00 nếu có, chỉ thêm node chứng minh entrypoint mới kill đúng child/cháu và không đụng process đối chứng do QA tự tạo.
- UI switch: ưu tiên dùng lại SettingsDialog._Switch; nếu cần tách để dùng chung, thêm đúng một widget module nhỏ desktop/switch_control.py, giữ alias tương thích. Không tạo design system mới.
- Test V6 mới chỉ là node/file NEW trong manifest 06. Nếu đã có exact coverage tương đương thì thay bằng node hiện có và ghi lý do; không chạy cả hai. Không tạo bản test nhân đôi tests/v5.
- Interfaces mới chốt tại master: source/proxy model accessors cho tag; merge_review_entries cho danh sách/count; LiveProgressController.record_sample/set_total cho telemetry. Helper COPY tại transfer_dialog chỉ được normalize mode của giao dịch mới; không sửa recovery MOVE cũ.

## 3. Bảy lỗi V5 và mức xác nhận

| Lỗi | Bằng chứng đang có | Xử lý và chủ nhóm |
|---|---|---|
| B1: preload tag, 1 node | JUnit: slot.data() là None; source removeItem/insertItem giải thích mất identity | G2: stable source model; test index tại lớp đúng với zero-row visibility V6, giữ count/selection/dedup assertions |
| B2: concurrent relink, 1 node | Test tạo HistoryDialog trước rename, click nút được disable từ trước; JUnit còn đường original | G3, kiểm lại sau G4 nếu đổi settings: tái hiện bằng luồng Mở mới, chứng minh relink thật đã commit trước assertion stale-write |
| B3: keeper, 4 params | Fixture tạo PhotoAnalysis không có face observations hợp lệ; JUnit A còn override True nhưng disposition technical | G2: tạo A hợp lệ, assert keep trước lỗi; chỉ làm B lỗi; kiểm runtime + persisted snapshot. Chưa kết luận chỉ do fixture |
| B4: crop landmark, 1 node | FakeDetector chỉ có 2 câu trả lời; face.py có crop detect và full-frame detect, sắp diện tích; JUnit thiếu face_observations | G4: capture diagnostics/call input, sửa fake theo hợp đồng thật, so tọa độ tương ứng; chỉ sửa production nếu lỗi vẫn tồn tại |

Nguồn JUnit: handoff V5 -r2/evidence/runs/rev2-source-full-qt-item-lifetime/junit.xml. Không đổi JUnit cũ hoặc gắn kết quả lịch sử thành V6 PASS.

## 4. Quy tắc mở rộng phạm vi

1. **Sửa trực tiếp:** chỉ symbol được ghi và hành vi tương ứng V6/B1–B4. app.py, engine.py, core.py xuất hiện trong bảng không có nghĩa toàn file được phép thay.
2. **Sửa dependency có điều kiện:** phải có call path hoặc targeted failure cho thấy sửa trực tiếp chưa đủ. Trước sửa, bổ sung một hàng: requirement → file/symbol → bằng chứng → thay đổi nhỏ nhất → regression bị ảnh hưởng. Giữ interface và semantic ngoài requirement. Đây là quyết định triển khai trong phạm vi đã duyệt, không phải vòng xin phép mới.
3. **Ngoài phạm vi:** đổi yêu cầu, mô hình phân loại/ranking/grouping, model weights/signature, cache key, migration schema/DB hàng loạt, source identity/hash, transaction/revision semantics hoặc recovery journal phải dừng phần phụ thuộc và xin owner duyệt nếu thật sự cần. Tiếp tục task độc lập; không tự mở rộng để test xanh.
4. **File/test mới:** helper/widget theo map, dependency phát sinh qua gate2. Test mới là các node/file NEW trong manifest06; chỉ bổ sung exact non-Qt node khi đạt gate coverage gap của06 và ghi trước chạy. Qt cố định Q1/Q2/Q3 với6 ca, không thêm params/case; không full suite.
5. **Điều kiện dừng:** requirement đạt phần AI + receipt đúng footprint + diff không vượt map → commit/push/checkpoint rồi chuyển nhóm. Không tiếp tục cleanup, refactor hoặc chạy thêm test để tăng evidence.

| Requirement | Dependency | Bằng chứng | Thay đổi nhỏ nhất | Regression |
|---|---|---|---|---|
| G0 deadline | tools/qa_v5.py: run_child | Timeout chạy hai lượt terminate/kill nếu còn PID, xen giữa có wait tối đa 5s, tổng có thể vượt 15s | Một lượt cleanup khi timeout, tiếp tục ghi PID còn lại và TIMEOUT; giữ campaign | U0, cùng watchdog |
| V6.02 | desktop/large_review.py: _show_record; desktop/detail_dialog.py: __init__, _show_decoded_frame | Large tự tô dim/tag; Detail tự vẽ vùng khi mở evidence; cả hai chưa dùng cờ gallery | Chuyển cờ hiển thị sang Large/Detail, giữ ảnh và giao dịch | S, owner H02 |
| V6.08 | desktop/photo_actions.py: label_choices | Large và Detail dùng chung hàm ghi đè nhãn nút ở mỗi lần refresh | Hiển thị phím tắt cho nút đơn, giữ nguyên nhãn thao tác cặp | S, owner H08 |
| V6.10 | otis_profiles.py: snapshot_settings, ProfileStore.save | Draft được ghi/mapped mà không qua validator policy, lưu mode khác làm rơi rule đang inactive | Dùng validator chung trước lưu/áp dụng và giữ override đã lưu khi rule vắng mặt ở mode hiện hành | U4d policy/persistence, U4c |
| V6.04 | engine.py: analyze_asset/analyze_folder; workflows/events.py; desktop/otis_shell.py: ShellState.sync | Worker callback không biết cache/replay/đo mới; enumerator và scoring có thể chờ pause lệch nhau; shell ẩn thanh sau khi commit | Phát sample tại biên dữ liệu, clock chung loại đoạn cả pipeline dừng và giữ phase terminal hiển thị | U5, S, owner H04 |
| Bổ sung của owner sau G6 | models/installed.py: model_directory | EXE chạy trong dist hiện tìm model cạnh binary dù source checkout đã có model dùng chung | Nhận diện dist của checkout để dùng repo/models; giữ đường cạnh EXE cho handoff và ưu tiên override hiện có | Exact node non-Qt ở 06 |

Không nâng Qt/model/dependency, bật variant-v1, đổi các default/threshold ngoài mặc định COPY đã chốt, viết lại engine, đổi chiến lược cache, chạy campaign844 hoặc sửa lỗi V5 không liên quan. Cấm rewrite lịch sử/gu cũ khi chỉ đọc; giữ source bytes, quyết định tay, IDs và guards hiện có. B4 chỉ được sửa production face khi fixture đúng vẫn chứng minh lỗi mapping thuộc B4; không chỉnh thuật toán nhận diện để khớp fake.
