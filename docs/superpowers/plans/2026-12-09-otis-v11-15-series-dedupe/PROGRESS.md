# v11.15 PROGRESS (checkpoint duy nhất, D013)

PLAN_CONTRACT_ACK=v1.1 · D001–D007, D009–D016 · Build mode DEV_CANDIDATE · Nhánh `v9/update` · Baseline `add32f5` (sạch, ahead 6 so với origin).

- [x] G0 Preflight: DONE 2026-12-09. Đã đọc AGENTS.md và contract 00, 01, 02, 03, 04, 06, 07 trong phiên này; đã xem plan v11.14 làm mẫu. Git `v9/update` @ `add32f5`, sạch.
- [x] G1 Impact: DONE 2026-12-09. `01-SOURCE-IMPACT-MAP.md`; G1 findings và mô phỏng nằm trong 00-README.
- [x] Owner approval: APPROVED 2026-12-09, chủ: "Duyệt, làm luôn".
- [x] G2 Implement (Task 1–4): DONE 2026-12-09.
  - File đã đổi: `domain/settings.py`, `otis_profiles.py`, `culling/keep_series.py` (mới), `culling/keep_budget.py`, `core.py`, `desktop/detail_decision.py`, `desktop/profile_editor.py`; test `tests/test_keep_series_logic.py` (mới) và 3 file fence factory.
  - **Ruling — gu tự tạo:** gu tự tạo không mang `keep_budget`. `ProfileStore.snapshot` dựng gu tự tạo với `include_delivery=False`; chỉ factory `less_review` có ngân sách. Vì vậy câu "editor nâng v4 → v5 khi lưu" trong PD-01 không cần làm. Editor giữ nguyên version đang lưu (2–5); factory trả v5. Nếu sai: gu tự tạo có ngân sách v4 sẽ vẫn chạy thuật toán v3.
  - **Ruling — 5 test fence factory:** đổi kỳ vọng v4 → v5 (`series_cap` 2, bỏ `session_cap`), không đổi luật:
    - `test_factory_v4_seeds_from_v2_then_v1`
    - `test_factory_v4_seeds_from_v3_once`
    - `test_factory_snapshot_v4_has_keep_budget_defaults`
    - `test_factory_v2_migrates_targets_from_v1`
    - `test_factory_delivery_only_allows_keep_budget_v2` (vẫn qua, không phải sửa)
  - **Ruling — chữ lọc "Dự phòng":** chú thích trong `review_filters.MEANINGS["KEEP_BUDGET_RESERVE"]` để nguyên. Chữ này chung cho mọi version, nằm ngoài impact map (D010). Nếu sai: tooltip bộ lọc vẫn nhắc "phiên chụp / trần".
  - **Ruling — bộ xếp hạng có sẵn:** `_default_rank` → `portrait_rank.row_pose_penalties` → `moments._read_preview` vốn đọc ảnh xem trước từ file nguồn để chấm tư thế; v3 cũng gọi đường này. Code mới của v5 (màu, SFace) không đọc ảnh gốc; bộ xếp hạng không đổi (ngoài phạm vi). EX-01 đo được bộ xếp hạng chiếm 5,2 / 8,8 s ở [dataset].
- [x] G3 Lean verify: DONE 2026-12-09.
  - `py_compile` 11 file OK; `git diff --check` sạch; xuống dòng LF, CR=0 ở mọi file đã đổi và mới (đếm byte; như HEAD).
  - `pytest tests/test_keep_series_logic.py`: 20 passed (B1, B2, N1–N6, chữ UI, tóm tắt).
  - Fence (keep session/budget v1–v4, editorial disposition, V10 lean, phase2 contracts) + test mới: 109 passed, 4 subtests. Trước khi đổi kỳ vọng factory: 4 failed đúng như dự kiến.
  - Fence thêm (refilter / preview / snapshot): `test_v10_preview_store`, `test_cached_reclassification`, `test_review_only_cached_settings`, `test_reclassification_snapshot_persistence`: 16 passed.
    - `test_reclassification_dispatch_snapshot::test_cancelling_verified_preview_stops_at_the_current_pair` FAIL. Đây là test Qt, nằm ngoài manifest. Nó lỗi ngay ở dữ liệu mẫu (`burst_gap_s` ngoài 1..4 trong `validate_decision_policy` params), trước khi chạm tới ngân sách → không liên quan v11.15, ghi lại để biết.
- [x] Task 5 EX-01: DONE 2026-12-09 (receipt dưới).
- [x] G4 Build DEV: BUILD_PASS 2026-12-09 — `dist/dev-candidate-b945b57f7913-6388-8248`, source `[private-id]`, PACKAGE_CONTENTS_VERIFIED, DEV_CANDIDATE, SHARED_CHECKOUT (`../../models`), không có `models/` cạnh EXE, exe_sha256 `[private-id]…`, native_gui_smoke NOT_RUN.
- [ ] G5 Owner GUI + real run — lượt chạy thật của chủ 2026-12-09 đã được AI đọc (REAL_RUN OBSERVED, xem receipt G5); GUI acceptance chưa được chủ xác nhận; hiệu quả: phát hiện gộp quá tay, chờ chủ quyết hướng sửa.

Statuses: CODE_COMPLETE · TARGETED_LOGIC_PASS (20 mới + 109 fence) · EX-01 replay OBSERVED · BUILD_PASS · GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED (lượt chạy thật của chủ) · PERFORMANCE_NOT_TESTED (lượt chạy thật).

## Receipts

- (G1) Chẩn đoán và mô phỏng V1/V2: `%USERPROFILE%\Desktop\mcp-workspace\dup-sim-20261209\` (`REPORT.md`, `series_img*.json`, `scripts/`).
  - Dữ liệu: bản sao chỉ đọc của `sessions-v3.db`, `analysis-checkpoints.db`, `analysis-fresh-[private-id]….db`; ảnh gốc [dataset] chỉ đọc.
  - V2 (6 căn cứ): [dataset] 389→319, [dataset] 225→201, [dataset] 73→40.
  - Bỏ SFace chỉ làm đổi 10/6/0 ảnh.
  - Phủ preview V10 trên ứng viên: [dataset] 149/174, [dataset] 573/648.
- (EX-01) Script `ex01_replay.py` trong scratchpad `%USERPROFILE%\AppData\Local\Temp\claude\s\061927308523\scratchpad\`, chạy trên code working tree sau G3.
  - Đầu vào: `SessionCatalog.load_run_snapshot_readonly` trên **bản sao** catalog + `kb.apply_keep_budget` (gu v5, `series_cap` 2) với `identity = SimpleNamespace(connection=<bản sao checkpoint, mode=ro>)`. Không thumbnail → chỉ dùng preview V10; SFace chỉ cache.
  - Bộ xếp hạng có sẵn có đọc ảnh nguồn (chỉ đọc, xem ruling).

  | Album (run) | Đạt trước → v5 | Series (nhiều ảnh) | MOMENT / SERIES | Preview / thiếu | Thời gian | Khớp mô phỏng V2 |
  |---|---|---|---|---|---|---|
  | [dataset] (`[private-id]`) | 389 (23,0%) → 313 (18,5%) | 263 (131) | 175 / 154 | 567 / 75 | 8,5 s | 308 chung, 11 chỉ sim, 5 chỉ app |
  | [dataset] (`[private-id]`) | 225 (17,0%) → 199 (15,1%) | 176 (89) | 180 / 58 | 417 / 20 | 8,1 s | 196 chung, 5 / 3 |
  | [dataset] (`[private-id]`) | 73 (15,4%) → 39 (8,2%) | 25 (14) | 63 / 72 | 149 / 25 | 1,3 s | 34 chung, 6 / 5 |

  - **B3 — kết quả:**
    - Nâng ly sample_292–sample_283: 9 → 4 (sample_292, sample_282, sample_297, sample_283).
    - Cô dâu sample_293–sample_287: 52 → 28.
    - [dataset]: sample_245/sample_256 → 1 (sample_256); sample_246 (series 0105) ≠ sample_241 (series 0110); sample_248/11/12 → 1; sample_242/sample_253 → 1 và giữ sample_263; sample_060/sample_061 → 1.
    - sample_247 + sample_265 vẫn 2 (ảnh bàn tiệc được bảo vệ, giới hạn đã biết).
    - sample_258–sample_271: 20 → 9 (sample_257 vào Dự phòng `SERIES`).
  - `over_ceiling` = False cả 3 album; `below_min` = True (chỉ cảnh báo).
  - So với `session_ms` 45–63 s của v3, toàn bộ ngân sách v5 mất 1,3–8,5 s. Đây là đo trên bản sao, chưa phải lượt chạy thật.
- (G5) Lượt chạy thật của chủ trên EXE `b945b57` (exe_sha256 `[private-id]…`), AI đọc log `diagnostics/v9-*.jsonl` và một **bản sao** `sessions-v3.db` (script `live_check.py`, `live_span.py`, `live_moment.py`, `live_sheet.py` trong `mcp-workspace\dup-sim-20261209\`).

  | Album (run, loại) | Đạt | Series lớn nhất | MOMENT / SERIES | Look thiếu | Ngân sách |
  |---|---|---|---|---|---|
  | [dataset] (`[private-id]`, Lọc lại gen 1) | 316 / 1689 (18,7%) | 68 ảnh, 785 s, giữ 3 | 175 / 153 | 70 / 650 | 8,7 s |
  | [dataset] (`[private-id]`, Phân tích mới gen 7) | 200 / 1321 (15,1%) | 40 ảnh, 424 s, giữ 3 | 180 / 57 | 0 / 438 | 7,8 s |
  | [dataset] (`[private-id]`, Lọc lại gen 4) | 39 / 474 (8,2%) | 61 ảnh, 402 s, giữ 3 | 64 / 73 | 23 / 176 | 1,2 s |

  - Khớp EX-01 (313/199/39). Các ca B3 cho kết quả như replay.
  - **Phát hiện 1, gộp quá tay:** series = cùng người + cùng phông + cùng trang phục, nối liền 7–13 phút. Trong đó có nhiều tư thế/khung hình khác nhau: ngồi, toàn thân, nửa người, cận mặt, có quạt, ảnh ngang. Allowance chỉ 2–3 ảnh nên cả tư thế bị mất. Kiểm tra bằng mắt (`sample_294.jpg`, `sample_295.jpg`, `sample_296.jpg`): [dataset] mất trọn tư thế cầm quạt và ảnh ngang; [dataset] mất trọn loạt cận mặt có voan; [dataset] có khoảng 7 tư thế, chỉ giữ 3. Riêng các series ≥10 ảnh: 341 ảnh → giữ 36.
  - **Phát hiện 2, MOMENT theo DINO không giới hạn thời gian:** DINO ≥0.90 một mình đã đủ gán MOMENT cho ảnh cách 30–95 s, có tư thế khác (sample_298 cầm quạt ~ sample_299 không quạt, DINO 0,91). [dataset]: 47/64 MOMENT do DINO; 14 ảnh cách >30 s. MOMENT do thời gian ≤4 s một mình cũng gom được ảnh khác hẳn (pHash >90): 21 / 16 / 2 ảnh.
  - **Phát hiện 3, log:** lượt Lọc lại không ghi `KEEP_BUDGET_SUMMARY` vào diagnostics jsonl (chỉ `RUN_COMMITTED`); summary chỉ có trong catalog. Lượt Phân tích thì có.
  - **Phát hiện 4, độ phủ:** khi Lọc lại, preview V10 thiếu 70 ảnh ([dataset]) và 23 ảnh ([dataset]) → các ảnh này đứng riêng và được giữ. Lượt Phân tích mới đọc thumbnail đủ 437/438.
  - Thời gian lượt Phân tích [dataset]: 444 s. Riêng finalize 80 s, trong đó V10 delivery 48,8 s và ngân sách v5 7,8 s.
