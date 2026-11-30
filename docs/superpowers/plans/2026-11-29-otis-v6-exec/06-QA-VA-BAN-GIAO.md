# G0/G6 — QA tối thiểu và bàn giao GUI cho owner, Revision 4

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

## 1. Phân công đã chốt

Owner kiểm GUI thủ công 100%: tree/click/focus/Space/Del, switch, layout, font/contrast, popup, scaling 100%/125%, progress rendering và luồng tương tác trên EXE. AI không chạy visual tests/screenshot/native E2E.

AI kiểm cú pháp/diff, dữ liệu có rủi ro, đúng7 FAIL cũ và build/provenance. Qt cho phép đúng6 ca duy nhất: Q1/B1 một ca, Q2/B2 một ca, Q3/B3 bốn params. Những fixture này được tạo QApplication/QWidget và gửi event mô phỏng ở chế độ headless để kiểm identity/concurrency/quyết định đã lưu. Đây là ngoại lệ rõ cho kiểm dữ liệu; mọi GUI acceptance vẫn do owner. Con số6 là số ca duy nhất, không phải số lượt chạy; baseline/green/retry theo mục5.

Manifest mục2 là danh sách RUN_REQUIRED ban đầu và là nguồn duy nhất cho mọi lượt QA. Tên test khác trong01–05 là REFERENCE_ONLY; không suy thành chạy toàn file/suite.

**Gate bổ sung duy nhất:** chỉ exact non-Qt node khi diff V6 thật sự chạm contract dữ liệu chưa được manifest phủ. Ghi requirement, symbol thay đổi, gap, assertion, exact node và deadline vào manifest/checkpoint trước chạy; ưu tiên node/fixture hiện có, không chạy coverage trùng. Không thêm Qt case/params, không GUI acceptance tự động, không full suite. Nếu thiếu bằng chứng mà gate này không giải quyết được, ghi BLOCKED cho phần liên quan và tiếp tục task độc lập.

**Nguồn quy tắc:** mọi task/brief/prompt dẫn chiếu mục này; không tự đặt deadline hay ngân sách retry khác. Các mặc định của skill không mở rộng phạm vi QA.

## 2. Manifest chạy bắt buộc

Mỗi dòng là một run profile, không phải một lệnh cho từng assertion. Q3 chạy đủ4 params trong một lượt180s; khi cô lập một param dùng60s. Node mới có nhãn NEW; không giả vờ chúng đã tồn tại.

Deadline đo từ lúc khởi chạy child, gồm collection, setup, thân test và teardown đến khi child thoát. Unit/integration không Qt và S dùng30s/run; Qt đơn60s; Q3 đủ4 params180s; build600s. Sau deadline, cleanup được tối đa15s riêng; tổng thời gian bị chặn bởi deadline +15s. Không tự tăng deadline hoặc đổi tên/chia nhóm để né giới hạn retry của cùng issue.

| Profile | Exact nodes / phạm vi | Deadline |
|---|---|---:|
| U0 | NEW tests/v6/test_qa_runner.py::test_deadline_stops_owned_tree_only; probe root + grandchild và process đối chứng, có cleanup finally | 30s |
| Q1 | tests/ui/test_review_evidence_rc2.py::test_preloaded_tags_keep_their_rows_and_count_edits_once; mở rộng source/proxy/selected-zero assertions trong node | 60s |
| Q2 | tests/ui/test_settings_concurrent_relink.py::test_settings_cannot_replace_evidence_after_other_window_relinks | 60s |
| Q3 | tests/ui/test_033_representative_source.py::test_unavailable_source_cannot_replace_previous_keep_lock; 4 params pair/stale/unreadable/history_mismatch | 180s cho đủ4 params; 60s nếu chạy riêng một param |
| U2 | tests/unit/test_merge_pair_review.py::test_merge_sources_go_to_review_as_a_pair; NEW cùng file ::test_v6_merge_entries_include_pending_and_stale_without_duplicates; tests/integration/test_undo_redo_persistence.py::test_restart_undo_redo_and_photo_integrity và ::test_batch_conflict_rolls_back_and_leaves_revision_unchanged | 30s |
| U3 | tests/integration/test_session_snapshot_relink.py::test_relink_restores_existing_relative_files_without_overwriting và ::test_relink_rejects_changed_companion_with_same_size_and_mtime; tests/integration/test_verified_copy_atomic.py::test_verified_copy_keeps_originals_byte_identical và ::test_source_changed_after_plan_blocks_before_any_write; NEW cùng file ::test_v6_legacy_move_setting_creates_copy_plan_without_source_mutation | 30s |
| U4c | tests/integration/test_settings_sqlite_transaction.py::test_save_reload_and_stale_settings_revision; tests/integration/test_reclassification_snapshot_persistence.py::test_revision_conflict_rolls_back_earlier_evidence_and_run_settings | 30s |
| U4d | NEW tests/unit/test_v6_settings_effect.py: các field/rule đang ACTIVE của bảng 04, parameterized theo consumer family, dùng raw evidence/fixture có sẵn; chỉ một witness có ý nghĩa mỗi knob, không nhân chéo toàn bộ mode/rule/input | 30s mỗi consumer family nếu cần tách để nằm trong deadline |
| U4e | tests/unit/test_p0_cropped_landmarks.py::test_each_located_face_measured_on_its_crop_and_mapped_back (B4) | 30s |
| U5 | NEW tests/unit/test_v6_progress.py: fake-clock cases quy định ở mục 4; thêm tests/unit/test_group_progress.py::test_percent_and_label_by_stage nếu API cũ đổi | 30s |
| S | ast.parse các Python file vừa sửa; git diff --check. Không import app, không tạo QApplication; tập file lấy từ diff, không compile cả repo | 30s cho cả parse và diff trong một lượt có supervisor |

Gate U4d bổ sung khi self-review R4: V6.10, `validate_decision_policy` và `ProfileStore.save` có thể khóa gu policy 0 đã lưu EDGE_INTRUDER=reject từ UI V5. Node `tests/unit/test_v6_settings_effect.py::test_legacy_edge_action_survives_save_with_existing_safety_guard`, 30s, chứng minh đọc/lưu qua thao tác sửa knob khác giữ payload cũ và consumer giữ guard an toàn.

Gate sau bàn giao theo yêu cầu owner, cấu trúc dist và handoff. `models.installed.model_directory` cần phân biệt EXE ở dist của source checkout với handoff portable. Exact non-Qt `tests/unit/test_installed_models.py::test_frozen_build_uses_repository_models_only_for_checkout_dist`, 30s. Assert dist dùng repo/models dù cạnh EXE có thư mục trùng, handoff dùng models đi kèm kể cả khi đặt dưới dist, và override vẫn thắng.

Gate H07 sau bàn giao. V6.07 đổi nội dung chung của popup, toast và trạng thái khi chọn thông báo lỗi qua `background_tasks.notification_text`. Exact non-Qt `tests/unit/test_v6_notification_text.py::test_notification_text_is_readable_for_popup_toast_and_failed_action`, 30s. Assert số tệp/tên đích cho COPY thành công, hướng Khôi phục cho COPY dang dở, và câu tiếng Việt đúng tác vụ cho phân tích/lọc lại. Bố cục dùng S, H07 owner.

Gate H04 sau bàn giao theo yêu cầu owner. `tests/unit/test_v6_progress.py::test_scan_reports_exact_total_while_scoring_is_still_in_progress`, 30s, non-Qt. Dùng scanner batch nhỏ và đồng hồ giả để chứng minh tổng canonical đến trước khi chấm hết, cả khi còn nhiều batch hơn giới hạn cũ; giữ đếm và tốc độ đo, ETA có căn cứ khi loại xử lý đã biết.

Gate H04 bổ sung theo owner: chỉ thao tác Phân tích mới có thể hiển thị ước tính ghi rõ `khoảng` khi loại xử lý còn lại chưa xác minh. Cần tổng canonical và khoảng thời gian dương giữa ít nhất 3 mẫu VALID của chính lượt. `tests/unit/test_v6_progress.py::test_fresh_analysis_forecast_uses_observed_throughput_after_confirmed_total`, 30s, non-Qt. Assert hỗn hợp đo mới/cache, không giả origin, fallback tắt cho retry, giữ nguyên tốc độ và kết thúc ETA khi xong chấm.

Gate H07 cho nút xóa theo bổ sung của owner. `TaskManager.delete_notification/delete_all_notifications/mark_read` tác động bản ghi SQLite và ID có thể tái sử dụng sau xóa. Exact non-Qt `tests/unit/test_v6_notification_text.py::test_delete_notifications_only_changes_the_notification_history`, 30s. Assert xóa một ID, xóa cả lịch sử, cập nhật unread, bản ghi cũ không tác động ID tái sử dụng, rollback khi lỗi và bảng ngoài thông báo giữ dữ liệu.

U4d không cho phép tạo fake engine hoặc tự gán nhãn mong muốn. Tái dùng raw evidence/fixture và consumer thật, không QApplication/model download/ảnh thật; bảng04 là dữ liệu parametrization. Nếu knob inactive ở mode hiện tại, kiểm policy/descriptor và UI wiring bằng diff; owner H10 kiểm disabled/explanation. Nếu exact node non-Qt hiện có chứng minh cùng consumer/giá trị, ghi node đó thay ca NEW; không chạy cả hai.

Không đặt quota cứng về tổng số pytest cases: test parameterized nhỏ có thể nhiều case nhưng rẻ. Giới hạn chi phí bằng phạm vi, thời gian và số lượt; không cắt assertion bảo vệ dữ liệu để giảm số đếm.

## 3. Launcher G0 — chỉ phần cần dùng

tools/qa_v6.py tái dùng qa_v5.run_child/pytest_child. Không sửa qa_v5 campaign, không fake manifest 844, không tạo framework QA mới.

- Root: %USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\<campaign-id>\runs\<run-id>; không reuse/overwrite run name.
- Hai subcommands: pytest và run. Cùng --campaign/--name/--timeout; phần sau -- là argv array. run chạy subprocess argv trực tiếp; không shell=True.
- Validate campaign nằm trong QA root, path không reparse/symlink thoát scope. Chỉ tạo profile/temp/log trong run.
- Child env giữ bootstrap V5: PYTHONPATH=src rồi repo; PYTHONUTF8/PYTHONFAULTHANDLER; bỏ OTIS_/PYTEST_ cũ và PYTHONHOME; LOCALAPPDATA/APPDATA/TEMP/TMP riêng, USERPROFILE không đổi.
- Unit/Qt dùng empty-models và fixture hợp lệ như runner V5; QT_QPA_PLATFORM=offscreen. Không dùng unit bypass cho build.
- stdout/stderr xuống file; faulthandler trước deadline; một receipt chứa argv, actual exit/status, owned PID+create_time, remaining_owned_pids, source commit/diff identity.
- Supervisor độc lập với thời hạn chờ terminal. Start-Process detached chỉ là transport; run_child thi hành hard timeout.
- Build dùng cùng deadline với env build phù hợp toolchain; không ép empty models/offscreen unit vào provenance build thật.

U0 viết trước adapter; chạy qua run_child V5 có outer deadline30s. Probe tự tạo process đối chứng và tự dọn nó; chỉ kill tree thuộc probe. Không dùng process owner làm đối chứng.

CLI sau G0, ví dụ Q1:

~~~powershell
$OtisPy = (Resolve-Path .\.venv-build\Scripts\python.exe).Path
$OtisQa = '%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\<campaign-id>'
& $OtisPy tools\qa_v6.py pytest --campaign $OtisQa --name q1-green --timeout 60 -- tests/ui/test_review_evidence_rc2.py::test_preloaded_tags_keep_their_rows_and_count_edits_once --tb=short
~~~

Expected: actual pytest exit0, node PASS, remaining_owned_pids=[], receipt status PASS. pytest_child vốn dùng -q; không thêm verbose hoặc in log đầy đủ vào context.

## 4. Các assertions mới cần chốt

- U2: ít nhất hai pending pairs, một plan có regions và một entry stale; dedup pair đã nằm trong plan; count=list length; IDs không đổi theo filter; state đúng; không tự tạo assignment.
- U3 NEW: input settings MOVE cũ đi qua transfer_mode_for_new_job thật và builder/service hiện có để tạo COPY plan/job, thực hiện trên fixture nhỏ; nguồn byte-identical, đích đúng, journal MOVE cũ nguyên vẹn. Không chỉ assert helper trả chuỗi COPY; không tạo QWidget hoặc thao tác dialog.
- U4d: UI descriptor→validation→persist/snapshot→consumer thật; giá trị dưới/trên threshold cho field đổi classification, bool/enum tác động đúng mode; errors/rollback giữ dữ liệu. Range/enum/expected semantics lấy đúng bảng04 và rule contract, không hardcode mới vào engine.
- U5: n=0/1/19/20/21; completions1..20 rồi22 cho cửa sổ20 với boundary1 => rate20/21; 4 jobs cùng active start0/end2 => rate2 ảnh/s, không dùng tổng worker-seconds8; duplicate asset không thêm; invalidation bỏ sample và cập nhật boundary; technical/source không tăng success; pause chỉ bỏ thời gian pipeline thực sự paused.
- U5: cache/unknown/mixed chưa suy được ETA => --; cold valid remaining10/rate2 =>5s; chưa biết total =>--. total0 không chia0; stage save lỗi <100, commit success mới100.

## 5. RED/GREEN và chống chạy lặp

7 FAIL cũ: baseline exact node một lần trước sửa; green đúng node sau sửa. JUnit V5 chỉ định vị, không thay run mới. Nếu baseline đã PASS, ghi khác biệt và kiểm assertion/fixture, không tự làm test fail giả.

Bug dữ liệu mới: một witness RED tối thiểu → sửa → GREEN + dependency trong manifest. UI thuần: S + diff, owner GUI. Không bắt từng widget viết test, không reset code chỉ vì thiếu RED của phần owner kiểm.

Một green của nhóm đủ dùng cho commit/task-done/checkpoint nếu footprint chưa đổi. task-done của skill không được rerun toàn bộ; ghi ledger trực tiếp với receipt thật. Khi task sau đổi consumer đã kiểm, chỉ rerun profile bị ảnh hưởng; không gắn receipt cũ vào commit mới giả.

**Ngân sách chung cho cùng issue, xuyên task/final review và lần tiếp tục phiên:**
- Một lượt tái hiện ban đầu; chỉ kiểm lại sau giả thuyết/patch cụ thể và chạy phần nghi vấn cô lập.
- Tối đa hai lượt thử tiếp theo, mỗi lượt gắn một giả thuyết/patch cụ thể và một lần kiểm cô lập. Lượt retry chỉ để chẩn đoán cũng tính vào hai lượt này; không có ngân sách chẩn đoán riêng. Hai lượt đều không giải quyết issue thì BLOCKED.
- Nếu cùng issue có hai lượt TIMEOUT, BLOCKED ngay dù chưa dùng hết hai phương án. TIMEOUT của lượt tái hiện cũng tính; không reset bộ đếm khi đổi task/run name.
- Dừng ở điều kiện đến trước. PASS kết thúc xử lý issue; chỉ chạy lại regression khi code/dependency liên quan thực sự đổi. Không lặp chỉ để tạo thêm evidence.

Khi TIMEOUT: lưu log/traceback/PID; dừng đúng owned process tree theo PID+create_time, cleanup tối đa15s và kiểm remaining_owned_pids. Status vẫn TIMEOUT, kể cả đã cleanup xong. Nếu còn owned PID sau15s, ghi CLEANUP_BLOCKED, không mở lượt QA phụ thuộc hoặc chạy lại cùng issue; chỉ tiếp tục việc độc lập không bị ảnh hưởng. Không kill theo tên app/python, không dừng OTIS của owner, không forced-exit để PASS.

Không polling liên tục; đọc summary khi kết thúc hoặc output mới cần chẩn đoán. Không reread log không đổi.

## 6. Review cuối với targeted regression

Không chạy full suite ở bất kỳ giai đoạn nào của plan này; không generic/native E2E journey cuối. Một self-review toàn diff và tái dùng receipts đúng footprint. Coverage gap chỉ qua gate exact non-Qt tại mục1; không có ngoại lệ full suite.

Critical/Important liên quan V6 dùng cùng ngân sách issue ở mục5, không được cấp thêm lượt vì đã đến final review. Minor ghi deferred; lỗi ngoài V6 ghi issue và không mở rộng sửa. Không gọi subagent cuối, không tự cài dependency mới, không giảm assertion để làm test xanh.

## 7. Build và trạng thái bàn giao

Freeze source, commit/push v6/update; build bằng build.cmd/tools/package_windows.py hiện có, deadline600s. Kiểm actual exit, EXE/PE/hash, model manifest, layout/path portable và provenance. Không khẳng định relocation runtime đã được test khi chưa mở candidate. Tool build hiện ghi native_gui_smoke=NOT_RUN; giữ đúng trạng thái này, owner kiểm launch/runtime.

Một candidate, rebuild chỉ khi binary cần patch/build failure có nguyên nhân. Một folder OTIS_CULLING_V6_HANDOFF_<date>-<build-short> cạnh repo, cấu trúc README/REPORT/MANUAL_REVIEW/launcher/candidate/models/evidence/provenance/references như spec gốc. Repo vẫn là source duy nhất.

REPORT tách bốn cột: CODE / DATA_CHECKS / BUILD / UI_OWNER. Khi phần AI đạt: CODE_COMPLETE + DATA_CHECKS_PASS + BUILD_PASS + UI_PENDING_OWNER → READY_FOR_OWNER_UI_TEST. Có data FAIL/BLOCKED thì nêu đúng; không gọi toàn bộ V6 PASS.

Checkpoint không bị xóa. Nếu commit tài liệu sau build, giữ build_commit riêng và đối chiếu product digest; không rebuild chỉ vì sửa báo cáo.

## 8. Checklist owner — GUI 100%

| Mã | Owner kiểm trên candidate | Điều kiện đạt |
|---|---|---|
| H01 / V6.01 | This PC/ổ thật; single/double/Enter/nút; browse và search | Chỉ xác nhận mới điền nguồn; expand không tự phân tích; không pin |
| H02 / V6.02 | OFF mới/reopen; ON/OFF/focus/disabled, đổi tab/selection | Ẩn/hiện đủ lớp kết quả, giữ selection/filter, không chạy lại engine |
| H03 / V6.03 | Count/sort/tie/zero-selected, Giữ/Bỏ/Undo/Redo | Count/tab đúng, selection theo mã, zero chọn còn và báo empty |
| H04 / V6.04 | Scan nhỏ, chưa có tổng, pause/resume/cancel, save complete | N/T thật, % một chữ số, -- khi thiếu mẫu, phase đúng, 100 sau lưu |
| H05 / V6.05 | Hai nút; Enter, double-click clipboard, ngoài/Esc; valid/invalid relink, delete/cancel | Không click xuyên, giữ ID/quyết định, xóa chỉ lịch sử |
| H06 / V6.06 | Nhiều nhóm/pending/regions/stale; chọn từng dòng; Undo/Redo/reopen | Thumbnail/tên/state đủ, badge khớp, không trùng/assignment giả |
| H07 / V6.07 | Icon/badge/popup/title/time/read/path/điều hướng/restart | Hiển thị và dữ liệu thông báo đúng, đường dẫn đầy đủ truy xuất được |
| H08 / V6.08 | Space/Del tại gallery/large/compare, giữ phím, nhập liệu, focus keep-both | Đúng ảnh trái, không repeat/nhầm keep-both, không đổi khi save fail |
| H09 / V6.09 | Chữ/icon/khoảng cách/cắt nút/các trạng thái; Windows100/125 nếu hỗ trợ | Nhận diện OTIS, chữ rõ, mốc tương phản4.5:1, không che/cắt |
| H10 / V6.10 | Hai mục gu; nhập/lưu/mở lại/đổi gu/áp dụng; mode inactive | UI/lưu/engine thống nhất; giải thích control inactive, không mất manual/history |
| H12 / V6.12 | Settings cũ MOVE; preview/confirm COPY; copy vào đích thử; bell/restart | Chỉ COPY mới; source còn, đích đúng; job/journal/toast/bell đúng |

Owner ghi PASS/FAIL/NOT_TESTED và mô tả/screenshot khi có lỗi. Không có phản hồi không có nghĩa PASS. Owner GUI acceptance không chặn AI chuyển task hoặc bàn giao candidate.
