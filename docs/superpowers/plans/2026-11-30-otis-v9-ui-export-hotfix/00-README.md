# OTIS CULLING V9 UI & Export Hotfix — Implementation Plan

> **OWNER_APPROVED / READY_FOR_EXECUTION.** Contract: [00-START-HERE.md](../../../engineering-contract/00-START-HERE.md) v1.1 + AGENTS.md, 01/02/03/04/06/07; 05 là audit build. PLAN_CONTRACT_ACK=v1.1 (receipt lập plan tại PROGRESS.md). Owner đã duyệt ngày 30/11/2026; agent thực thi theo PROMPT-CODEX.md bằng superpowers:executing-plans inline, một agent, không subagent/worktree. D001–D016 áp dụng (chi tiết tại impact/QA); không lặp lại contract.
> Đọc cùng 01-SOURCE-IMPACT-MAP.md, QA-MANIFEST.md và PROGRESS.md (checkpoint duy nhất). Các quyết định kỹ thuật T01–T07 đã được owner chốt ngày 30/11/2026 22:07 (giờ VN); áp dụng riêng plan này, không tự promote thành Decision Registry.

**Goal:** cải thiện 8 điểm UI/UX và cho owner loại tạm ảnh có tag khỏi COPY Đạt, giữ nguyên kết quả AI và toàn bộ rule V9.
**Architecture:** giữ ProfileStore/saved policy làm nguồn Gu; lưu snapshot thông báo tại thời điểm commit; thêm lớp exclusion theo asset_id dùng chung gallery/toolbar/transfer dialog, không sửa disposition hay transaction engine.
**Tech stack:** Python 3.12.10 x64, PySide6, SQLite, PyInstaller hiện có. Không dependency/model mới.
**Spec:** 8 hạng mục và quy tắc tag do owner chốt 30/11/2026 21:50–21:54 (giờ VN), được ghi đầy đủ dưới đây; thay thế chỉ các yêu cầu UI/export tương ứng của kế hoạch cũ.
**Repo:** %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING. **Baseline quan sát:** v9/update, HEAD 5f5a81ed3c37ff4f94c0d94f08cff384f47acd6a, upstream origin/v9/update (tracking 0 ahead/0 behind), working tree sạch trước khi lập plan. Không fetch/reset bắt buộc; kiểm tra lại khi thực thi; không lấy historical hash làm lệnh reset.
**Build mode của plan thực thi:** DEV_CANDIDATE, một build mới sau khi owner duyệt và code/checks đạt. Giai đoạn lập plan NO_BUILD; owner đã yêu cầu commit/push riêng 5 file plan và giao agent tiếp theo thực thi, commit/push rồi build DEV; stage exact scope; không HANDOFF_PORTABLE.
**GUI/real-run:** owner 100% thao tác GUI, chạy lọc/COPY thực tế và hiệu năng; AI đọc logs/snapshot liên kết. **QA:** duy nhất QA-MANIFEST.md, static + 3 node non-Qt mới; không chạy Qt/GUI/full suite/album/benchmark.
**Known blockers:** packager DEV đã sửa 6b5f7b6, wrapper 5f5a81e; chưa có receipt actual build từ packager mới. Portable Python và site-packages tồn tại; venv launcher từng lỗi 103 (receipt process-hardening), cần check khi thực thi; không reinstall. Chưa xác nhận owner run mới/GUI. T01–T07 đã được owner duyệt; executor ghi nhận approval trong G0.

## Scope owner đã chốt

| ID | Acceptance |
|---|---|
| U01 | Mở app mặc định Lọc theo gu · OTIS mặc định · Ít duyệt; không sửa tham số 3 mode hay Gu cá nhân. |
| U02 | Tăng khoảng cách riêng ba tab Đạt/Duyệt/Lỗi; không đổi nhóm nút khác, số lượng gốc giữ nguyên. |
| U03 | Đang hiện = cấu hình thực sự sinh kết quả đang xem; Chờ lọc lại = cấu hình dự kiến nếu khác; cập nhật sau thành công, giữ kết quả cũ nếu hủy/lỗi; trước phân tích hiển thị Gu chuẩn bị. |
| U04 | Chuông thông báo Phân tích/Lọc lại thành công có Gu/mode và Đạt/Duyệt/Lỗi tại thời điểm hoàn thành; giữ tiêu đề, nội dung, giờ, đọc/chưa đọc, thao tác và thông báo COPY cũ. |
| U05 | Double-click mở đúng phiên giống nút Mở/Enter; ẩn nút Xóa trong lịch sử; không xóa dữ liệu. |
| U06 | Cây This PC tự xổ vài cấp, ưu tiên đường dẫn nguồn gần nhất nếu có; không auto scan/chọn nguồn. |
| U07 | Ẩn thư mục basename bắt đầu dấu chấm ở mọi cấp của cây; không xóa/đổi tên/chặn đường dẫn nguồn được nhập trực tiếp. |
| U08 | Checkbox cuối dòng tag: tất cả mặc định tích; bỏ tích ẩn khỏi lưới và tập COPY Đạt, tích lại khôi phục; bộ lọc xem từng tag độc lập; reset khi mở phiên khác hoặc lọc lại thành công. |

U08 contract đã chốt: Đạt 466 (gốc), tắt Mờ/rung 3 ảnh => COPY 463 logical assets. Nhiều tag giao nhau trừ một lần theo asset_id; không sửa decision/override/revision, không chuyển sang Lỗi, không ghi cache/Gu/ledger. Preview/list/count/confirm cùng tập ID. COPY RAW+JPG theo family đầy đủ, giữ SHA-256, journal/recovery, stale/source/technical/manual/merge protection. Không ép output 25–30%; số 466/3 là fixture minh họa, không phải log thực.

**Out of scope / hard negatives:** culling/engine/scene/set/delivery recipe, model/cache/fresh namespace, ngưỡng/versions, manual/undo/redo, source pairing, transfer engine/preflight/journal/move/recovery, setting output template, root EXE, candidate cũ, contract chung, historical plan receipts. Không tự sửa code ngoài impact map. Historical V9 Phase 1 cấm tắt tag để auto-reject; U08 chỉ export mask, không mâu thuẫn. Phase 2 từng không đổi app startup mode; U01 là owner instruction mới, chỉ thay UI default. D006: AI chỉ ghi plan/source/fixture cô lập, không mutate AppData thật; migration chỉ do app owner chạy khi mở EXE, có tương thích dữ liệu cũ.

## Các quyết định kỹ thuật T01–T07 — owner đã duyệt

| ID | Đề xuất / lý do / rollback |
|---|---|
| T01 | Opt-in UI default migration trong ProfileStore (keyword mới, giữ mặc định API hiện tại). App ProfileController bật opt-in và giữ migrate_v7_default=False; new factory selection = less_review, existing FACTORY+automatic -> less_review một lần bằng marker otis_v9_ui_default_less_review_v1, atomic. Giữ custom, cautious, standard, already less_review; legacy custom migration giữ mode hiện tại. Sau marker owner chọn automatic vẫn được lưu qua set_default. Không đổi factory_snapshot() default nội bộ hay delete() semantics. Không sửa DB thật từ AI; rollback UI source không xóa marker/DB; owner có thể chọn lại default. |
| T02 | Tách nhãn ngang Đang hiện/Chờ lọc lại (giữ button xem chi tiết snapshot). Compare full policy snapshot, kể cả cùng tên/mode nhưng params/rules/version khác. Legacy thiếu snapshot: hiển thị phiên cũ/không xác định, không đoán mode. Trước khi có kết quả hiển thị Gu chuẩn bị; trong lúc chạy bám run_settings frozen; sau commit success cập nhật, failure/cancel không giả nhận thành công. |
| T03 | Notification result_json nullable, additive migration idempotent; snapshot tên/mode/version và total/keep/review/reject từ entry + saved policy ngay sau commit. Không backfill theo run_id (refilter dùng lại run_id), thông báo cũ giữ nguyên. Lỗi snapshot/write không đảo kết quả đã commit; dùng notification warning/fallback cũ. Chỉ thêm các dòng popup, toast text/activation/delete/unread/COPY giữ nguyên. |
| T04 | Giãn cách cụm tab ~8px, padding ngang ~10px, không sửa style global; lịch sử giữ Mở/Enter, double-click gọi reopen_selected, không gọi copy_selected_path; bỏ nút Xóa UI và wiring tham chiếu, giữ các hàm quản lý lịch sử không tự gọi. |
| T05 | Dùng proxy QSortFilterProxyModel chuyên biệt vì QFileSystemModel với AllDirs có thể bỏ qua name filters, lọc chính xác basename.startswith(".") và mapToSource tại SourceTree/handler. Mở drive hệ thống%USERPROFILE% hoặc ancestors của nguồn gần nhất có sẵn bằng directoryLoaded/queued callback giới hạn ~3–4 cấp fallback; không expandAll, không scan mọi drive hoặc network; không auto chọn nguồn. Nếu nguồn gần nhất không có/ẩn/không truy cập được, fallback đường dẫn home hợp lệ. |
| T06 | Checkbox exclusion chỉ trong tab Đạt, cả quick-tag và dòng reason/tag hợp lệ trong dropdown nếu có count; Review/Lỗi giữ bộ lọc và COPY cũ. Mọi ảnh/heading không checkbox; count tag lấy từ tập Đạt gốc (không co theo mask để còn bật lại); key ổn định và dùng đúng membership mà count đang dùng. Toggle checkbox không tự đổi positive filter; click label vẫn xem tag. Có Đặt lại; mask giữ khi đổi tab/Gu chờ/manual review trong cùng run, reset ở new preview/new analysis, reopen khác run hoặc refilter/explicit apply thành công. Reopen cùng run không cần reset (đề xuất giữ nếu cùng snapshot, nếu reload snapshot khác reset). Không lưu mask qua restart. |
| T07 | Khi mở COPY với mask active, freeze excluded_keys + expected KEEP IDs. Dialog danh sách/preview/confirm lấy cùng phép chọn trên saved records qua existing records_provider và kiểm tra lại set ID đúng tập lúc mở; nếu đổi phiên/source/tag/outcome làm tập khác, invalidate plan và yêu cầu mở lại, không âm thầm copy thêm/bớt. Giữ bind_decisions/revision/fingerprint/confirmation/recovery nguyên vẹn; REJECT không áp mask, không giảm stale gate hiện có kể cả ảnh stale đã ẩn. Manual KEEP/merge không bị đổi quyết định; exclusion là owner chọn không xuất, không tự thêm ảnh ẩn để đủ cặp logical assets khác; nếu preflight hiện có chặn, tôn trọng blocker. JPG+RAW của một asset không bao giờ tách. |

T05 implementation ưu tiên một proxy có mapping rõ và không thay semantics selection, không dùng glob không kiểm chứng. T06/T07 là giải pháp hẹp đã chốt thay vì reclassify ảnh (vi phạm U08/D012) hoặc dùng visible gallery indices (positive tag navigation sẽ vô tình cắt COPY). T01 tránh đổi factory_snapshot toàn hệ thống. Các quyết định này ghi trong feature plan, không sửa permanent D IDs.

## Review focus / hard negatives

1. Factory existing Automatic -> Ít duyệt đúng một lần, custom/legacy snapshots giữ nguyên, owner chọn lại Automatic không bị migration reset (Task A1).
2. Đổi Gu chờ khi đang xem snapshot cũ/đang chạy; lọc thất bại/cancel không đổi nhãn đang hiện (owner A2).
3. Hai thông báo cùng run_id qua hai lần refilter không bị ghi đè số liệu; DB cũ và COPY event vẫn đọc được (Task B).
4. Tag chồng lấp, tag navigation, manual KEEP, all-hidden, target REJECT, same run thay đổi sau khi mở COPY (Task C).
5. Dot folder, async model load, missing source/relink; không trigger scan, không thay đổi source (owner A3).

## G0 — Preflight (execution, chưa chạy)

- [ ] Đọc AGENTS và contract theo thứ tự; plan/map/manifest/checkpoint; xác nhận owner duyệt T01–T07, ghi ACK/branch/HEAD/upstream/working status, quyền commit/push.
- [ ] Kiểm tra actual source call paths ở map, read-only model layout/packager/build.cmd, pinned environment qua QA-MANIFEST; snapshot metadata/hash root EXE và danh sách candidate trước build. Không sửa owner files. Nếu baseline drift, ghi exact impact, stop overlap; không reset.
- [ ] Ghi data/cache/log paths và run protocol dự kiến (không đọc ảnh, không mở/ghi AppData); nếu contract chưa đủ PREFLIGHT_BLOCKED.

## G1 — Impact lock

- [ ] Áp map/07 matrix; lock allowed files + exact symbols; ghi conditional evidence trước edit. Giữ toàn bộ V9 A/B, Phase 2 và shared models. Legacy snapshot/mask/notification compatibility như T01–T07. Không mở rộng theo lỗi không liên quan.

## G2 — Implement sequentially (chỉ sau owner duyệt)

### Task A1 — Default UI profile (U01)
- [ ] Viết node test_default_ui_profile_migration_once_and_preserves_snapshots (QA manifest) dùng SQLite fixture; RED nếu chưa có opt-in, không chạy legacy full tests.
- [ ] Sửa ProfileStore.__init__ keyword-only ui_less_review_default: bool=False và ProfileController.__init__ opt-in như T01. Không đổi API mặc định cho callers cũ; marker atomic với row; giữ custom migration, stored delivery options, snapshots, factory_snapshot và policy versions. Chạy GREEN theo manifest. Ghi receipt.

### Task A2 — Tab spacing + active/pending labels (U02/U03)
- [ ] Sửa riêng compact toolbar spacing; ProfileController.update_status/show_history/refresh/select hiển thị theo T02, bổ sung explicit clear/capture methods (đề xuất clear_active_policy(), set_active_policy(settings)) dùng saved snapshot, không lấy mutable selectors làm active. Không bỏ nút xem snapshot.
- [ ] Nối app: start analysis/retry dùng frozen run_settings; _apply_history_snapshot dùng saved settings; analysis completion sau persist; refilter_saved_run sau _commit_settings success; profile editor apply sau transaction; clear khi source mới/return. Nếu failure/cancel giữ snapshot cũ khi vẫn hiện kết quả cũ, nếu không có ảnh không giả label. Không đổi flow/cache/decision logic. Static call-path inspection + owner checklist.

### Task A3 — History and tree (U05/U06/U07)
- [ ] HistoryDialog: double-click mở đúng item qua reopen_selected, bỏ forget_button UI và _update_actions reference; giữ relink/Mở/Enter/selection guard và forget_selected/copy_selected_path helpers (không gọi từ double-click). Nếu muốn Ctrl+C path, giữ nguyên hành vi hiện có, không thêm shortcut ngoài scope.
- [ ] SourceTree/make_sidebar: dot folder proxy, map source QModelIndex trước mọi filePath/isDir/_tree_clicked; root This PC, drive selection unchanged; bounded expansion async theo T05; cancel callbacks khi đóng/owner collapse, không tự scan. Static + owner checks. Commit nhóm A sau targeted A1 và static A2/A3; chỉ exact paths.

### Task B — Notification snapshot (U04)
- [ ] Viết node test_notification_snapshot_migration_and_same_run_history (fixture old schema, 2 events cùng run_id, COPY/legacy/unknown fallback).
- [ ] Thêm storage/notification_snapshot.py (pure sqlite/JSON helper, không Qt): ensure_notification_schema(connection), insert_notification(connection,event)->int, read_notifications(connection,limit)->list[dict], result_snapshot(entry,settings)->dict và snapshot_lines(event)->tuple[str,...]. Reuse atomic_write ownership, nullable result_json; preserve fields/read/delete semantics. TaskManager.__init__/notify/notifications delegate only SQL/schema; _add_notice thêm riêng mode/count lines, notification_text không đổi.
- [ ] app analysis success entry và refilter after successful persisted commit capture exact result; refilter lấy catalog entry mới, snapshot saved policy; metadata failure fallback không làm fail committed run. Không lấy counts từ gallery exclusions, không ghi per-image logs. GREEN + static, commit B.

### Task C — Tag exclusion and exact export (U08)
- [ ] Viết node test_tag_exclusion_export_exact_ids_and_revalidation (QA manifest); RED, dữ liệu synthetic, không Qt.
- [ ] review_filters.py: tách xây IndexedPhoto thành indexed_photo(record)->IndexedPhoto dùng chung ReviewFilterIndex.update (giữ nguyên keys/count semantics). Thêm eligible_keep_ids(index, excluded_keys)->frozenset[str]; pure select_export_records(records, *, keep:bool, excluded_keys=frozenset(), expected_keep_ids=None)->list, dùng cùng indexed membership; raise ValueError khi mask active mismatch; keep/reject disposition gốc, không thay decision. Tests pin union/dedup/alias/empty/mismatch.
- [ ] PhotoListModel: UI-memory excluded_keep_keys; set_excluded_keep_keys(keys) update _apply_filter; _accept thêm exclude cho KEEP, positive filter independent; reset riêng mask trong lifecycle như T06. Dùng index sẵn có, không scan/inference từng pixel, không thay album ordering; nếu active_filter ALL chỉ ảnh KEEP chịu exclusion, context không kéo ảnh ẩn quay lại; strict V9 path only.
- [ ] GalleryFilterControls/TagFilterProxy/make_toolbar: right-side checkbox for valid rows + quick tags, separate hit target from single-tag view, keyboard accessibility, maintain base counts/checked state even zero, reset action; no new global UI style. When tab not KEEP, hide/disable exclusion widgets and preserve mask. Checkbox click update model/count, no persistent writes; no checkbox events while running/history loading if controls incomplete.
- [ ] GalleryActions._refresh_outcomes/_refresh_gates/can_transfer: effective KEEP count via same index selector, stale guards unchanged; keep base counters app._refresh_counters unchanged, refresh toolbar after mask/manual changes. Main window open_transfer captures immutable scope only when mask active, passes full records + frozen keys/IDs to TransferPlanDialog; _current_transfer_records remains full validated catalog snapshot.
- [ ] TransferPlanDialog.__init__ add optional keep_excluded_keys, expected_keep_ids defaults no mask. _target_changed/_listed_records and _selection share selection helper; _selection uses full current catalog records (not grid.visible), target REJECT unchanged; mismatch invalidates plan; _decision_matches existing bind_decisions/revisions and source guard unchanged. No changes to transfer engine. Confirm COPY shown count = same logical IDs, file count may be higher for family.
- [ ] Hook mask clear on new source/analysis/other-run history and after successful refilter or explicit apply (not cancel/fail); owner manual changes use index update without overwriting mask. GREEN + static caller audit; commit C.

## G3 — Verify lean

- [ ] Only QA-MANIFEST.md. Static AST/diff for changed files; one final scoped self-review incl. protected core, settings/snapshot, stale/manual/family and count/transfer consistency. Reuse valid per-group checks; no rerun just for docs. Record separate statuses.
- [ ] If failure: D014 initial witness + max two meaningful attempts; two timeouts/unresolved -> BLOCKED; do not run legacy Qt tests. Stage exact code/test/plan paths only if authorized, commit before build; confirm clean tracked source. Normal push exact scope to origin/v9/update, no unrelated add. Record commit.

## G4 — DEV candidate

- [ ] Follow QA manifest and 03 contract; one requested new build via build.cmd with pinned env. Freeze commit; no model copy/junction/override hack; actual archive resolver + model hash checks. Verify build report/exe/hash/PE, root EXE and old candidate preservation. Build blocked if tool/inputs/layout incompatible. No GUI launch. Docs-only checkpoint commit after build if authorized; no rebuild for docs.

## G5 — Owner test / log diagnosis

- [ ] Deliver EXE path, commit, hash, manual checklist; GUI_PENDING_OWNER/EFFECTIVENESS_NOT_TESTED/PERFORMANCE_NOT_TESTED until owner result. Owner runs one selected workflow/album if desired, AI reads exact linked evidence per QA manifest, no invented output. COPY tests use new destination owned by owner; no source deletes.
- [ ] Report discrepancy with expected/observed/run-id/settings/build evidence; no automatic out-of-scope fix.

## G6 — Delivery boundary

- [ ] HANDOFF_PORTABLE NOT_REQUESTED; no portable output, no source clone/archive. Preserve all old builds/models/cache/history. Final statuses in PROGRESS.md. No additional implementation until owner specifically requests it.

## Self-review of plan (author)

U01=A1; U02/U03=A2; U05–07=A3; U04=B; U08=C; all 8 covered. Review focuses mapped to 3 non-Qt nodes + owner-only visual and runtime checks. No historical default/threshold/policy changes outside explicitly approved U01; no export decision mutation. Build freeze and source-model layout explicitly gated. Technical choices owner-approved; no tests or builds claimed.
