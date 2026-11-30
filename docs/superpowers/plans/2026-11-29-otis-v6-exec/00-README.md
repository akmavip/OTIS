# OTIS CULLING V6 Implementation Plan — Revision 4

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans, inline, một agent chính. Tuân Global Constraints và hợp đồng LEAN của owner bên dưới. Các bước dùng checkbox; không thực thi trước owner duyệt Revision 4.

**Goal:** Hoàn thành V6.01–V6.10 và V6.12 và xử lý 7 FAIL V5, giữ nguyên dữ liệu nguồn/quyết định/lịch sử, giao candidate để owner kiểm GUI thủ công 100%.
**Architecture:** Giữ Qt desktop và các authority hiện có: engine → scene/policy → catalog/review ledger → UI. Sửa tại biên trình bày/cấu hình; dùng lại index, transaction, source verification và watchdog.
**Tech Stack:** Windows, Python 3.12.10, PySide6 6.9.3, SQLite, pytest/pytest-qt, toolchain build V5; không nâng dependency/model.
**Spec:** [OTIS_UPDATE_V6_SPEC_2026-11-29.md](../../../OTIS_UPDATE_V6_SPEC_2026-11-29.md).
**Status:** AWAITING_OWNER_APPROVAL. Lượt review này chỉ sửa tài liệu.

## Global Constraints — hợp đồng owner ưu tiên hơn mặc định skill

- Repo duy nhất %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING; baseline d54b12126627f329a8e94d2aca94ff2b2d35b5af. Khi được duyệt dùng v6/update tại repo này. Không worktree/clone/repo khác.
- Một agent chính, tự review một lượt cuối. Không mặc định subagent implementer/reviewer, kể cả final reviewer; không ghi sai rằng công cụ subagent không tồn tại.
- Owner nghiệm thu GUI thủ công100%: AI không chạy screenshot, visual regression, native GUI E2E, thao tác app bằng chuột/phím hoặc scaling. GUI có trạng thái UI_PENDING_OWNER. Ngoại lệ kỹ thuật duy nhất là các fixture Qt headless Q1/Q2/Q3 để kiểm dữ liệu theo06.
- Qt được phép đúng6 ca duy nhất: Q1/B1 một ca, Q2/B2 một ca, Q3/B3 bốn params. Fixture có thể tạo QApplication/QWidget và gửi event mô phỏng; chỉ kiểm identity/concurrency/quyết định đã lưu. Không thêm Qt case hoặc GUI acceptance tự động.
- Manifest06 là nguồn duy nhất cho danh sách chạy, deadline, retry và gate bổ sung exact non-Qt node. Ghi bổ sung hợp lệ vào manifest/checkpoint trước chạy. Tên test khác là REFERENCE_ONLY; không suy ra quyền chạy cả file/suite.
- Không chạy full suite ở bất kỳ giai đoạn nào của plan này, kể cả cuối; không install lại môi trường sẵn có, không album844. Coverage gap xử lý bằng targeted non-Qt theo06; phần chưa thể kiểm chứng ghi BLOCKED, không mở rộng Qt/full suite.
- Không chạy lại cùng test chỉ để task-done, verification hoặc checkpoint có “fresh evidence”. Dùng receipt đã đọc của đúng thay đổi; code/dependency liên quan đổi thì mới chạy lại đúng phần đó.
- Deadline theo06: unit/integration không Qt và S30s/run; Qt đơn60s; Q3 đủ4 params180s; build600s. Deadline gồm collection/test/teardown; cleanup sau deadline tối đa15s. Cùng issue: hai TIMEOUT hoặc hai lượt thử lại không giải quyết issue → BLOCKED; một ngân sách chung xuyên task và final review.
- UI đơn giản không bắt buộc TDD tự động. Bug/logic dữ liệu có test tái hiện tối thiểu và targeted regression. Không làm test đang PASS thành FAIL giả, không xóa code để làm lại chỉ vì quy trình TDD mặc định.
- Giữ mặc định, fallback, các mode và cấu hình/history hiện có; không tự bật variant-v1. Không đổi mặc định burst_gap_s; người dùng chỉnh trong gu. Chỉ kiểm hiệu lực giá trị tùy chỉnh trong V6.10.
- Mở rộng file phải qua giới hạn trong 01; thay đổi semantic ngoài V6 không được tự làm. Không sửa SKILL.md để thay quy tắc.
- Sau nhóm đạt phần việc của AI: commit nhóm + normal push origin/v6/update, cập nhật một checkpoint, đi tiếp. Không force/main/merge/publish/xóa lịch sử.
- Chưa được duyệt triển khai: không tạo branch, sửa source/test/tool, chạy test/build hoặc commit/push trong lượt review plan.

### Binding với Superpowers

Dùng writing-plans để chuẩn hóa plan; executing-plans để làm tuần tự; systematic-debugging cho lỗi thật; verification-before-completion để kết luận đúng bằng chứng. Các giới hạn trên là chỉ đạo owner, không phải ngoại lệ AI tự xin.

00-README.md là master duy nhất. 01–06 là brief/phụ lục; không đưa từng file làm một plan độc lập. Mỗi task đọc Global Constraints + Interfaces + đúng brief của nó.

Checkpoint duy nhất: docs/V6_EXECUTION_PROGRESS.md. Không tạo ledger thứ hai và không xóa checkpoint khi finish. scripts/task-start và scripts/task-done chưa đọc được qua resource trong phiên review; kế hoạch không phụ thuộc chúng: đọc Task N/brief trực tiếp, ghi BASE/receipt/commit vào checkpoint. Không chế tạo completion receipt để làm helper tưởng đã chạy test.

TDD/full-suite, worktree baseline, final subagent và task-done rerun mặc định được thay bằng hợp đồng owner nêu trên. Không hỏi lại các lựa chọn đã chốt. Stop hiện tại do owner yêu cầu duyệt plan, không do thiếu helper.

## Review Focus

| Rủi ro | Chủ task | Bằng chứng phù hợp |
|---|---|---|
| Model index mất identity, selected tag về 0, count bị cộng lại | 3 | B1 + assertion source/proxy/selected-zero |
| Decision/merge ID hoặc revision mất khi Undo/Redo, relink, save fail | 3–5 | Q2/U2/U3/U4 trong QA manifest |
| Cài đặt lưu/áp dụng sai hoặc ảnh hưởng snapshot/quyết định đã lưu | 5 | U4c/U4d: giá trị hiệu lực, revision và rollback |
| Source đổi sau preview; cài đặt MOVE cũ tạo thao tác sai | 4 | U3 source/hash + giữ guard MOVE; owner H12 kiểm UI confirmation |
| Cache/pause/retry/parallel làm sai số đếm, rate hoặc 100% trước save | 6 | U5 fake-clock; owner H04 kiểm rendering |

## Kế hoạch đọc và phạm vi

[01 Impact Map](01-SOURCE-IMPACT-MAP.md) chốt symbol/conditional edits.
[02 UI và duyệt](02-UI-VA-DUYET.md), [03 History/COPY](03-LICH-SU-VA-COPY.md),
[04 Settings](04-CAI-DAT.md), [05 Progress](05-TIEN-DO.md)
mô tả hành vi. [06 QA](06-QA-VA-BAN-GIAO.md) chốt phép kiểm và bàn giao.
Không đọc lại toàn bộ V5. Tài liệu gốc cần đối chiếu nằm trong handoff -r2/references/docs.

### Task 1: G0 — Preflight và launcher bounded

**Files:** Create tools/qa_v6.py; Create tests/v6/test_qa_runner.py cho entrypoint mới, tái dùng helper/fixture hiện có; Read tools/qa_v5.py. Update checkpoint.
**Interfaces:**
- Consumes: qa_v5.run_child(argv, env, output_dir, timeout_s, heartbeat_s=10, *, receipt_name="receipt.json"); qa_v5.pytest_child(out, timeout, args).
- Produces: qa_v6.py pytest --campaign PATH --name NAME --timeout SECONDS -- NODE...; qa_v6.py run --campaign PATH --name NAME --timeout SECONDS -- COMMAND ARG...
- Run nhận argv thực, không đi qua shell string; pytest chỉ nhận exact nodes hoặc file mới được QA manifest cho phép. Receipt schema giữ status/exit_code/remaining_owned_pids/argv/source identity.

- [ ] Kiểm Git, tài liệu plan và môi trường sẵn có; tạo/chuyển v6/update theo tiến độ thật. Expected: không reset công việc khác, không branch mới ngoài v6/update.
- [ ] Viết adapter tối thiểu theo 06: run root/profile/temp riêng; tái dùng watchdog. Không gọi campaign init buộc 844, không sao chép framework.
- [ ] Chạy U0 qua supervisor ngoài đã có; Expected: timeout probe được nhận đúng, owned tree hết, process đối chứng sống; bản thân pytest exit 0.
- [ ] Commit/push nhóm + ghi Task 1: code_complete, BASE, receipt và commit. Không chạy lại U0 chỉ để ghi trạng thái.

### Task 2: G1 — Cây thư mục, switch, chuông, font

**Files:** Modify src/otis_culling/desktop/otis_shell.py, otis_actions.py, background_tasks.py, theme.py và app.py đúng symbol ở 01; switch_control.py mới chỉ nếu cần chia sẻ switch hiện có.
**Interfaces:**
- Consumes: MainWindow._select_active_source(path); set_show_filter_results(enabled); TaskManager notifications/read state.
- Produces: SourceTree.sourceSelected(QModelIndex) chỉ từ Enter/nút xác nhận; switch giữ isChecked/setChecked/toggled(bool); NotificationBell.activated(dict) giữ nguyên payload/ID.
- Không đổi schema catalog, inference, quyết định hoặc source scanner chỉ để sửa UI.

- [ ] Thực hiện G1.1/G1.2 trong 02; áp dụng root/action tree chốt tại đó.
- [ ] Chạy S (syntax của file sửa + git diff --check), review đúng vùng diff. Expected: parse thành công, không source mutation ngoài map.
- [ ] Ghi H01/H02/H07/H09 = UI_PENDING_OWNER; không chờ owner test để chuyển task.
- [ ] Commit/push nhóm và checkpoint. Expected: code_complete, UI chưa được gọi PASS.

### Task 3: G2 — Tag, merge list và Giữ/Bỏ

**Files:** Modify otis_shell.GalleryFilterControls, review_filters, photo_grid, desktop/merge_review, detail_dialog, large_review, detail_decision và app.py đúng vùng; sửa B1/B3 fixtures; tests mới chỉ QA manifest U2.
**Interfaces:**
- Consumes: ReviewFilterIndex.counts[category]; PhotoListModel; set_manual_choice(asset_id, keep)->int; pending_pair/manual_scopes.
- Produces: GalleryFilterControls.source_model là model item ổn định; proxy_model dùng sort/filter; source_index_for(key:str)->QModelIndex; proxy_row_for(key:str)->int.
- Produces: desktop.merge_review.merge_review_entries(records:Sequence[PhotoAnalysis], run_id:str)->list[dict]. Mỗi entry: entry_key tuple ổn định, asset_ids tuple, base_id str|None, state một trong SOURCE_SELECTED/REGIONS_SET/SOURCE_RECHECK. Button count và dialog dùng cùng list.
- active_groups giữ adapter tương thích cho caller cũ nếu còn; không đổi tuple contract ngầm. Không thay return/transaction contract set_manual_choice.

- [ ] Chạy Q1 và Q3 gốc một lần để xác nhận B1/B3; Expected: failure đúng assertion hoặc ghi kết quả thực tế khác, không suy từ JUnit cũ.
- [ ] Sửa theo 02; cặp pending không có assignment giả; Space/Del chỉ dispatch một quyết định vào API hiện có.
- [ ] Chạy Q1/Q3 sau sửa và U2; Expected: exact failures đã xử lý, source/proxy index đúng, entry không trùng, rollback/Undo giữ dữ liệu.
- [ ] Ghi H03/H06/H08 = UI_PENDING_OWNER, commit/push/checkpoint. Timeout dùng ngân sách 06, không mở thêm Qt suites.

### Task 4: G3 — History và COPY

**Files:** Modify desktop/history_dialog.py; app.py history/transfer UI; desktop/transfer_dialog.py; core/domain settings default COPY chỉ nếu đúng luồng; test B2. SessionCatalog.relink chỉ conditional theo 01.
**Interfaces:**
- Consumes: SessionCatalog.relink(run_id, *, jpg_root=None, raw_root=None)->SessionEntry; load_run_snapshot; TransferPlanDialog.preview_plan/confirm_copy.
- Produces: HistoryDialog.reopen_selected tái kiểm nguồn tại click, gọi relink rồi reload cùng run ID; relink_selected()->bool giữ hợp đồng.
- TransferPlanDialog tạo giao dịch mới trong luồng này chỉ COPY; backend MOVE/recovery guard cũ giữ nguyên, không rewrite old journal.
- Helper transfer_mode_for_new_job(stored_mode: str)->str trong desktop/transfer_dialog.py là biên normalize chung của preview/confirm và cài đặt; U3 NEW đi qua helper và plan/service thật, không QWidget.

- [ ] Chạy Q2 gốc, cập nhật fixture/luồng Mở để relink thật; Expected: kiểm được root đã đổi trước stale writer được thả.
- [ ] Làm G3.1/G3.2 trong 03; click ngoài không xuyên; cancel không mutate; legacy MOVE ở UI được chuẩn hóa sang COPY.
- [ ] Chạy Q2 sau sửa và U3; Expected: stale settings bị chặn, relink sai không cập nhật, COPY giữ hash nguồn.
- [ ] Ghi H05/H12 = UI_PENDING_OWNER; commit/push/checkpoint. Không tự launch GUI COPY để thêm evidence.

### Task 5: G4 — Hiệu lực cài đặt và fixture B4

**Files:** Modify domain/settings.py, desktop/profile_editor.py và app.py đúng symbol settings trong01; otis_profiles.py/consumer chỉ sửa khi V6.10 có bằng chứng wiring/validation sai. PARAMS/factory defaults là READ_ONLY. B4 fixture; tests U4c/U4d/U4e trong06.
**Interfaces:**
- Consumes: factory_snapshot/snapshot_settings và ProfileStore.snapshot/save hiện có; _commit_settings và evidence verification.
- Produces: giá trị do người dùng chỉnh đi đúng validation → lưu → snapshot hiệu lực → consumer; lỗi/cancel/stale revision giữ transaction và dữ liệu đã lưu.
- Giữ định dạng profile, mặc định/fallback và cách đọc gu/history hiện hành; không thêm marker, resolver hay migration mặc định.

- [ ] Hoàn tất trạng thái ACTIVE/LEGACY_MODE_ONLY/DERIVED/INACTIVE của mapping04; chỉ sửa knob không có hiệu lực hoặc validation thiếu, không tuning/default changes.
- [ ] Tái dùng hoặc bổ sung đúng witness U4d cho vùng thiếu coverage; Expected: giá trị tùy chỉnh tác động consumer thật, không mock sẵn disposition mong muốn.
- [ ] Chạy U4c/U4d/U4e theo06; B4 chính là U4e, baseline/green một lần, không chạy lượt B4 riêng. Expected: save/effective value khớp, stale/rollback bảo toàn, custom/manual/history còn nguyên.
- [ ] Q2 chỉ chạy lại nếu task này đổi đúng _commit_settings/evidence/relink guard; UI layout/profile label không kích hoạt Q2. Ghi H10 pending, commit/push/checkpoint.

### Task 6: G5 — Progress dữ liệu thật

**Files:** Modify desktop/progress_page.py, app.py progress/worker callbacks, workflows/stream_analysis.py, desktop/live_lanes.py, otis_shell.make_progress; events/cancel/engine chỉ conditional trong 01.
**Interfaces:**
- Consumes: canonical asset IDs, run/generation hiện có, raw_reused cho cache-origin và thời điểm worker thực sự làm/chờ.
- Produces: LiveProgressController.record_sample(asset_id:str, started_active_s:float, finished_active_s:float, outcome:str, origin:str)->None; set_total(total:int|None)->None.
- outcome = VALID/TECHNICAL/SOURCE_ERROR theo kết quả engine trước override tay; origin = INFERENCE/CACHE/UNKNOWN. Timestamp cùng monotonic active clock; success chỉ VALID, mỗi canonical ID một lần.
- Giữ phase/advance/group_advance/complete tương thích. UI đọc percent float, speed_per_second, eta_seconds; code set QProgressBar dùng một converter thống nhất.

- [ ] Implement contract window/count/pause/cache và phase theo 05; không sửa phép đo ảnh hay cache key.
- [ ] Chạy U5 với fake clock; Expected: window tối đa20, unique IDs, parallel dùng wall time, save failure <100, không dùng speed mặc định.
- [ ] S cho wiring UI; H04 = UI_PENDING_OWNER. Không chạy scan thật/benchmark để xem nhãn.
- [ ] Commit/push/checkpoint. Expected: logic verified trong U5; rendering chưa được gọi PASS.

### Task 7: G6 — Chốt code, build và bàn giao owner GUI

**Files:** Dùng build.cmd/tools/package_windows.py hiện có; output dist/candidate/handoff theo 06. Không thêm tính năng vào build system.
**Interfaces:**
- Consumes: receipts của các task, checkpoint, commit/digest, checklist H01–H10 và H12.
- Produces: candidate đúng build_commit + model hashes; REPORT tách CODE/DATA/BUILD/UI; MANUAL_REVIEW cho owner.

- [ ] Một self-review diff toàn nhánh theo Review Focus; rà change boundaries. Critical/Important liên quan V6 dùng ngân sách sửa/retry chung mục5 của06, không được thêm lượt riêng ở final review; Minor ghi deferred.
- [ ] Xác định receipts còn áp dụng qua diff dependency. Chỉ rerun test bị patch sau tác động; không chạy một “integration journey” lặp mọi nhóm.
- [ ] Build candidate một lần có deadline600s, kiểm exit/provenance/PE/model/hash và layout/path của gói portable; không native GUI smoke hoặc tuyên bố relocation runtime đã được test. Expected: BUILD_PASS nếu chứng cứ đủ, native_gui_smoke=NOT_RUN; owner mở candidate để kiểm runtime.
- [ ] Bàn giao một folder, checklist owner 11 mục, checkpoint cuối. Expected: READY_FOR_OWNER_UI_TEST khi code/data/build đạt; UI_PENDING_OWNER không biến thành PASS hoặc blocker giữ AI chạy thêm.

## Hoàn thành và tiếp nối

Mỗi task có hai trạng thái riêng: code_complete và verification (DATA_PASS / UI_PENDING_OWNER / BLOCKED...). “Task N: complete” chỉ dùng cho phần AI đã được giao và phải kèm GUI pending nếu có; không đồng nghĩa nghiệm thu sản phẩm.

Checkpoint giữ plan path/revision, BASE, commit range, exact command/receipt, kết quả và Ruling. Sau compaction đọc checkpoint + Git, không làm lại nhóm đã commit. Khi đổi thứ tự do blocker, ghi dependency/lý do.

Owner duyệt plan trước; owner GUI test sau candidate. Hai mốc này riêng biệt. Không chờ owner test GUI giữa các task.
