# OTIS CULLING — Smooth UI, giới hạn Duyệt và COPY nhanh hơn

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:executing-plans` to implement this plan task-by-task after owner approval. This document is a G1 plan and does not authorize implementation.

**Goal:** Làm giao diện lưới và Gu mềm mại hơn, chỉ hiện icon góc phải ở Tất cả, giới hạn Duyệt có kiểm soát, làm nổi thông báo chưa đọc, rút ngắn đường chuẩn bị COPY và làm gói EXE tự kiểm tra đủ tài nguyên UI.

**Architecture:** Giữ nguyên model, quyết định, lịch sử, cache và journal. Các thay đổi UI sẽ đi qua delegate/theme/profile editor hiện có. Hạn mức Duyệt sẽ sửa đúng policy quota, bảo vệ ảnh đã chọn tay và các review bắt buộc. Đường COPY sẽ đo tách giai đoạn lập kế hoạch và thực thi trước khi bỏ đọc lặp, còn packager sẽ kiểm tra tài nguyên Qt/font/model bằng archive verifier.

**Tech Stack:** Python 3.12.10 x64, PySide6/Qt, PyInstaller one-file Windows EXE, SQLite session catalog, pytest non-Qt và các selector UI hiện có.

**Spec:** `PROJECT_BRIEF.md`, `CURRENT_STATE.md`, `SPEC/02_GIAO_DIEN_VA_TUONG_TAC.md`, `SPEC/03_KIEN_TRUC_SOURCE_VA_DU_LIEU.md`, `SPEC/04_MODELS_VA_THUAT_TOAN.md` và các quyết định owner QC01–QC13/ST01–ST08.

**Tài liệu quy trình tham khảo:** `docs/engineering-contract/00-START-HERE.md` v1.2 cùng 01, 02, 03, 06, 07, 08.

**Privacy and documentation:** D017 và D018. Ảnh thật, đường dẫn thật, DB, cache, log thô và fingerprint thật ở ngoài Git. Sau khi hành vi được duyệt, cập nhật SPEC/brief/status/checkpoint hoặc ghi rõ lý do tài liệu không bị ảnh hưởng.

**Owner scope:** Yêu cầu mới của chủ dự án ngày 30/12/2026 gồm tám nhóm trong prompt. Phạm vi ngoài kế hoạch là đổi model, threshold chất lượng, thuật toán nhóm, RAW/JPG pairing, manual ledger, transaction/recovery, xóa dữ liệu cũ, HANDOFF_PORTABLE và thay root EXE.

**Baseline:** `feature/2026-12-29-ui-studio`, HEAD `6d3622c6134f6fa98869a3db0dad6ff2e23b60fe`, upstream `origin/feature/2026-12-29-ui-studio`, checkout sạch tại preflight trước khi tạo plan. Owner đã chọn giữ checkout này vì nó khớp UI trong ảnh. Các kế hoạch cũ ngày 29–30/12 chỉ là tham chiếu, không cấp quyền triển khai lại.

**Build mode:** `NO_BUILD` trong G1–G3. Chỉ tạo `DEV_CANDIDATE` sau khi owner duyệt plan và yêu cầu build riêng. Không tạo HANDOFF_PORTABLE.

**GUI/real-run:** Owner tự kiểm tra GUI 100% và chạy workload thật. AI chỉ chạy AST/diff và các selector non-Qt được nêu trong QA manifest, sau đó đọc log run thật nếu owner cung cấp.

**Status:** `CODE_COMPLETE_PENDING_GUI` tại G3. Đã sửa mã nguồn trong phạm vi được duyệt, chưa build EXE theo yêu cầu owner.

## Proposed decisions for owner review

1. **Icon góc phải:** trong `GRID`, chỉ vẽ corner result icon khi `model.active_filter == "ALL"`. Các tab Đạt, Duyệt, Bỏ và Dự phòng không vẽ icon góc phải. Icon nhỏ trên thanh lọc giữ nguyên. Đây là ngoại lệ rõ ràng do yêu cầu mới của owner đối với ST03/QC04.
2. **Khoảng cách lưới:** đặt khoảng cách cell GRID là `12px` theo cả hai chiều, giữ nguyên kích thước card và tỷ lệ ảnh. Đây là mức cân bằng giữa độ thoáng và số ảnh trên màn hình. Owner có thể đổi thành 10px hoặc 14px khi duyệt nếu GUI cho thấy cần tinh chỉnh.
3. **Thiết lập Gu:** bỏ tiêu đề `Ngưỡng phát hiện` và nút bật/tắt inline. Tạo tab `Thiết lập nâng cao` ngay sau `Quyết định theo gu`, chuyển các trường kỹ thuật đang bị ẩn bởi `_advanced_rows` sang tab này. Giữ nguyên key/schema/giá trị snapshot.
4. **Font:** đề xuất `Nunito Sans Variable` có glyph tiếng Việt, được bundle cùng EXE. Dùng cỡ nền 13px, hint 12px, tiêu đề 18–20px, weight 400/500/600. Đăng ký font một lần và đặt substitution `Inter → Nunito Sans` để các widget cũ dùng cùng họ chữ mà không phải sửa 155 literal rải rác trong một batch lớn. Font asset và license phải được owner duyệt trước khi thêm vào repo.
5. **Hạn mức Duyệt:** đề xuất giá trị mới mặc định 8%, cho phép 5–10%, giới hạn quota auto-review là `min(80, ceil(valid_count * percent / 100))`. Xếp theo `review_priority` hiện có. Manual/merge/protected defects vẫn được giữ ở Duyệt để không phá bảo vệ an toàn, được ghi thành `protected_review` overflow nếu vượt quota. Các nghi ngờ yếu vượt quota quay về hành động gốc và ghi `CAPPED`. Không tự đổi lịch sử snapshot cũ.
6. **Thông báo:** card chưa đọc đổi toàn bộ nền sang champagne tối dễ đọc, không chỉ viền trái. Card đã đọc giữ nền panel hiện tại. Badge chuông, mark-read và lịch sử không đổi.
7. **COPY:** thêm đo stage cho chuẩn bị kế hoạch và COPY. Khi evidence SHA của run hiện tại còn hợp lệ, ưu tiên dùng fingerprint đã lưu để tránh đọc/hash lặp trong bước preview. Vẫn giữ kiểm tra scope, revision, family, journal và xác minh đích. Không bỏ hash cuối cùng nếu chưa có bằng chứng stage cho phép bỏ an toàn.
8. **EXE/loading:** archive verifier kiểm đủ Qt Windows platform plugin, Qt DLL, font đã chọn, icon, migration SQL, model assets, native providers và hidden imports. `build.cmd --check` vẫn fail-closed khi môi trường ghim thiếu. Thêm đường chẩn đoán startup tối thiểu để thiếu resource báo mã lỗi thay vì chỉ hiện cửa sổ đen.

## Global constraints

- Giữ `PLAN_CONTRACT_ACK=v1.2`, D001–D018 áp dụng. D002/D003/D008/D009 khóa layout model và build.
- Không đổi model, threshold, mode, grouping, pairing, manual override, cache key, undo/redo, transaction hoặc nguồn ảnh ngoài phần được owner duyệt.
- Không biến GUI test thành AI pass. GUI_OWNER, REAL_RUN_EFFECTIVENESS và PERFORMANCE_EVIDENCE giữ trạng thái riêng.
- Không sửa snapshot/lịch sử cũ để đạt tỷ lệ mới. Thay đổi hiệu lực phải có version/migration hoặc fallback tương thích.
- Không cài package tự động, không copy model sidecar, không thay root `OTIS_CULLING.exe`.
- Hạn mức tổng tuyệt đối gồm cả protected review là một quyết định semantics khác. Nếu owner yêu cầu điều đó, phải dừng phần quota và trình lại exception riêng.

## Review focus

- Bộ lọc Đạt/Duyệt/Bỏ/Dự phòng phải không còn corner badge khi chuyển tab. Test contract kiểm active filter và trạng thái icon.
- Thay đổi khoảng cách không làm sai `GalleryRows`, selection, anchor, tên RAW/JPG hoặc số card. Test static/geometry hiện có và owner DPI 100/125/150%.
- Tab nâng cao phải mở lại profile cũ mà không mất key. Test serialization và profile editor selector.
- Quota phải giữ manual/protected review, cap weak review đúng 5–10% và 80. Test bằng cohort tổng hợp có hard negative.
- COPY không được bỏ family, revision, source guard, journal/recovery hoặc overwrite. Test plan preflight và owner chạy một COPY nhỏ.
- EXE thiếu resource/native dependency phải bị verifier chặn với mã lỗi, không được kết luận GUI pass khi chưa chạy trên máy owner.

## G0 preflight receipt

- Đã đọc `AGENTS.md`, contract 00/01/02/03/04/06/07/08, `PROJECT_BRIEF.md`, `CURRENT_STATE.md`, `docs/README.md`, QC01–QC13 và ST01–ST08.
- Đã đọc plan/checkpoint cũ liên quan menu/settings/transfer và packaging. Không tiếp tục chúng như một quyền triển khai.
- Đã kiểm tra branch, HEAD, upstream, remote và status. Branch được owner chọn lại trong phiên này là `feature/2026-12-29-ui-studio`.
- Đã xác nhận đường source chính, `assets/models`, `assets/fonts`, `OTIS_CULLING.spec`, `tools/package_windows.py`, `build.cmd`, notification DB và transfer journal.
- G0 status `PASS`. G2 owner approval đã duyệt các ngoại lệ ST03, ST01, ST07 và thay đổi quota D007 trong Revision 1.

## Tasks after approval

### Task 1 — Corner badge và khoảng cách GRID

**Files:**
- Modify `src/otis_culling/photo_grid.py` tại `PhotoCardDelegate.paint` và `PhotoGrid.set_display_mode`.
- Test `tests/test_studio_corner_icon_contract.py` và một selector geometry/spacing non-Qt phù hợp.

**Interfaces:** `PhotoListModel.active_filter` là nguồn tab hiện tại. `corner_result_state` vẫn giữ precedence reserve → review → keep/reject.

- [x] Viết witness cho icon chỉ hiện ở `GRID + ALL`, không hiện ở `KEEP/REVIEW/REJECT/RESERVE`.
- [x] Đặt hằng số khoảng cách GRID là 12px và không đổi `CARD_W`, `CARD_H`, `GalleryRows` hay selection contract.
- [x] Chạy AST, diff check và selector contract.
- [ ] Owner kiểm bốn tab, ba chế độ xem, cuộn, chọn nhiều và DPI 100/125/150%.

### Task 2 — Profile editor và typography smooth

**Files:**
- Modify `src/otis_culling/desktop/profile_editor.py` tại `ProfileEditor.__init__`, `_toggle_advanced` và tab construction.
- Modify `src/otis_culling/desktop/theme.py` để dùng token font chung, kích thước nhẹ hơn và substitution-safe QSS.
- Modify `src/otis_culling/app.py` tại `ensure_windows_fonts` nếu owner duyệt asset/substitution.
- Add approved font asset and license under `assets/fonts/` only after owner approval.
- Update `tests/ui/test_profile_editor032.py` and `tests/test_app_smoke.py` selectors as needed.

**Interfaces:** Profile snapshot keys, `ProfileController`, `ProfileEditor.save`, legacy profile reopen and `QFontDatabase` registration remain compatible.

- [x] Chuyển advanced rows sang tab mới, bỏ `Ngưỡng phát hiện` và inline advanced button.
- [x] Giữ thứ tự tab `Thiết lập gu`, `Quyết định theo gu`, `Thiết lập nâng cao`.
- [ ] Giữ nguyên serialize/apply/cancel/reset and old profile keys.
- [x] Register the approved font once when its asset exists, with Inter fallback. The Nunito asset/license remains pending.
- [x] Run profile layout and font registration contract selectors. GUI remains owner pending.

### Task 3 — Review quota 5–10% và cap 80

**Files:**
- Modify `src/otis_culling/culling/review_quota.py` in `_hard_quota` and quota report fields.
- Modify `src/otis_culling/otis_profiles.py` and `src/otis_culling/domain/settings.py` only for the approved effective range/default/migration behavior.
- Modify `src/otis_culling/desktop/profile_editor.py` only if the quota control is exposed in the advanced tab.
- Test `tests/unit/test_review_quota.py`, `tests/v5/test_g05_modes_quota.py` and a focused new cap witness if needed.

**Interfaces:** `apply_review_quota`, `quota_strategy`, `disposition`, policy snapshot and report consumers keep their existing shape plus bounded report fields.

- [x] Add failing cases for 5%, 10%, cap 80, small albums and protected/manual behavior.
- [x] Implement effective quota clamp without rewriting old saved snapshots.
- [x] Keep confirmed defects/manual/merge protected. Demote only weak auto candidates and mark `CAPPED`.
- [x] Report protected overflow separately when it exceeds the effective quota.
- [x] Run focused non-Qt quota tests. One unrelated legacy less-review expectation remains baseline-failing.

### Task 4 — Unread notification card

**Files:**
- Modify `src/otis_culling/desktop/background_tasks.py` in `NotificationBell._add_notice` stylesheet/property presentation.
- Test existing notification selectors and a focused unread/read style contract.

- [x] Keep `read` storage and mark-read behavior unchanged.
- [x] Apply full card background/border treatment for `unread="true"`, with contrast-safe text.
- [ ] Verify popup selection, delete, double-click and badge count remain unchanged.

### Task 5 — COPY preparation path and timing

**Files:**
- Modify conditionally `src/otis_culling/desktop/transfer_dialog.py` and `src/otis_culling/transfers/plan.py` after stage evidence.
- Read-only first, then conditional edit in `src/otis_culling/transfers/copy_transaction.py` only if required to remove duplicate source reads safely.
- Add bounded non-Qt transfer timing/known-fingerprint tests under `tests/integration/` or `tests/unit/`.

**Interfaces:** `TransferPlan`, `MetadataCopyPlan`, `prepare_transfer_plan_for_new_job`, `bind_decisions`, COPY journal and recovery states remain compatible.

- [x] Add perf counters for reused and fresh preview hashes without private paths.
- [x] Reuse valid run-bound SHA/fingerprint evidence for planning when source identity, size and mtime still match.
- [x] Keep final source/destination safety verification and fail closed on stale evidence.
- [x] Run a synthetic small-file COPY fixture. Owner supplies real timing evidence for the 1322-image case.

### Task 6 — EXE resource and startup resilience

**Files:**
- Modify `OTIS_CULLING.spec`, `tools/package_windows.py` and, if needed, `src/otis_culling/app.py` startup resource checks.
- Update `tests/packaging/test_packaged_smoke_verifier.py` and add an archive-resource selector.
- Update `docs/engineering-contract` references only through the plan checkpoint, without turning them into agent instructions.

- [x] Verify Qt platform plugin, Qt core/gui DLLs, font, icon, migrations and models in the archive, alongside existing native payload and hidden-import checks.
- [ ] Preserve shared checkout `models/` resolution for DEV_CANDIDATE and reject local sidecar models.
- [ ] Emit a stable startup diagnostic code for missing resource/provider before the window appears black.
- [ ] Run `build.cmd --check` only when the pinned environment exists. Current known machine evidence reports missing/mismatched packages, so build may remain `BUILD_BLOCKED_CONTRACT`.

### Task 7 — G3/G4/G5 handoff

- [x] Run changed-file AST, focused selectors and staged privacy scan before the authorized code commit. CRLF whitespace is recorded in QA manifest.
- [ ] Record exact commit, build report, EXE hash and resource verifier result if owner separately authorizes `DEV_CANDIDATE`.
- [ ] Give owner a GUI checklist for tabs, icon visibility, spacing, quota counts, unread message, COPY and startup on a second machine.
- [ ] Keep statuses separate: `CODE_COMPLETE`, `TARGETED_LOGIC_*`, `BUILD_*`, `GUI_PENDING_OWNER`, `REAL_RUN_*`, `PERFORMANCE_*`.

## Rollback

Revert only the approved commit or guarded presentation/policy change. Preserve old Gu snapshots, notification history, source files, cache, copy journals, old EXEs and model files. If a font asset or Qt resource verifier is incomplete, keep the existing Inter/packaging path and mark the new path `BLOCKED`, never silently fall back to an unverified portable package.

## Owner approval checkpoint

`OWNER_APPROVAL=APPROVED`. Owner approval covers Revision 1, Task 1–2 UI/typography, Task 3 quota semantics including protected overflow, and Task 4–6 COPY/EXE resource verification. EXE build remains explicitly unauthorized in this revision.



## Follow-up 5 · 2026-12-31

- [x] Inspect saved source modes, review reasons and preview counters read-only. Inspect table and merge evidence without rerunning an album.
- [x] Test late quota routing, verified comparison recovery and history rollback before implementation. Use the existing validation boundaries in Try and refilter.
- [x] Preserve display and analysis separation, eliminate repeated viewport delays, make budget outcomes visible and update the owner-requested colors.
- [x] Run the focused suite and record remaining acceptance checks in PROGRESS and QA-MANIFEST.

## 31/12 · Owner-approved QC-09 and Studio wording

Baseline a4f78dd. QC-09 can claim an anchor was kept after it moved to reserve (84/168 targeted prompts). The completed footer shows selector IDs and duplicates tab counts. Filter settings expose two diagnostic actions and the log picker shows trace suffixes.
1. Verify with small synthetic records, then use the current anchor ID and disposition for detail text. Keep the shared tooltip neutral. Never change decisions, ranking or the budget.
2. Apply UI-01–32 with footer B. Preserve active progress, scan warnings and diagnostic data. Remove both filter menu report entries. Resolve committed trace IDs through the catalog and show leaf names only, with unique choices even for identical timestamps.
3. Check focused cases and relevant suites. Record GUI and packaged acceptance separately.

## Phase 1 · 47b0421 · owner-approved display performance

Baseline: paint decodes missing PNGs inline. 64 synthetic 512x341 PNGs, reverse pass 36 hits, 39.5 ms. History creates a pool every two rows. Failures to prevent: blocked paint, cache churn, stale pixels, read-ahead stealing analysis work.
1. Test delayed results and unchanged record evidence. Bound cache by memory and entry count. Decode immutable display PNGs outside paint, prioritize current rows, warm a small directional window. Do not read source files for speculative work.
2. Amortize history dispatch with at most two verified reads simultaneously. Keep cancellation, viewport and session checks.
3. Require identical pixels and policy outcomes on fixtures, no record mutation and no stale results. Measure synthetic reverse hits. No whole-album runs. Native scrolling and EXE acceptance separate.
4. Evaluate a face sharpness gate on cached samples only. Do not deploy if subject evidence or table eligibility changes.
