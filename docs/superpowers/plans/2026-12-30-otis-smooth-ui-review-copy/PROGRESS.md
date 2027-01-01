# Progress checkpoint — smooth UI, review quota, COPY and packaging

PLAN_CONTRACT_ACK=v1.2
PLAN_REVISION=1
STATUS=CODE_COMPLETE_DEV_CANDIDATE_PENDING_GUI
OWNER_APPROVAL=APPROVED
APPROVED_SCOPE=ui_corner_grid;profile_tabs_typography;review_quota;notifications;copy_evidence;archive_resource_verifier
BRANCH=feature/2026-12-29-ui-studio
HEAD_AT_PREFLIGHT=6d3622c6134f6fa98869a3db0dad6ff2e23b60fe
HEAD_AT_APPROVAL=6d3622c6134f6fa98869a3db0dad6ff2e23b60fe
UPSTREAM=origin/feature/2026-12-29-ui-studio
BUILD_MODE=DEV_CANDIDATE
TARGETED_CHECKS=30 focused tests passed; py_compile passed; legacy less_review assertion remains baseline-failing
GUI_OWNER=GUI_PENDING_OWNER
REAL_RUN_EFFECTIVENESS=NOT_TESTED
PERFORMANCE_EVIDENCE=NOT_TESTED

## G0 receipt

- Read AGENTS, engineering contract 00/01/02/03/04/06/07/08, PROJECT_BRIEF, CURRENT_STATE, relevant SPEC, QC01–QC13 and ST01–ST08.
- Verified canonical checkout, branch, HEAD, upstream, remote and clean status before creating this plan.
- Owner explicitly selected the current `feature/2026-12-29-ui-studio` checkout for this plan.
- Inspected current callers for grid paint/spacing, ProfileEditor tabs, review quota, NotificationBell, transfer planning and PyInstaller archive checks.
- No source code, model, cache, catalog, image or EXE changed. Only this new plan folder is intentionally untracked/modified.

## G1 blockers and decisions

- Owner approved Revision 1 for Task 1-2 UI and typography, Task 3 quota, and Task 4-6 COPY/EXE scope on 2026-12-30.
- Approved decisions are icon only in ALL GRID, 12px GRID gap, advanced-settings tab with `Ngưỡng phát hiện` removed, 5-10% quota with default 8% and `min(80, ceil(percent * valid / 100))`, full unread-card highlight, evidence-gated duplicate read/hash removal, safe COPY checks retained, and archive resource verification.
- Font use is approved only after a valid Nunito Sans Variable asset and license are available. Until then, font implementation remains fallback-only and the asset/license item is BLOCKED.
- Nunito Sans asset/license is a proposed dependency and is not present in the repository yet.
- Current packaging checkpoint reports a locked dependency environment problem on this machine. A build remains blocked until the pinned environment is available.
- COPY optimization is conditional on stage evidence and must retain final safety verification.

## G2 approval receipt

- Owner approval 1: `Duyệt Plan Revision 1 · UI và typography · phạm vi Task 1–2`.
- Owner approval 2: `Duyệt Plan Revision 1 · Hạn mức Duyệt · phạm vi Task 3`.
- Owner approval 3: `Duyệt Plan Revision 1 · COPY và EXE · phạm vi Task 4–6`.
- Scope is fixed to the approved items above. No EXE build is authorized in this revision.

## Implementation checkpoint

- Task 1 complete. GRID uses a 12px cell gap and corner result icons render only when the active filter is `ALL`.
- Task 2 complete. `ProfileEditor` has `Thiết lập gu`, `Quyết định theo gu`, and `Thiết lập nâng cao` tabs. The inline advanced button and `Ngưỡng phát hiện` heading were removed. Font registration supports Nunito Sans Variable when the approved asset exists and keeps Inter as fallback until then.
- Task 3 complete. Effective quota is clamped to 5–10%, defaults to 8%, uses `min(80, ceil(percent * valid / 100))`, preserves protected/manual review, and reports `protected_overflow` separately.
- Task 4 complete. Unread notification cards use a full champagne background.
- Task 5 complete. COPY preview reuses saved SHA only when size and mtime still match. Fresh hashing remains the fallback and final transaction verification is unchanged. Perf counters record reused and fresh hashes when timing capture is enabled.
- Task 6 complete. Archive verification now requires Qt6 Core/Gui/Widgets DLLs, `qwindows.dll`, font, icon, migrations and model assets in addition to existing native and hidden-module checks.
- Focused evidence passed: 30 tests across grid, profile contract, font contract, notification style, quota, transfer preflight, verified COPY atomicity and archive resources. `py_compile` passed for all changed Python files.
- One legacy test remains outside this change's semantic target: `tests/v5/test_g05_modes_quota.py::test_new_factory_modes_and_legacy` expects `less_review` to be `soft`, while the existing factory snapshot marks the new less-review recipe as `none`. It was not changed by this revision.
- `GUI_OWNER=GUI_PENDING_OWNER`, `REAL_RUN_EFFECTIVENESS=NOT_TESTED`, `PERFORMANCE_EVIDENCE=NOT_TESTED`, `BUILD_MODE=NO_BUILD` remain explicit.
- Code commit `5af01a4035309663476a28c3c54038b4680e4ade` is pushed to `origin/feature/2026-12-29-ui-studio`. Privacy scan passed with 24 staged files and 0 flags.

## Resume rule

After owner approval, re-read this checkpoint, the approved scope in `00-README.md`, the impact map and QA manifest. Do not implement any task outside the approved files or silently resolve the protected-review overflow differently from the approved decision.

## Follow-up verification on `v9/update` · 31/12/2026

- **Baseline:** opening `ProfileEditor` on the current checkout raised `TypeError` in `QFormLayout.addRow`, because `takeRow()` returns `QLayoutItem` wrappers while `addRow()` accepts widgets or layouts. This blocked the new `Thiết lập nâng cao` tab at runtime.
- **Fix:** convert extracted label and field items back to their widget or layout before reattaching them. Profile keys, serialization, apply/cancel and tab order remain unchanged.
- **Acceptance:** constructing the editor must complete without an exception and keep the three approved tabs. Static contract was updated to cover the conversion path. GUI acceptance on a native Windows EXE remains `GUI_PENDING_OWNER`.
- Added `startup_resource_diagnostic()` with stable `STARTUP_RESOURCE_MISSING:*` and `STARTUP_DEPENDENCY_MISSING:*` codes. The launcher now fails before showing the main window when frozen UI resources or lazy analysis providers are absent.
- Follow-up UI refinement requested after the Nunito demo. The filter dialog title is now only `Cài đặt lọc` and uses weight 700 at 20px. The previous combined title string was visually heavy and has been removed.
- **Additional evidence:** `build.cmd --check` passed with Python 3.12.10 AMD64 and zero locked dependency mismatches. No EXE build was run because this plan remains `BUILD_MODE=NO_BUILD`.

## Owner follow-up · 31/12/2026

- Owner approved the Nunito Sans Variable font for the whole app and requested a new DEV candidate EXE plus a code commit.
- Bundle scope includes the variable TTF, SIL OFL license, Inter fallback, archive verification and the approved `Cài đặt lọc` title weight 700.
- The original EXE remains untouched. GUI and second-machine acceptance stay separate from package-content verification.
- Build completed from commit `f91444f929ce6cf1e111d85f92c2de559a740a02` with `PACKAGE_CONTENTS_VERIFIED`.
- Candidate EXE is `dist/dev-candidate-f91444f929ce-9303-1056/OTIS_CULLING.exe`. The report confirms the Nunito font, Qt platform plugin, Qt DLLs, icon, migrations and model assets are packaged.
- `build.cmd --check` and 22 focused tests passed. Native GUI smoke and second-machine installation remain `NOT_TESTED` for owner acceptance.

## Owner follow-up 2 · grid, font weight and ALL keyboard behavior · 31/12/2026

- **Baseline:** the current justified-row calculation fills image widths without reserving `QListView`'s inter-cell spacing. With `GRID_SPACING=12`, complete rows can end early or overflow their usable width. The focused gallery test also exposes the current caption-plus-inset geometry as 36px rather than the documented caption height alone.
- **Baseline:** Nunito Sans is registered, but the application default is weight 400 and several legacy card/shell styles still request the literal `Inter` family. The bundled variable font renders a visibly lighter regular face than the approved demo.
- **Baseline:** the ALL tab delegates Space/Delete to the manual-review commit path. The model should keep `active_filter == "ALL"` and retain the changed card in the same grid, regardless of its new category.
- **Acceptance:** justified rows account for the actual grid spacing and end flush with the available viewport width, the global and legacy styles use the bundled Nunito family at a readable medium weight, and Space/Delete in ALL preserve the ALL tab while updating only the manual decision/icon.

## Implementation evidence for owner follow-up 2

- GRID spacing is now 8px and the row solver subtracts both QListView edge spacing and inter-card spacing before sizing each justified row. Complete rows preserve aspect ratios and end at the viewport edge. Zoom remains release-stepped and uses the same settled geometry key.
- The application default, card painter and legacy shell/dialog styles now use Nunito Sans at medium weight. The approved title remains weight 700. No UI module retains a hardcoded Inter family request outside the explicit fallback code in `app.py` and `theme.py`.
- Manual review commits capture the active filter and restore it after refiltering. The ALL surface therefore keeps the changed card visible when Space/Delete changes its manual icon state.
- Fresh evidence passed 32 focused tests and `py_compile` for all changed Python files. A broader legacy UI selection still contains unrelated baseline failures around old focus geometry and fixture timing, so it is not used as acceptance evidence for this follow-up.

## Owner follow-up 2 build evidence

- `build.cmd` completed from commit `f761ffb9f8ea713e7e5d8dc9018f0a16d81bb6f6` on the locked AMD64 Python 3.12.10 environment.
- Candidate EXE is `dist/dev-candidate-f761ffb9f8ea-16030-24373/OTIS_CULLING.exe`.
- `build-report.json` reports `PACKAGE_CONTENTS_VERIFIED`. Qt platform plugin, Qt DLLs, Nunito font, icon, migrations and model assets are all present.
- EXE size is 164,312,218 bytes. Authenticode is `NotSigned`.
- Native GUI smoke and second-machine installation remain `NOT_TESTED` for owner acceptance.
## Owner follow-up 3 Â· Segoe UI Variable typography Â· 31/12/2026

- Owner selected Segoe UI Variable for the whole app with weight 500 for body content and weight 700 for suitable headings.
- The launcher now prefers installed `Segoe UI Variable`, then `Segoe UI`, then bundled Nunito Sans and Inter fallbacks. Windows Segoe fonts are used from the operating system and are not redistributed.
- Legacy styles and direct photo-grid painters now request Segoe UI Variable. Main shell, filter, progress, notification, queue, history and large-review headings use weight 700 where they are titles.
- Focused font, startup, grid and keyboard evidence passed 18 tests. App smoke font registration and archive resource checks passed 7 tests. `py_compile` passed for all changed Python files.
- Build and GUI acceptance remain pending until the clean commit is created. Native GUI smoke and second-machine installation remain `NOT_TESTED`.
## Owner follow-up 3 build evidence

- `build.cmd --check` passed with AMD64 Python 3.12.10 and zero locked dependency mismatches.
- `build.cmd` completed from commit `88241123feaae849b2c20edfb9d6525a6acec1d9` with `PACKAGE_CONTENTS_VERIFIED`.
- Candidate EXE is `dist/dev-candidate-88241123feaa-19763-21802/OTIS_CULLING.exe`.
- The report confirms Qt platform plugin, Qt DLLs, bundled Nunito fallback font, icon, migrations and model assets. Segoe UI Variable remains an operating-system font and is selected when available.
- EXE size is 164,312,525 bytes. Authenticode is `NotSigned`. Native GUI smoke and second-machine installation remain `NOT_TESTED`.

## Owner follow-up 4 · progress, dialogs and multi-folder admission

- Baseline at 8429636. The 8824112 DEV report is rejected before the EXE digest because the producer added dependency_environment, archive_resources and font_nunito_variable_sha256. Live grouping sets a tooltip on the entire progress area. COPY and its blocking preview bypass the Studio frame.
- Plan and acceptance. Test the exact current report and legacy receipt, reject malformed reports and keep all file, process and model checks. Check queue behavior with small temporary folders. Remove only the progress tooltip. Share the Studio surface and header across custom dialogs, preserving modal guards, list scrolling, confirmation and recovery. Inspect widget structure without driving the GUI. Verify the new DEV EXE and report through the production admission path.
- Four failing regression cases reproduced the tooltip, both missing frames and the rejected report. The updated verifier accepted the existing unmodified candidate files with nine model checks and zero blockers. The packager now calls the same schema check. No forced enable or change to the scheduling, grouping or transfer policy.
- 105 targeted tests passed, including receipt and queue catalog integration, FIFO and recovery, isolated Qt widget construction, COPY preflight, atomic COPY, organization, preferences and startup. Build environment check passed. Native GUI, second machine and real albums remain NOT_TESTED.
- DEV build `7e2a99c9972e799a3d08f63f53f772bd334fe2d6` produced `dist/dev-candidate-7e2a99c9972e-24025-23768/OTIS_CULLING.exe`. PACKAGE_CONTENTS_VERIFIED, NotSigned, SHA-256 `279afea28b12f91ccd6cd02e3769e944da2310b46870d5368cfb19197c432823` matched the report.
- Loaded queue_receipt and folder_queue_panel bytecode from the new EXE in an isolated Python check with a temporary catalog, real QAction, checked-out dependencies and simulated frozen paths. install_queue changed the action from disabled to enabled. RuntimeCheck matched the report commit. No native EXE GUI or customer data used.

## Owner follow-up 5 · verified budget, final review quota and gallery

- Baseline 11c5247. Saved Ít duyệt run with 576 photos and 8% has 59 reviews (56 ambiguous eye/blur, 3 coverage/edge). The early allocator skips this mode. The final rescue rules run after it. A 300-count Try logged 395 preview hits and two missing comparisons. All 576 canonical analysis cache files are present. Saving a profile is independent of publishing results.
- Acceptance before edits. Keep review protection for manual choices, merge sources and confirmed defects. Limit weak final reviews to the remaining 5–10% capacity (8% default, ceiling 80) before the keep budget. Prefer uncertain overflow as flagged keeps eligible for the existing budget. Preserve old snapshots until recomputation. Reuse only validated canonical analysis pixels for absent comparisons, fail closed for corrupt or unavailable evidence, and share Try and refilter behavior. Surface failures and actual counts.
- Check table suggestions and merge gates against read-only aggregate evidence. Keep recognition policy unchanged. Add atomic selected history deletion, higher contrast icon colors and yellow guidance. Use the bounded viewport reader without changing analysis or source verification. Small synthetic fixtures and isolated widget construction only.

- Three initial failing tests reproduced late review overflow, missing canonical recovery and single-row history behavior. Final focused suite passed 196 tests, including table, merge, refilter, cache validation, notifications, history and small isolated widget checks.
- Read-only two-photo spot check of absent comparison keys recovered both canonical previews after source checks. The failure log contains counts only, so correspondence to the original two failed keys is unknown. The saved run used metadata verification. No model, input resolution, table identity threshold or original photo changed.
- The selector still avoids sampling extra photos into Review. A final cap now handles context rescues before budget allocation. The original 150 ms source-card delay applies once per viewport and history reads at most two visible cards. Timing on real hardware, native GUI, complete customer album and second-machine acceptance remain NOT_TESTED.

- DEV source fe4b0701db29944e2d9cbb0c52bb7b2556e141e7 produced dist/dev-candidate-fe4b0701db29-32218-23456/OTIS_CULLING.exe. PACKAGE_CONTENTS_VERIFIED, 164317550 bytes, NotSigned. The measured SHA-256 a8bf764ecd7a8d2941d7ce56d68cb1026117352d5c425991ddc4e18b03540cb9 matched the receipt.
- In isolated Python, loaded 15 modules from the packaged PYZ with repository dependencies. The packaged queue receipt verifier accepted this build under simulated frozen paths. Six focused cases passed against the extracted modules. This does not establish native GUI acceptance or real-album performance.

### 31/12/2026 · QC-09 and approved Studio wording

Implemented QC-09, UI-01–32 and footer B on v9/update from a4f78dd. Detail uses the live same-pose anchor by ID with neutral wording if unavailable. Footer uses live counts. No selection or quota algorithm change. Removed Kiểm tra lỗi and Lưu báo cáo lỗi from filter settings. General settings uses RUN_COMMITTED and session_catalog to show source leaf names, kind and time. Duplicate labels receive an ordinal. Missing links show Chưa rõ thư mục. No new paths in logs.

Focused checks 10 passed. Related suite including these checks 169 passed. Native GUI, packaged EXE, exact reported Gu error on screen and real albums NOT_TESTED.

### 31/12/2026 · Gallery display phase 1 · source 47b0421 plus local changes

- Decoded QImages use 64/128/256/384 MiB tiers capped by available RAM (24 MiB floor) and 512 entries. Two background readers operate on immutable display PNGs. Visible requests precede at most 32 nearby PNGs after 65 ms. No speculative source reads. Recheck asset, row, rendering state and PNG key before caching. History batches up to eight visible records with only two concurrent verified reads and tracks painted cards across partial repaints.
- 64 synthetic 512×341 images, forward then reverse, isolated offscreen delegate. Five-run medians on solid PNGs. Old inline 24 MiB vs new adaptive 121 MiB. First batch 112.88 vs 78.39 ms, foreground submission 112.87 vs 1.57 ms, reverse 42.73 vs 0.51 ms, 36 vs 64 cached. Seed 42 noise, three-run medians, first 195.72 vs 126.89 ms, reverse 75.95 vs 0.57 ms. First attempt using threaded fromData slowed completion. QBuffer and QImageReader improved it. No inference or native scroll timing inferred.
- No selection changes. Read-only sensitivity probe on 80 cached records from one 576-image session. Three matched is_table_photo. Ignoring all SOURCE_CROP observations changed table eligibility for all three. Removing only refined observations below half the highest normalized sharpness in that frame changed one of three and removed five SUBJECT observations on table images plus fourteen on other images. These are final measurements, not original JPEG detector outputs. This does not establish an early gate or ground truth. Existing RAW frame lease can share a decode. No face skipping deployed.

### 31/12/2026 · Đợt 1 chốt phạm vi và bắt đầu đợt 2

- Đợt 1 hoàn thành phần mã đã được duyệt cho hiển thị gallery, lịch sử, QC-09 và wording Studio. Phần nghiệm thu GUI native, hiệu năng album thật và EXE chứa toàn bộ thay đổi vẫn `NOT_TESTED`.
- Đợt 1B/phương án C đã dừng theo quyết định của chủ dự án. Không triển khai pre-gate chủ thể, không đổi rule khuôn mặt và đã gỡ các công cụ thử nghiệm riêng.
- PERF-01 đã tối ưu sao chép dữ liệu phân tích. Trên 576 RAW tắt xác thực, kết quả khớp từng ID ở cả bốn ca. Bỏ số liệu 12 ảnh vì vòng đo chưa kiểm tra cache có trả kết quả. GUI và EXE vẫn chưa đo.
- Kế hoạch đợt 2: [2026-12-31-otis-performance-phase2.md](../2026-12-31-otis-performance-phase2.md).
- PERF-01 tiếp theo cho DINO tính trước tối đa tám ảnh qua các nhóm nhiều ảnh. Bốn lượt trên 576 RAW khớp 260 vector và toàn bộ quyết định. Trung bình chờ DINO giảm 1,74 giây, tổng Lọc lại giảm 0,76 giây. 171 kiểm thử đạt. Xem số đo trong kế hoạch đợt 2.
- PERF-01 nhóm cảnh và V10 giảm lần lượt 10,42% và 9,69% trên hai cặp đo 576 RAW. Lọc lại trung bình 63,38 xuống 60,54 giây. Khớp từng ảnh và dữ liệu chất lượng chủ thể, 274 kiểm thử đạt. Chưa đo lọc RAW mới, GUI và EXE. Chi tiết ở kế hoạch đợt 2.
- PERF-01 đọc thumbnail và trích đặc trưng ORB song song. Lọc lại 576 RAW trung bình từ 60,085 xuống 55,996 giây. Năm lượt khớp 576 quyết định, 576 kết quả chất lượng chủ thể và 764 phép so hình học, kể cả ca thiếu một thumbnail. 285 kiểm thử đạt. Chi tiết và giới hạn ở kế hoạch đợt 2.

- PERF-02 lọc mới 576 RAW, bật Boost và tắt xác thực. Một cặp đo giảm từ 573,135 xuống 538,608 giây. Khớp 576 quyết định và PNG, giữ nguyên 247 lượt giải mã cảm biến. Số tiến trình và thông tin chẩn đoán có khác biệt. 149 kiểm thử đạt. [Chi tiết](../2026-12-31-otis-performance-phase2.md).
- Audit lane: lượt 3 lane bận 99,22%, không retry/stale/CPU trim, RAM là giới hạn ở 570/570 plan event. Không ép tăng lane. Thêm lane_guard chỉ báo cáo PASS/INVESTIGATE, không đổi quyết định lọc. 25 test planner/adaptive đạt.
- Đối chứng 8 lane và 6 lane cùng cấu hình 576 RAW. 8 lane 386,524s, 6 lane 386,652s, chênh 0,03% không đáng kể. 8 lane RSS đỉnh 4,96 GiB và churn 5,31%, 6 lane RSS 4,04 GiB và guard PASS. Khớp 576/576, không đổi cap toàn cục.


### 31/12/2026 ? C?a ch?n RAM tr??c Ph?n t?ch cho album 5.000 ?nh

- Th?m h?m thu?n `analysis_memory_gate` v? n?i ki?m tra v?o `start_analysis` tr??c khi t?o `AnalysisWorker`. Ch? phi?n ph?n t?ch m?i b? ch?n. Resume, retry v? CPU fallback gi? nguy?n ???ng kh?i ph?c hi?n t?i.
- M? h?nh d?ng 8 lane nhanh nh?t ?? ?o, p90 worker 576.165.666 byte, p90 spike 729.833.472 byte, b?n spike ??ng th?i, 1 GiB d? ph?ng h? th?ng, p90 payload 91.701 byte/?nh nh?n 1,5 v? bi?n an to?n 10%.
- V?i gi? ??nh t?i thi?u 5.000 ?nh, y?u c?u l? 7,156 GiB RAM kh? d?ng, hi?n th? tr?n UI l?m tr?n 7,2 GB. M?y hi?n t?i c? 8,55 GiB kh? d?ng tr?n 15,91 GiB RAM v?t l? n?n c?a ch?n PASS t?i th?i ?i?m ?o.
- 29 test planner/adaptive/gate ??t. `py_compile` cho `app.py` v? `perf_planner.py` ??t. `git diff --check` ch? c?n c?nh b?o kho?ng tr?ng ? c?c thay ??i c? ngo?i ph?n c?a ch?n. GUI native v? EXE ch?a ch?y l?i, gi? `NOT_TESTED`.

### 31/12/2026 · Shadow triage trên 576 RAW

- Đã loại phương án bỏ phân tích sớm ở bước mô phỏng. Giữ hai ảnh nét nhất mỗi nhóm gần trùng chỉ đưa được 4 ảnh ra khỏi hàng đợi ở ngưỡng 5 giây và 80 bit.
- Đã thử riêng việc đổi nguồn đo chi tiết mặt. Hai lượt lọc mới từ đầu mất 407,628 và 369,555 giây. Giảm 9,34% và thay 9/172 ảnh giữ. Đã xem 33 ảnh đổi trạng thái và đối chiếu các ảnh giữ gần nhất. Không đủ căn cứ cải thiện chất lượng. Giữ ứng dụng hiện tại.
- [Kế hoạch và số đo](../2026-12-31-otis-performance-phase2.md#decision-on-shadow-triage--31122026). 113 kiểm tra đạt, bao gồm hai kiểm tra riêng cho nguyên mẫu. GUI, EXE và 5.000 RAW đều là `NOT_TESTED`.

### 31/12/2026 · Tối ưu giữ nguyên kết quả

- Giảm tính xác suất ở ngoài vùng mặt cần đo, tránh sao chép JPEG không cần thiết, xử lý thumbnail theo đợt và tái sử dụng thứ hạng khi cắt hạn mức. Giữ quy tắc chọn, model, cửa RAM và số lane.
- [Bốn lượt đối chiếu](../2026-12-31-otis-performance-phase2.md#results-for-unchanged-output--31122026) khớp 576/576 ID, quyết định, nhóm, quan sát mặt và thumbnail. Chốt sau xác minh giảm trung bình 55,56 xuống 53,13 giây. Chênh lệch toàn lượt 1,39% nằm trong độ dao động của máy.
- 303 kiểm tra đạt, 7 bỏ qua do thiếu RAW mẫu. Chưa build. GUI và album 5.000 RAW vẫn là `NOT_TESTED`.

### 31/12/2026 · Thử DirectML cho parser trên 576 RAW

- Chạy A/B cold trên cùng 576 RAW, cùng policy và profile riêng. Chỉ model phân vùng mặt dùng `DmlExecutionProvider` trên overlay QC, không sửa source sản phẩm.
- CPU 395,180 giây, GPU 334,962 giây, nhanh hơn 60,218 giây (15,24%). Peak RSS mẫu tăng từ 4,64 lên 5,79 GiB.
- Cả hai hoàn tất 576/576 và cùng 172 giữ, 263 dự phòng, 46 duyệt, 95 bỏ. Nhãn nội bộ `reject` gộp 263 dự phòng và 95 bỏ. Ordered IDs, snapshot quyết định, lý do, nhóm, thumbnail, face observations, subject quality, policy và budget khớp 576/576.
- Có 3 khác biệt ở `provider_health.parser` và 1 ở `parser_status`, không ảnh hưởng action hoặc output. Bộ test parser/body-edge đạt 20, bỏ qua 1 ca vì thiếu fixture.
- Giữ làm ứng viên tối ưu. Chưa bật mặc định, chưa build EXE. Cần thử queue GPU có giới hạn, đo VRAM và fallback CPU trước khi tích hợp.
- Biên nhận riêng `BAO_CAO_GPU_576.md` lưu ngoài Git.

### 31/12/2026 · Hàng đợi GPU giới hạn và phục hồi CPU trên 576 RAW

- Một phiên DirectML, tối đa 8 yêu cầu chờ, chạy 1.471 lần trong 341,422 giây toàn lượt. Giảm 53,758 giây (13,60%) so với CPU. Đỉnh DXGI riêng dịch vụ 149,89 MiB, P95 chờ 21,05 ms. Giữ làm ứng viên QC.
- Ép lỗi lần 600 trên một phiên và gặp lỗi thật 80004005 lần 129 trên hai phiên. CPU thử lại đúng đầu vào, khớp mã băm. Ba lượt có biên nhận đầy đủ đều khớp CPU 576/576 trên 10 trường. Dịch vụ vẫn giữ VRAM sau lỗi.
- Bốn phiên gặp lỗi tiến trình trong amdxc64.dll. Ghi nhận 590,30 MiB trước sự cố. Worker hoàn tất 576 ảnh và khớp nhật ký chọn, bộ đếm ngân sách cùng dữ liệu đo. Thiếu biên nhận cuối do kiểm tra mã thoát dịch vụ. Loại cấu hình này. Cần báo lỗi chung cho mọi worker, giải phóng VRAM và lưu biên nhận khi dịch vụ dừng.
- Hai lượt đọc lại cache từ bản sao CPU gốc và bản sao sau sự cố đều dùng lại 576 ảnh và khớp nhau hoàn toàn. So với phân tích mới, bốn danh sách không đổi nhưng 3 ảnh Dự phòng khác dữ liệu quyết định và ngân sách, 28 ảnh khác mã băm quan sát mặt, 482 ảnh khác mã băm chất lượng chủ thể. Cần điều tra riêng đường đọc cache.
- 49/49 kiểm tra tập trung đạt. Bộ mở rộng đạt 74, bỏ qua 1 do thiếu ảnh mẫu, 3 lỗi câu chữ có sẵn ở test phân loại lại. Chưa tích hợp vào app. Build, GUI và 5.000 RAW là `NOT_TESTED`. Báo cáo riêng `BAO_CAO_QUEUE_576.md` nằm ngoài Git.

### 31/12/2026 · Đợt 1 và 2 trên CPU

- Đã dùng lại vùng mặt nén không mất dữ liệu trong RAM theo từng lượt RAW và thêm chỉ mục cho bảng SQLite tạm. SFace mở lại 8 thay vì 52 ảnh. Giữ nguyên kiểm tra nguồn, ngưỡng và 247 ảnh cần đọc cảm biến.
- Mốc 395,180 giây. Hai lượt 376,833 và 370,196 giây. Kiểm tra cuối và phân nhóm giảm từ 73,315 xuống 51,467 giây ở bản cuối. Mười trường đầu ra khớp 576/576. Hai bản ghi đo lường khác trạng thái khởi tạo parser ở lần cuối, không khác số đo.
- Đã kiểm tra chặn vùng bao trọn ảnh nhỏ, vector nhận diện, bộ nhớ, lỗi giải nén và thứ tự ghi. 296 ca đạt, 4 kiểm tra con đạt, 2 lỗi đã tái hiện bằng mã cũ. Một lỗi giữ SHA cũ khi tệp bị sửa nhưng kích thước và mtime giữ nguyên. Ca kia kiểm tra tham số có tên trong hàm nhận `**kwargs`. Chưa đổi chính sách kiểm tra nguồn.
- Chạy CPU tại máy dev, Boost, 25–30%, tắt Xác thực ảnh. GUI, EXE, 5.000 RAW, máy khác và chạy cả bộ với xác thực bật là `NOT_TESTED`. [Chi tiết](../2026-12-31-otis-performance-phase2.md#cpu-results--576-raw).

### 31/12/2026 · Phase 3 adaptive CPU/RAM admission

- The previous startup gate assumed 5,000 photos and eight lanes for every new album. The app now derives a safe initial lane cap from the actual album count, available RAM and physical CPU count. The legacy gate remains unchanged for existing callers. Live RSS and throughput controls can still reduce lanes after startup.
- The 576 RAW run on the dev machine admitted eight lanes at 8.24 GiB available RAM and 14 physical cores. New streaming runs keep the 5,000-photo floor until a manifest exists, so discovery cannot understate a large album. It completed 576/576 without errors in 368.642 seconds versus 370.196 seconds for the phase 1-2 final run. Peak sampled summed RSS was 5,230,317,568 bytes.
- The saved 576-record receipt comparator reported zero differences across name, action, decision, reserve, PNG, face, count, subject, policy result and budget. Raw observations, sensor IDs and source fingerprints were not in this receipt and remain NOT_VERIFIED for this phase. Counts stayed 172 keep, 263 reserve, 46 review and 95 reject. Focused planner/pool/admission checks passed 55. Full suite is not an acceptance result because the pre-existing dirty worktree produced unrelated failures before the run was interrupted. No commit, push, GUI acceptance, build or 5,000-photo run.



### 31/12/2026 · Owner steering toward performance-first admission

- Production target is 3,000–5,000 RAW images on roughly 32 GiB RAM and 12 GiB VRAM machines.
- Keep the preflight resource gate as a hard stop. Supported machines use the maximum safe lane count that has evidence, capped at the measured fastest 8 lanes. Do not silently accept an underpowered machine by reducing lanes and changing the expected throughput profile.
- Quality and selection logic remain unchanged. This steering supersedes the earlier choice to admit lower-RAM machines with fewer lanes.

### 31/12/2026 · Performance-first gate applied

- Admission now requires the maximum safe profile for the detected physical CPU count, capped at the measured fastest eight lanes. It blocks when that profile cannot fit in available RAM instead of silently running a lower-lane production mode.
- The current dev machine remains at eight lanes with 8.24 GiB available RAM. A 5 GiB example is blocked. The 576 RAW parity run is still representative because it already used eight lanes.
- Focused planner, pool and admission checks passed 56. A fresh full-album rerun after this policy-only change is NOT_TESTED. GPU integration remains deferred because DirectML stress runs retained VRAM and one multi-session configuration crashed.

### 31/12/2026 · DirectML dev-runtime repair and verified single-session GPU run

- The dev venv was missing DirectML. Installed `onnxruntime-directml==1.24.4`, restored the pinned NumPy and runtime dependency versions, and verified `pip check` with providers `DmlExecutionProvider` and `CPUExecutionProvider`.
- The exact-environment 576 RAW run used one DirectML session with an eight-slot waiting queue. It completed 576/576 in 334.462 seconds. All 1,471 parser calls used DirectML, with zero errors and zero CPU fallbacks. Process RSS peaked at 5.17 GiB and DXGI local usage at 149.9 MiB. Median parser latency was 25.59 ms and P95 30.18 ms.
- The run matched the CPU receipt across all ten checked fields for 576/576. Counts were 172 keep, 263 reserve, 46 review and 95 reject. The two-session trial hit DirectML 80004005 and fell back to CPU. Four sessions remain rejected after an AMD driver process crash. Keep one GPU session plus bounded queue as the QC candidate. The product default remains CPU until that queue is integrated into the production worker.
- Added the reproducible `vision-gpu` extra and `requirements-windows-gpu.txt`. GPU telemetry and receipts remain private outside Git. No source selection semantics, commit or push was made.

### 31/12/2026 · GPU scaling follow-up

- One DirectML session with queue 32 and four internal threads completed 576/576 in 332.779 seconds. All 1,471 parser calls stayed on GPU and parity remained exact. Actual queue depth peaked at four, so the larger queue did not improve utilization.
- Two DirectML sessions with one thread each and spin-wait disabled suspended the GPU at call 53 with native `887A0005`. The run fell back for 1,420 calls and finished in 392.368 seconds. Reject multi-session scaling even when VRAM is available.
- The parser accepts batch 1. Keep one bounded session as the safe GPU candidate. Additional VRAM on the main target machine is not evidence that concurrent DirectML sessions are safe.

### 31/12/2026 · Production one-session GPU queue integrated

- Added a production DirectML parser service behind `CullingSettings.use_gpu`. The parent owns one bounded queue and one DirectML session. Parser failures latch the service and retry through CPU in the lane.
- Real 576 RAW production-path run completed 576/576 in 328.401 seconds versus 368.642 seconds CPU control. Telemetry recorded 1,462 GPU parser calls, zero fallback, queue depth four and no disabled latch. All ten receipt fields matched 576/576.
- Focused queue, pool, planner and admission tests passed 59. Default remains CPU. Multi-session DirectML remains rejected after native device suspension.

### 01/01/2027 - Local GPU build in dist

New profiles prefer GPU. Explicit false remains CPU. The standard DEV build
rejected uncommitted inputs. A local PyInstaller snapshot from the current
working files used the existing spec and pinned DirectML overlay. The local
report is deliberately ineligible for the multi-folder queue. No commit or push.

Verified x64 EXE SHA-256
`928a4fad7eb607040a72fe77a3533e3d3983758e802174daaa806784d992e768`,
four DirectML runtime files, both frozen GPU defaults, archive resources,
and shared model layout. 14 focused tests passed. A source-level probe ran
DirectML and retried the same input on CPU after an injected failure. GUI
and album inference from this unsigned EXE remain NOT_TESTED.

### 01/01/2027 - Standard GPU DEV build requested

Owner authorized a local commit and a new DEV_CANDIDATE using the shared
checkout models. No push. The old local snapshot lacks a valid DEV receipt.
Build with `build.cmd --gpu-runtime` and verify the resulting executable
and report against the commit with the multi-folder admission checks.
The cache test now compares explicit CPU and GPU settings. A queue test
covers both the new default and a persisted CPU override. Focused checks
passed 173 tests, including receipt rejection and admission. The environment
check passed. Use the new candidate's build-report.json for package status.
Native GUI and real-album checks on this build remain NOT_TESTED.

### 01/01/2027 · GPU preference, progress and per-run diagnostics

Migrate the global SQLite preference once when binding the catalog. A saved
CPU choice made after migration survives restart. Existing jobs and history
retain their inputs. Both single and queued analysis show completed face
parser activity, with per-child counters and sampled DirectML process memory.
A transport error disables the shared queue for subsequent requests so that
a retired lane cannot leave a late reply for its replacement.

149 focused tests passed. The migration changed only use_gpu on an in-memory
copy of the existing preferences. Two isolated source runs on the same three
RAW images matched decision snapshots. The GPU run logged ten successful
DirectML calls, zero fallback and a sampled 149.9 MiB peak. CPU mode logged
ten CPU calls and no GPU calibration. A synthetic transport failure after one
real GPU request produced two CPU results matching the reference across two
clients. These checks cover face crop inference only. Full album, GUI and
target hardware are NOT_TESTED for this change. DEV build evidence belongs
in the generated report. No push.

### 01/01/2027 · Chốt kết quả 576 RAW

[Đo hai lượt GUI](../2026-12-31-otis-performance-phase2.md#gui-tail-results)
từ mã nguồn sau khi tối ưu so khớp nền và ghi checkpoint. Bản cuối giảm
đoạn chờ sau khi chấm từ 57,982 còn 50,868 giây. Giữ nguyên 576 quyết định,
các phép so khớp và thứ tự. Đã kiểm tra hủy, thiếu tài nguyên và lỗi tạo
luồng trên fixture. 170 ca đạt, một lỗi cũ khi thay tệp cùng dung lượng
và khôi phục mtime. Chưa build EXE mới. Dự báo thời gian trên GUI vẫn chỉ
tính bước chấm ảnh.

### 01/01/2027 · Kiểm tra cuối và DINO

[Hai lượt xác nhận trên GUI](../2026-12-31-otis-performance-phase2.md#final-verification-and-dino-results)
dùng hồ sơ trống, DirectML, tắt Xác thực ảnh. Sau khi thêm dự phòng cho lỗi
mở phiên DINO và tạo luồng, thời gian chốt giảm từ 50,868 còn 40,107 giây.
Tổng thời gian 314,969 giây. Cả 576 ảnh khớp thứ tự và quyết định so với
mốc CPU và GPU. Phân vùng mặt dùng GPU 1.462 lượt, không chuyển về CPU.
300 ca đạt, còn lỗi cũ tại test_stream_checkpoint_writes.py dòng 48 khi
thay nội dung nhưng giữ dung lượng và mốc sửa tệp. Chưa build EXE mới
hay đo trên máy chính và bộ 3.000–5.000 ảnh.

### 01/01/2027 · Cài đặt sạch

[Setup 2](../2026-12-31-otis-performance-phase2.md#clean-install-regression--01012027)
sửa lỗi Type Mismatch khi tạo tên bản sao lưu. Đã thử tới trang xác nhận
cài đặt của gói fix1 và kiểm tra sao lưu bằng dữ liệu giả cách ly. Giữ
nguyên ứng dụng bc0152e, model và PDF hai trang. Chưa cài trên máy chính.
