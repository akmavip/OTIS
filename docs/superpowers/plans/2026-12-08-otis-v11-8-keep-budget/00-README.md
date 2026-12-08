# OTIS v11.8 — Ngân sách giữ ảnh theo loạt (Keep Budget) Implementation Plan

> **For agentic workers:** Thực thi inline theo superpowers:executing-plans (một agent, D011). Bước dùng checkbox `- [ ]`.

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 + 01, 02, 03, 06, 07; preflight theo `AGENTS.md`. Quy tắc chỉ dẫn chiếu, không chép lại.
**PLAN_CONTRACT_ACK=v1.1**
**Applicable decisions:**
- D001: một checkout duy nhất, nhánh `v9/update`.
- D002/D003: DEV_CANDIDATE dùng `repo/models`, tạo thư mục candidate mới, không đụng EXE gốc.
- D004: chủ nghiệm thu GUI 100%.
- D005: ngoại lệ EX-01.
- D006: ngoại lệ EX-02.
- D007: tính năng chọn ảnh mới được chủ duyệt. Không đổi ngưỡng lỗi, model, V10, ảnh đi bàn.
- D008: không HANDOFF.
- D009: toolchain/model đã ghim.
- D010: Source Impact Map.
- D011: một agent, chỉ test non-Qt có mục tiêu.
- D012: bảo vệ manual/merge/lịch sử.
- D013: checkpoint duy nhất = `PROGRESS.md`.
- D014: mỗi lỗi tối đa 1 lần tái hiện + 2 lần sửa.
- D015: commit local đúng phạm vi. Push chỉ khi chủ yêu cầu.
- D016: đọc contract trước khi làm.

**Spec:** `docs/superpowers/specs/2026-12-08-otis-keep-budget-design.md` (hướng C, chủ chọn 2026-12-08).

**Owner scope — AUTO-APPROVED 2026-12-08 (chủ: "Tự động duyệt phương án lần này vì nó đang là feature mới. Thực thi theo plan").**
- Ít duyệt có "Số ảnh giữ mỗi loạt" (mặc định 2) và trần đầu ra (mặc định 30%, mốc dưới 25% chỉ để báo).
- Mỗi loạt luôn giữ ≥1 tấm. Ảnh đi bàn được bảo vệ.
- Ảnh dư vào "Dự phòng" (tách khỏi Lỗi, khôi phục 1 click).
- Chạy lại sạch bộ 576 ảnh để có log mới và đánh giá hiệu quả.

**Ngoài phạm vi:**
- Ngưỡng lỗi, model, `decision_policy.py`, V10 proof, table coverage/toast, review quota.
- Chế độ Tự động/Thận trọng, Gu tùy chỉnh.
- Tự tính lại ngân sách sau sửa tay.
- Push code mới, HANDOFF.

**Baseline:** `v9/update` @ `362b6f6` (docs(v11.7) G5 receipt). Đã push lên `origin/v9/update` theo lệnh chủ trước khi lập plan (`6070181..362b6f6`, ahead 0). Untracked lúc lập plan: `1` (của chủ, không đụng) và `docs/superpowers/specs/` (spec của plan này).
**Build mode:** DEV_CANDIDATE (`build.cmd`, `dist/dev-candidate-<commit12>-<suffix>`, không có `models/` cạnh EXE).
**GUI/real-run:** chủ nghiệm thu GUI. AI chạy lượt fresh 576 theo EX-01/EX-02 và đọc log/DB.
**QA:** chỉ các node non-Qt trong `QA-MANIFEST.md`.
**Known blockers:** không có. DEV packager đã chạy ổn ở v11.7 G4 (candidate 1ef2362d72bb-7750-9749).

**Goal:** Đưa đầu ra Ít duyệt về khoảng 25–30% bằng cách nhận diện loạt, giữ ≤N tấm mỗi loạt, cắt theo trần %, đưa phần dư sang "Dự phòng".

**Architecture:**
- Module thuần `culling/keep_budget.py` chạy cuối `DuplicateService.apply_groups`, sau `apply_table_coverage`. Chỉ dùng bằng chứng đã lưu, không decode ảnh, không gọi model.
- Ghi marker `keep_budget_v1` cho từng ảnh và summary `keep_budget_summary_v1`.
- `core.policy_disposition` đọc marker: ảnh `keep` có role `reserve` thì thành `("reject","KEEP_BUDGET_RESERVE")`.
- UI thêm category `RESERVE` trong `ReviewFilterIndex` và nút "Dự phòng N".
- Cài đặt nằm trong namespace mới `keep_budget` của snapshot OTIS factory v4, lưu ở bảng `factory_keep_budget_v1`.

**Tech Stack:** Python 3.12 (interpreter ghim `build\eta-python\...`), PySide6 (UI, chủ test), pytest non-Qt.

## G1 findings (đã kiểm tra source và dữ liệu run [private-id], chỉ đọc bản sao)

- **G1-1:** V10 (`lean_selector_v10.py:apply_shoot_selector_v10`) ghi `target_min=25/target_max=30` nhưng không dùng. Nó chỉ bỏ ảnh khi có proof cặp. Ở run [private-id]: 1194 cặp, 352 cặp `BUDGET_HOLD`, giảm 3 ảnh. Đạt 427/576 = 74%.
- **G1-2:** Thứ tự cuối lượt trong `groups.py:apply_groups` (workflow 3, không provisional): evaluate → `apply_review_quota` → `apply_delivery_contexts` (V10) → `apply_table_coverage`. Ngân sách phải chạy sau cùng, để thấy disposition cuối, kể cả ảnh bàn được cứu.
- **G1-3:** Một nguồn disposition duy nhất: `core.policy_disposition` → `_policy_disposition_base` → `_table_coverage_disposition`. `record_outcome`, `disposition`, `primary_reason`, `indexed_photo` và export đều đi qua đây. Chèn ngân sách ở cuối `policy_disposition` là đủ để gallery, chi tiết, export và catalog thống nhất.
- **G1-4:** Gallery đếm qua `ReviewFilterIndex.counts[category]`, với category lấy từ `indexed_photo`. `GalleryFilterControls.refresh` dùng chung theo category. `PhotoGridModel.set_filter` có assert 4 giá trị. Thêm category `RESERVE` không làm vỡ consumer nào khác (đã grep `counts[`).
- **G1-5:** Export Đạt dùng `record_outcome(r) is True` và `eligible_keep_ids` (category KEEP), nên Dự phòng tự động không được xuất. Export "Ảnh lỗi ra riêng" (`keep=False`) sẽ gồm cả Dự phòng (xem PD-08).
- **G1-6:** Cài đặt:
  - `ProfileStore.snapshot(FACTORY, …, requested==4)` dựng `shoot_options` từ `factory_shoot_options_v4`.
  - `validate_decision_policy` không cấm khóa lạ nhưng phải validate khóa mới.
  - `factory_delivery_only` so sánh mọi khóa trừ `delivery_options/shoot_options`, nên phải trừ thêm `keep_budget`.
  - UI ở `desktop/profile_editor.py` (`SHOOT_FIELDS`, `fill`, `draft`, `reset`, `persist`, `describe_diff`).
- **G1-7:** Hiệu chỉnh loạt (bản sao catalog, script `scratchpad/cat/cal*.py`).
  - Ảnh liên tục theo thời gian. Ngắt khi khoảng cách > 45 giây, khi nền đổi mạnh (khoảng cách RGB trung bình `color_signature[:3]` > 80, mức p95 của ảnh liên tiếp), hoặc khi số chủ thể (`subject_context.face_ids`: 1/2/≥3) đổi ổn định 2 khung. Loạt dài > 180 giây bị chia tại khoảng nghỉ lớn nhất.
  - Kết quả: 142 loạt, sàn 148 (25.7%), cap 2 → 229 (39.8%), trần 30% → 172 (29.9%).
  - Trong mọi biến thể đã thử (gap 40–60 giây, span 150–240 giây), sau trần luôn là 172. Cách cắt loạt quyết định *tấm nào* được giữ, không quyết định *bao nhiêu*.
  - Hạn chế đã biết: sample_198–sample_278 bị tách đúng tại sample_277|sample_279. Đây là khoảng nghỉ lớn nhất (37.5 giây) trùng với đổi bố cục (màu 52). Mục tiêu "1 loạt" của spec không đạt tuyệt đối. Thay vào đó loạt này giữ khoảng 2–4 tấm thay vì 8 (PD-03).

## Proposed decisions (AI tự đề xuất — chủ duyệt; đã auto-approve theo lệnh chủ)

- **PD-01** Hook: `apply_keep_budget(records, settings, should_cancel)` gọi cuối `apply_groups` (không provisional, workflow 3). Marker cũ được xóa ở đầu `apply_groups` cùng `clear_delivery`. **Khuyến nghị: DUYỆT.**
- **PD-02** Phạm vi bật: snapshot có `keep_budget` và `keep_budget.enabled is True`. Chỉ OTIS factory, mode `less_review`, `delivery_selector_version == 4` mới có khóa này. Phiên/Gu cũ không có khóa nên không đổi khi mở lại. Lọc lại dùng snapshot của phiên đó. **Khuyến nghị: DUYỆT.**
- **PD-03** Thuật toán loạt theo G1-7. Mặc định `series_gap_s=45`, `series_max_span_s=180`, hai giá trị chủ chỉnh được. Ngưỡng nền 80 và độ bền chủ thể 2 khung là hằng số nội bộ (không mở UI). Ảnh không có giờ chụp tự thành 1 loạt. **Khuyến nghị: DUYỆT. Chủ soát chất lượng chọn ở G5.**
- **PD-04** Trong loạt:
  - Ứng viên = ảnh `keep` trước ngân sách.
  - Được bảo vệ (không bao giờ vào Dự phòng): override Giữ tay, `merge_protected`, ảnh có `table_coverage` hoặc `table_toast`.
  - Xếp hạng bằng `ranker.rank_group(..., editorial=True)` sẵn có, không thêm tiêu chí mới.
  - Nếu loạt không có ảnh bảo vệ: tấm #1 là sàn.
  - Tổng giữ ≤ `per_series_cap`, tính cả ảnh bảo vệ. Ảnh bảo vệ không bị cắt dù vượt cap.
  - **Khuyến nghị: DUYỆT.**
- **PD-05** Trần: `limit = floor(total * target_max_percent / 100)`, với `total` = số ảnh của phiên.
  - Nếu số Đạt > limit: cắt các tấm thêm (vị trí ≥2) theo thứ tự: vị trí lớn trước → giống tấm #1 nhất (phash Hamming nhỏ nhất) → độ nét tương đối thấp nhất → asset_id.
  - Không cắt sàn hay ảnh bảo vệ. Nếu vẫn vượt thì ghi `over_ceiling=True`.
  - Dưới `target_min_percent` thì chỉ ghi `below_min=True`, không bù ảnh.
  - **Khuyến nghị: DUYỆT.**
- **PD-06** Không tính lại sau sửa tay.
  - Giữ tay một ảnh Dự phòng: override thắng, ảnh thành Đạt.
  - Bỏ tay tấm #1: các tấm Dự phòng cùng loạt vẫn ở Dự phòng (chủ tự kéo về).
  - Lý do: không đụng các đường manual/undo (D012). **Khuyến nghị: DUYỆT.**
- **PD-07** "Dự phòng" là lý do `KEEP_BUDGET_RESERVE` (action `reject` trong core) cộng với category gallery `RESERVE` riêng, nút "Dự phòng N" (ẩn khi 0). Không thêm trạng thái thứ 4 vào core. **Khuyến nghị: DUYỆT.**
- **PD-08** Catalog/lịch sử/thông báo (`session_catalog.rejected`, `history_dialog`, `notification_snapshot`) vẫn đếm Dự phòng trong "Lỗi". Export "Ảnh lỗi ra riêng" gồm cả Dự phòng. Lý do: không đổi schema catalog hay luồng transfer trong v11.8. Dòng trạng thái kết thúc lọc có ghi số Dự phòng. **Khuyến nghị: DUYỆT. Có thể tách ở bản sau nếu chủ muốn.**
- **PD-09** Cài đặt mới `keep_budget`: `enabled` (mặc định True), `per_series_cap` 1–10 (2), `target_max_percent` 5–100 (30), `target_min_percent` 1–100 (25, phải ≤ max), `series_gap_s` 10–180 (45), `series_max_span_s` 30–900 (180, phải ≥ gap).
  - Bỏ ô "ảnh đi bàn tối thiểu 90%" của spec vì bản này bảo vệ 100% ảnh bàn đang Đạt (YAGNI).
  - Các cap cũ V10 giữ nguyên, nhãn thêm hậu tố "(V10)".
  - **Khuyến nghị: DUYỆT.**
- **PD-10** Đo đạc: `timing.mark("KEEP_BUDGET_SUMMARY", …)` ghi số loạt, sàn, bảo vệ, thêm, dự phòng (cap/trần), Đạt trước/sau, %, cờ, elapsed_ms. Không log tên file hay đường dẫn. **Khuyến nghị: DUYỆT.**

## Exceptions recorded (đã auto-approve theo lệnh chủ)

- **EX-01 (D004/D005):** AI chạy fresh 576 qua `MainWindow` thật (offscreen, `fresh=True`, đủ model như UI), dùng driver theo mẫu `run576-v117/driver.py`, thư mục `run576-v118`. Chủ vẫn nghiệm thu GUI.
- **EX-02 (D006):** trước lượt chạy, *move* toàn bộ `sessions-v3.db*`, `analysis-checkpoints.db*`, `analysis-fresh-*.db*` sang `mcp-workspace/backup-20261208-v118`. Nghĩa là xóa sạch lịch sử lọc, thông báo (`otis_notifications`) và cài đặt Gu đã lưu trong `sessions-v3.db`, để lượt chạy dùng mặc định factory. Không đụng ảnh gốc, `thumbnails/`, `general-settings.ini`, `perf-profile.json`, `manual_overrides-v3.json`. Khôi phục = move ngược lại.

## Gates

- **G0 Preflight** — DONE khi lập plan: đọc AGENTS + contract 00–07, baseline như trên, push cũ theo lệnh.
- **G1 Impact** — DONE: `01-SOURCE-IMPACT-MAP.md` + G1 findings.
- **G2 Implement** — Task 1–4 dưới đây, đúng file trong impact map.
- **G3 Lean verify** — `QA-MANIFEST.md`.
- **G4 Build** — DEV_CANDIDATE theo 03. Đọc lại build-report (`PACKAGE_CONTENTS_VERIFIED`, `SHARED_CHECKOUT`, không có `models/`).
- **G5 Run + owner** — EX-02 → EX-01 → báo cáo `run576-v118/REPORT-576-V118.md` (số liệu, so với [private-id], mẫu loạt, thời gian). Chủ làm checklist GUI.
- **G6 Delivery** — commit local. Không push, không handoff trừ khi chủ yêu cầu.

## Review Focus (dễ hỏng nhất, mỗi dòng có test ở task sở hữu)

1. Loạt mà mọi ảnh Đạt đều được bảo vệ (ảnh bàn hoặc giữ tay): không ảnh nào vào Dự phòng, sàn không bị đếm hai lần → Task 1 `test_protected_only_series`.
2. Ảnh thiếu giờ chụp / `phash` / `color_signature`: không lỗi, ảnh thành loạt riêng và được giữ → Task 1 `test_missing_clock_and_hash`.
3. Trần thấp hơn sàn: giữ đủ sàn, `over_ceiling=True`, không cắt sàn → Task 1 `test_ceiling_below_floor`.
4. Mở lại snapshot cũ không có `keep_budget`, hoặc ngân sách tắt: disposition giống hệt trước → Task 2 `test_disabled_or_absent_is_identity`.
5. Giữ tay một ảnh Dự phòng: thành Đạt, không bị ngân sách che → Task 2 `test_manual_keep_beats_reserve`.

---

### Task 1: Thuật toán ngân sách (`culling/keep_budget.py`)

**Files:** Create `src/otis_culling/culling/keep_budget.py`. Test `tests/test_keep_budget_logic.py` (non-Qt, fake record theo mẫu `tests/test_table_coverage_logic.py`).

**Interfaces — Produces:**
- `KEY = "keep_budget_v1"`, `SUMMARY_KEY = "keep_budget_summary_v1"`, `REASON = "KEEP_BUDGET_RESERVE"`.
- `budget_options(policy: dict | None) -> dict | None`: trả về options đã validate nếu `enabled`, ngược lại `None`.
- `clear_keep_budget(record) -> None`.
- `build_series(records: list, gap_s: int, max_span_s: int) -> list[list]`: chỉ nhận record có `policy_result`, sắp theo `(capture seconds | None→cuối, tên file)`.
- `apply_keep_budget(records: list, settings, should_cancel=None) -> dict | None`: trả summary hoặc `None` khi tắt. Luôn xóa marker cũ trước.
- `is_reserve(decision, quality) -> bool`: core dùng hàm này. Điều kiện: marker version 1, role `reserve`, `decision.override is None`, không `merge_protected`.
- `budget_status(records) -> str`: chuỗi trạng thái "Ngân sách: Đạt X/Y (Z%) · Dự phòng N[ · vượt trần do phủ loạt][ · dưới mốc]", rỗng nếu không có summary.

**Marker shape:** `{"version":1,"role":"keep"|"reserve"|"protected","series_id":str,"position":int,"cause":"CAP"|"CEILING"|None,"anchor_id":str|None,"anchor_name":str|None}`.
**Summary:** `{"version":1,"series":int,"floor":int,"protected":int,"extras_kept":int,"reserved_cap":int,"reserved_ceiling":int,"keep_before":int,"keep_after":int,"denominator":int,"target_min":int,"target_max":int,"over_ceiling":bool,"below_min":bool,"per_series_cap":int,"elapsed_ms":float}`.

- [ ] **Step 1: Viết test lỗi trước.** Các test:
  - `test_series_split_rules`: gap 46 giây ngắt; 44 giây không ngắt; nền đổi 81 ngắt; 1→2 chủ thể kéo dài 2 khung thì ngắt, 1 khung lẻ thì không; loạt 200 giây chia tại khoảng nghỉ lớn nhất.
  - `test_cap_and_floor`: loạt 5 ảnh Đạt, cap 2 → giữ #1, #2 theo rank, 3 ảnh reserve với `cause CAP`.
  - `test_ceiling_trims_extras_most_similar_first`: 3 loạt × 2 ảnh, total 10, trần 40% = 4 → cắt 2 tấm #2, tấm giống #1 nhất bị cắt trước.
  - `test_protected_only_series`.
  - `test_missing_clock_and_hash`.
  - `test_ceiling_below_floor`.
  - `test_review_and_reject_untouched`: ảnh review/reject không nhận marker reserve.
  - `test_disabled_clears_markers`: marker cũ bị xóa khi tắt.
- [ ] **Step 2:** Chạy `pytest tests/test_keep_budget_logic.py -q` → FAIL (ImportError).
- [ ] **Step 3: Cài đặt module.**
  - Disposition trước ngân sách = `core.policy_disposition` sau khi đã `clear_keep_budget`.
  - Xếp hạng: `ranker.rank_group(members, settings, editorial=True)`. Ảnh không có trong kết quả xếp cuối theo `(-sharpness, asset_id)`.
  - "Giống #1" = 256 − Hamming(`phash`). Thiếu phash coi là 0.
  - Độ nét tương đối = `sharpness / anchor.sharpness` (cùng metric của RankedPhoto, nếu không có thì 1.0).
  - Có `check(should_cancel)` trong vòng lặp.
  - Gọi `timing.mark("KEEP_BUDGET_SUMMARY", **summary)`.
  - Summary đặt trên record đầu tiên (theo thứ tự đầu vào).
- [ ] **Step 4:** Chạy lại → PASS.

### Task 2: Disposition + cài đặt (core, settings, profiles)

**Files:**
- Modify `src/otis_culling/core.py` (`policy_disposition`).
- Modify `src/otis_culling/domain/settings.py` (thêm `KEEP_BUDGET_DEFAULTS`, `validate_keep_budget_options`, gọi trong `validate_decision_policy`).
- Modify `src/otis_culling/otis_profiles.py` (`ProfileStore.snapshot` nhánh v4, `save_factory_delivery` v4, `factory_delivery_only`).
- Modify `src/otis_culling/culling/groups.py` (`apply_groups`: clear ở đầu, gọi `apply_keep_budget` ở cuối).
- Test: thêm vào `tests/test_keep_budget_logic.py`.

**Interfaces — Consumes:** Task 1. **Produces:** `snapshot["keep_budget"]` (dict theo PD-09); `KEEP_BUDGET_DEFAULTS`.

- [ ] **Step 1: Viết test.**
  - `test_disabled_or_absent_is_identity`: profile không có `keep_budget` → `policy_disposition` không đổi dù có marker reserve.
  - `test_reserve_disposition`: marker reserve + keep → `("reject","KEEP_BUDGET_RESERVE")`.
  - `test_manual_keep_beats_reserve`.
  - `test_validate_keep_budget`: phạm vi, ràng buộc min ≤ max, gap ≤ span, chỉ cho selector 4.
  - `test_factory_snapshot_v4_has_keep_budget_defaults`: `ProfileStore` trên sqlite `:memory:` với `enable_shoot_v4=True` → `snapshot("otis","less_review")["keep_budget"] == KEEP_BUDGET_DEFAULTS`. Sau `save_factory_delivery` với cap 3, đọc lại được 3. `factory_delivery_only` vẫn True khi chỉ đổi `keep_budget`.
- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3: Cài đặt.**
  - Core: `policy_disposition` gọi `is_reserve` *sau* `_table_coverage_disposition`, chỉ khi action == `keep` và profile `delivery_selector_version == 4`.
  - Bảng `factory_keep_budget_v1(slot=1, payload)`: tạo và chèn mặc định khi thiếu, validate khi đọc.
  - `validate_decision_policy`: `keep_budget` chỉ hợp lệ khi `delivery_selector_version == 4`.
- [ ] **Step 4:** Chạy → PASS. Chạy fence `tests/test_table_coverage_logic.py -q` → PASS.

### Task 3: UI (gallery "Dự phòng", chi tiết, cài đặt, dòng trạng thái)

**Files:**
- `src/otis_culling/desktop/review_filters.py`: `indexed_photo` category `RESERVE`, `QUICK_FILTERS["RESERVE"]=()`, `LABELS`, `MEANINGS`.
- `src/otis_culling/desktop/issue_presentation.py`: `DELIVERY_LABELS`, verdict "Dự phòng".
- `src/otis_culling/desktop/detail_decision.py`: dòng "Dự phòng · Dư so với ngân sách. Đã giữ <anchor_name>".
- `src/otis_culling/photo_grid.py`: `set_filter` cho phép `RESERVE`; nhánh dự phòng của `matches_outcome` khi không có index.
- `src/otis_culling/desktop/otis_shell.py`: `window.reserve_btn` segment compact, vòng lặp `filters()`.
- `src/otis_culling/app.py` (`_refresh_counters`): nút Dự phòng (ẩn khi 0), nối `budget_status` vào dòng trạng thái.
- `src/otis_culling/desktop/profile_editor.py`: `KEEP_BUDGET_FIELDS` + checkbox. Chỉ hiện khi `"keep_budget" in original`. Cập nhật `fill/draft/reset/persist/describe_diff`, đổi nhãn "Mục tiêu đầu ra", hậu tố "(V10)" cho cap cũ.

**Interfaces — Consumes:** `REASON`, `is_reserve`, `budget_status`, `KEEP_BUDGET_DEFAULTS`.

- [ ] **Step 1: Test non-Qt.** `test_indexed_photo_reserve_category`: record reserve → `indexed_photo(r).category == "RESERVE"`; `ReviewFilterIndex` đếm `RESERVE` riêng, không cộng vào `REJECT`.
- [ ] **Step 2:** Cài đặt các file trên. Phần widget chỉ kiểm bằng `py_compile`, không test Qt (D004/D011). Chủ nghiệm thu.
- [ ] **Step 3:** `pytest tests/test_keep_budget_logic.py -q` → PASS.

### Task 4: Verify, commit, build, chạy

- [ ] `py_compile` các file Python đã đổi, `git diff --check` → exit 0.
- [ ] Commit local: `feat(v11.8): keep budget per series + Dự phòng` (chỉ file trong impact map + test + plan/spec).
- [ ] G4 build DEV theo `QA-MANIFEST.md` → ghi receipt vào `PROGRESS.md`, commit docs.
- [ ] G5: EX-02 backup/move → driver `run576-v118` chạy nền → đọc log và DB → `REPORT-576-V118.md` → ghi `PROGRESS.md`, commit docs.
