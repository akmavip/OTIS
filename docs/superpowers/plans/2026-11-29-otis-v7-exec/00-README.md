# OTIS CULLING V7 Implementation Plan — Revision 1

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

> For agentic workers: REQUIRED SUB-SKILL superpowers:executing-plans, inline, một agent chính. Thực hiện checkbox theo nhóm; hợp đồng owner bên dưới ưu tiên hơn mặc định skill. Model thực thi được owner chọn: Codex 6.2 Sol, reasoning High.

**Goal:** Hoàn thành V7.01–V7.06, giữ automatic/cautious/standard và dữ liệu cũ đúng nghĩa, giao một candidate V7 để owner nghiệm thu GUI.
**Architecture:** Dùng ProfileStore + versioned policy hiện có; thêm gate Ít duyệt riêng, fallback có giới hạn trong confirmed set, và formatter trạng thái dùng chung. Giữ authority engine/policy → catalog/ledger → UI; tái sử dụng resolve_set, transaction, queue và watchdog.
**Tech Stack:** Windows AMD64, CPython 3.12.10, PySide6/SQLite/toolchain đang cài; không nâng dependency.
**Spec:** [OTIS_UPDATE_V7_SPEC_2026-11-29.md](../../../OTIS_UPDATE_V7_SPEC_2026-11-29.md).
**Baseline:** f5b608d95887620841801a97ecfb948c00c7fe1e, v6/update. Đây là baseline khảo sát, không ép reset nếu Git đã tiến lên.
**Execution:** Chỉ bắt đầu code khi owner gửi prompt thực thi. Prompt đó là lệnh duyệt/bắt đầu R1; không hỏi lại từng nhóm. Lượt tạo plan chưa triển khai.

## Global Constraints — LEAN / TOKEN BUDGET / ANTI-HANG

1. Repo duy nhất %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING. Sau preflight tạo/chuyển v7/update trong repo này; không worktree/clone, không reset/stash/rebase đè việc khác, không sửa main.
2. Một agent chính, một lượt self-review cuối. Không subagent/reviewer bổ sung. Tận dụng Impact Map và spike đã có, không phân tích lại cả repo/V5/V6.
3. 00 là master, 01/02/03/06 là brief; một checkpoint duy nhất docs/V7_EXECUTION_PROGRESS.md. Mỗi task đọc Global Constraints/Interfaces và brief của task; không đọc tất cả phụ lục lặp lại.
4. Owner nghiệm thu GUI 100%. Manifest V7 có 0 Qt test, 0 QApplication/QWidget/event simulation, 0 screenshot/visual/native E2E hoặc thao tác app. Không chạy lại 6 Qt/7 FAIL V5 đã PASS trong V6. Import thư viện không tự tạo GUI được phép trong data code.
5. Không full suite ở bất kỳ giai đoạn nào, kể cả cuối; không album 844/845/1291, model inference, benchmark hoặc download model trong QA V7.
6. 06 là nguồn duy nhất cho lệnh/test/deadline/retry. Chỉ bổ sung exact non-Qt node cho contract dữ liệu thiếu coverage, ghi bằng chứng và node trước chạy; không tự thêm Qt.
7. UI thuần: syntax/diff + owner GUI, không ép TDD từng widget. Logic dữ liệu: witness tối thiểu, RED đúng hành vi → patch → GREEN. Test baseline đã PASS không được làm FAIL giả; không sửa nhãn/fixture để giả thành công.
8. Non-Qt/S/replay 30s/run; build 600s; cleanup thêm tối đa 15s. Ngân sách một issue xuyên task/final/phiên: một tái hiện + tối đa hai lượt thử tiếp theo có giả thuyết; hai TIMEOUT hoặc hai lượt sau không giải quyết thì BLOCKED. Không đổi tên/tách run/tăng timeout để né.
9. Dùng lại green receipt đúng footprint. Chỉ rerun phần code/dependency thực sự đổi; không rerun cho task-done/fresh evidence. Không polling/log reread không đổi.
10. Giữ automatic/cautious/standard, default burst 2.0, variant mặc định 0, model/threshold/cache/grouping/source identity/transaction semantics. Ngoại lệ được owner duyệt: startup default automatic, policy/ranking fallback scoped less_review, trạng thái/review UI trong spec.
11. Ảnh và AppData thật chỉ đọc. QA dùng immutable subset + DB/profile/temp riêng. Không sửa live sessions-v3.db, không di chuyển/xóa ảnh, không kill OTIS/Python theo tên; chỉ cleanup owned PID+create_time của run.
12. Sửa ngoài map cần evidence/call path và cập nhật hàng impact trước sửa. Đổi yêu cầu/semantic ngoài scope thì BLOCKED phần liên quan, tiếp tục việc độc lập; không vá rộng để xanh test.
13. Sau nhóm code/data đạt: commit nhóm, normal push origin/v7/update, cập nhật checkpoint, đi tiếp. Không force/main/merge/publish/xóa lịch sử. Không stage thay đổi không thuộc nhiệm vụ.
14. Không dừng sau mỗi task để xin tiếp tục; không chờ owner GUI giữa task. Chạy tới READY_FOR_OWNER_UI_TEST hoặc báo đúng blocker thực sự sau khi đã hoàn thành mọi phần độc lập. “Liên tục” không cho phép vòng sửa/test vô hạn hoặc bỏ qua guard.
15. Dùng môi trường/runner có sẵn; không cài lại venv, tạo framework QA, sửa SKILL.md hoặc mặc định lên model khác. Nếu helper skill không có thì đọc task/checkpoint trực tiếp; không tạo completion receipt giả.

## Review Focus

| Rủi ro | Nơi xử lý / chứng cứ |
|---|---|
| Migration reset default người dùng mỗi startup; gu cũ bị nâng recipe do thiếu marker | G1, U1: migration once, old payload/history độc lập, custom/default sau marker giữ nguyên |
| Đổi mode hoặc evaluate/_resolve lặp làm mất fallback hoặc rò nó sang automatic/cautious/standard | G1, U2 + R: gate marker/mode, sequence evaluate→resolve→evaluate→quota, reload/mode switch |
| Cứu nhầm ảnh technical/stale/merge/hard blur hoặc ghi đè manual keep | G1, U2 + R: guards từ consumer thật; manual precedence; không gán override cho máy |
| Chọn một nhưng peer/counter/history lệch; transaction conflict lưu một phần | G2, R manual/rollback + owner H04/H05; app orchestration chỉ sửa khi có evidence |
| Ảnh peer đã đổi quyết định nhưng caption cache chỉ theo ảnh/source | G2, U3 + diff callback/cache ordering + owner H06; source/technical không bị gán Đạt |

## Đường đọc và checkpoint

- [01-SOURCE-IMPACT-MAP.md](01-SOURCE-IMPACT-MAP.md): symbol boundaries, dependencies chỉ đọc.
- [02-GU-VA-TUONG-THICH.md](02-GU-VA-TUONG-THICH.md): default, marker, rules, fallback.
- [03-DUYET-VA-SO-SANH.md](03-DUYET-VA-SO-SANH.md): review/caption contract, chứng cứ và owner checks.
- [06-QA-VA-BAN-GIAO.md](06-QA-VA-BAN-GIAO.md): manifest duy nhất và runtime/build bootstrap.
- Checkpoint [V7_EXECUTION_PROGRESS.md](../../../V7_EXECUTION_PROGRESS.md): BASE, receipt, code_commit, push, blockers và bước tiếp theo.

## Task 1 — G1: Mặc định, Ít duyệt và tương thích

**Files:** otis_profiles.py; domain/settings.py; culling/decision_policy.py, review_quota.py, scenes.py, portrait_preference.py; core.py; NEW culling/less_review.py; desktop/profile_editor.py. Chỉ symbols trong 01. Test exact nodes U1/U2; NEW tools/replay_v7_review.py cho R, tái dùng script spike và API sản phẩm.
**Consumes:** ProfileStore.default/snapshot/save/set_default; factory_snapshot/snapshot_settings; evaluate(record, settings); resolve_set(records); policy_disposition(status, decision, quality); portrait_preferences(members).
**Produces:** factory_snapshot(..., less_review_policy_version=None); less_review_v7(policy)->bool; select_best_available(records)->PhotoAnalysis|None; fallback_keep_allowed(status, decision, quality)->bool; portrait_preferences(members, *, allow_closed=False); marker burst_v3.representative_fallback và reason LESS_REVIEW_BEST_AVAILABLE. Contract chính xác ở 02.

- [ ] Preflight đọc Git/status/branch, checkpoint, baseline diff và runtime ở06. Xác minh origin vẫn là repo OTIS của owner (đã quan sát [private-link]). Bảo toàn owner changes. Tạo/chuyển v7/update; nếu đã tồn tại thì tiếp nối, không reset baseline hoặc force đồng bộ remote.
- [ ] Kiểm fixture/hash và record nguồn có sẵn, không rerun spike cũ. Dùng portable Python 3.12.10 + packages hiện có nếu .venv-build/Scripts/python.exe hỏng; bootstrap ngoài repo theo06, không sửa watchdog.
- [ ] Tái sử dụng U1 và thêm witness migration/version; viết U2 trên consumer thật theo06. Giữ assertions lịch sử/stale/rollback; RED phải là hành vi mới sai, không phải import error.
- [ ] Chạy exact nodes cần witness RED một lần trước patch tương ứng. Node baseline đã PASS ghi đúng kết quả, không ép FAIL giả; không chạy lại spike.
- [ ] Implement default/marker/rules/weak-evidence/quota/fallback theo02 như một nhóm liên kết. Không thay PARAMS/range quota thành0. Marker phải qua ProfileStore delta và policy_result.profile.
- [ ] Chạy GREEN U1/U2 khi nhóm hoàn chỉnh. Nếu đã có patch trước witness một nhánh, không xóa code để dựng RED; ghi đúng bằng chứng và targeted green.
- [ ] Implement replay R như06; lần chạy production đầu dùng --section all. Chỉ đọc fixture/source, thay đổi copies/DB tạm. Expected: legacy manual 5/5 đúng, new-less máy chọn02592 không override, control nguyên, persistence/rollback/guard đạt. Không dùng overlay spike để tạo PASS.
- [ ] S cho đúng file sửa; self-check scope G1 (không thêm reviewer). Commit nhóm + normal push, checkpoint code_complete và U1/U2/R/S receipts. Nếu data blocker thật, ghi trạng thái và tiếp tục phần G2 độc lập; không đổi gu khác để cứu test.

## Task 2 — G2: Duyệt nhóm và trạng thái ảnh bên phải

**Files:** desktop/issue_presentation.py, detail_dialog.py, scene_review.py, review_filters.py (chỉ nhãn reason mới nếu cần); NEW tests/unit/test_v7_comparison_status.py. app.py/photo_grid.py/catalog/review_order chỉ conditional map.
**Consumes:** disposition(record), visible_override(record), policy_disposition; live model lookup; _update_peer/_update_labels; SceneReviewDialog._show; stage_related_choices/ReviewHistory/catalog/ReviewFilterIndex/queue hiện có.
**Produces:** comparison_status_text(record)->str, formatter thuần không Qt. Cả hai màn compare dùng cùng helper; trạng thái hiển thị là quyết định hiệu lực hiện tại.

- [ ] Đọc03 và R receipt G1. Giữ V7.04 core không đổi nếu witness vẫn PASS; rà đúng _commit_review→stage peers→persist→refilter/queue. Tái hiện lỗi dữ liệu mới trước khi sửa conditional dependency.
- [ ] Viết U3 bảng trạng thái literal theo03, bao gồm manual override bị guard technical/source ưu tiên và machine fallback. Chạy RED một lần, implement helper, GREEN.
- [ ] Nối helper vào caption bên phải detail và scene compare; giữ prefix/tên file, accessible text. Caption phải refresh trước early-return theo _peer_key; peer phải lấy từ model hiện hành. Không buộc decode ảnh lại chỉ vì status đổi.
- [ ] Thêm tiếng Việt cho reason fallback trong explanation/tag nếu hiện code thô. Không đổi quyết định/filter taxonomy. Nếu cần sửa callback/refilter, ghi symbol/evidence vào01 trước sửa.
- [ ] S + diff. U3 là test logic status; GUI H04/H05/H06 vẫn UI_PENDING_OWNER. Reuse R nếu chỉ đổi caption/UI; R --section manual chỉ rerun khi data consumer/transaction liên quan thực sự đổi.
- [ ] Commit nhóm + normal push, cập nhật checkpoint và chuyển G3, không chờ owner GUI.

## Task 3 — G3: Một review cuối, một candidate

**Files:** dùng tools/package_windows.py, OTIS_CULLING.spec, models/installed.py hiện có ở chế độ đọc; reports trong folder candidate và checkpoint. Không thêm tính năng packaging.
**Consumes:** receipts đúng source/diff footprint, current Git commit, owner checklist H01–H06.
**Produces:** dist/v7-candidate-<build_commit12>/OTIS_CULLING.exe, build-report.json và README.md/REPORT.md/MANUAL_REVIEW.md; SHA-256 + source/build commit rõ.

- [ ] Self-review toàn diff một lượt theo Review Focus. Critical/Important trong scope dùng ngân sách issue chung; Minor deferred. Kiểm đủ V7.01–06, đặc biệt H06 không bị gộp/mất.
- [ ] Xác định receipts còn áp dụng qua changed symbols; chỉ rerun đúng profile bị ảnh hưởng. Không integration journey/full suite/Qt cuối.
- [ ] Chốt source + docs/checkpoint trước build, commit/push bình thường. Kiểm tracked build inputs sạch; không commit/reset việc của owner để ép sạch.
- [ ] Build một candidate qua watchdog600s và bootstrap đã thành công ở06; không ghi đè root EXE/candidate cũ, không launch GUI. Kiểm actual exit, PE/hash, PACKAGE_CONTENTS_VERIFIED, dependency/model pins và provenance; giữ native_gui_smoke=NOT_RUN.
- [ ] Ghi REPORT tách CODE/DATA/BUILD/UI, manual checklist6 mục; checkpoint cuối không xóa. Docs-only commit sau build giữ build_commit/digest riêng, không rebuild vì report.
- [ ] Kết thúc READY_FOR_OWNER_UI_TEST nếu code/data/build đạt. Nếu còn blocker: ghi requirement, bằng chứng, ngân sách đã dùng, phần đã xong và bước cần thiết; không tự gọi PASS hay âm thầm bỏ task.

## Resume và quyền tự quyết

Checkpoint và Git là điểm tiếp nối. Chỉ đọc master constraints, task hiện tại và receipt có liên quan; không rerun nhóm đã đạt. Owner đã chốt giải pháp và cách thực thi một agent; việc nhận prompt thực thi R1 là đủ để làm liên tục. Chỉ hỏi khi cần quyết định thực sự ngoài scope/quyền, sau khi đã hoàn thành phần độc lập có thể làm.
