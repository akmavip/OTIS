# v11.12 PROGRESS (checkpoint duy nhất, D013)

PLAN_CONTRACT_ACK=v1.1 · D001–D004, D007, D009–D016 (+ D005/D006 chỉ theo EX-01/EX-02 nếu duyệt) · Build mode DEV_CANDIDATE · Nhánh `v9/update` · Baseline `2d48e19`.

- [x] G0 Preflight: DONE 2026-12-08.
  - Đọc AGENTS.md, contract 00, 01, 02, 03 (phần định nghĩa và DEV), 04, 06, 07.
  - Git `v9/update` @ `2d48e19`, ahead 14 / behind 0, untracked `1` (không đụng).
  - Tooling build không đổi kể từ `bd43134`; BUILD_PASS gần nhất ở `153eb99`.
- [x] G1 Impact: DONE 2026-12-08. `01-SOURCE-IMPACT-MAP.md` + G1 findings và mô phỏng trong 00-README.
- [x] Owner approval: APPROVED 2026-12-08, chủ: "Duyệt, triển khai" (PD-01..PD-12, EX-01, EX-02).
  - Ruling: không tạo worktree/ledger `.superpowers/sdd` của skill executing-plans — D001 (không worktree) và D013 (một checkpoint) mạnh hơn; PROGRESS.md là ledger — nếu sai: chỉ mất khả năng resume bằng script của skill.
  - Ruling: review cuối là self-review của agent chính (D011, không tự spawn subagent) — yếu hơn reviewer độc lập; chủ quyết có cần review thêm không.
- [x] G2 Implement (Task 1–3): DONE 2026-12-08.
  - Task 1: complete — `keep_session.py` mới; TDD RED (module thiếu) → GREEN `pytest tests/test_keep_session_logic.py` 10 passed.
  - Task 2: complete — `keep_budget` v3 (`KEY3`/`SUMMARY_KEY3`, `_collect_vectors`, `_session_pass`, v2/v3 dùng chung `_apply_v2`), `groups.py` truyền `identity_run`, `core.py` khóa v3, settings `KEEP_BUDGET_DEFAULTS_V3`, factory bảng `factory_keep_budget_v3` seed v2 → v1. RED 7 fail → GREEN 17 passed.
  - Task 3: complete — câu SESSION trong `detail_decision`, `MEANINGS`, profile editor giữ version 2/3 (mặc định v3). RED 1 fail (`test_detail_text_v3_session`) → GREEN.
  - Task 2: Ruling: sửa 3 kỳ vọng fence cũ (`test_validate_keep_budget_v1_and_v2_shapes` dùng version 4 làm giá trị sai thay cho 3; `test_factory_v2_migrates_targets_from_v1` và `test_factory_snapshot_v4_has_keep_budget_defaults` mong version 3) — PD-09 đã duyệt làm version 3 hợp lệ và factory chuyển sang v3; hành vi được chốt (v1 → mốc mới, bảng cũ không bị ghi) giữ nguyên — nếu sai: chỉ là kỳ vọng test, không đổi code chạy.
  - Task 2: Ruling: `solo_cap`/`duo_cap` đọc thẳng `decision_policy["shoot_options"]` + `validate_shoot_options`, sai thì về `SHOOT_DEFAULTS` — `otis_profiles.shoot_options()` validate cả policy, ném lỗi với policy rút gọn; với snapshot thật hai cách cho cùng giá trị V10 dùng — nếu sai: phiên dùng cap mặc định 1/2.
  - Task 2: Ruling: `identity_cache_hits`/`identity_new` đếm theo số vector (chênh lệch số dòng bảng cache trước/sau), không theo khung — IdentityRun READ_ONLY, không trả cờ hit/new; chỉ là số chẩn đoán — nếu sai: lệch số log, không ảnh hưởng chọn ảnh (cache tràn MAX_ROWS có thể làm `identity_new` thấp hơn thật).
  - Task 2: Ruling: B1 ("mỗi cảnh ≥1 Đạt") áp cho phiên có ≤6 cảnh; phiên >6 cảnh theo PD-06 (trần 6/phiên, ưu tiên cảnh đông) — PD-06 là luật cụ thể đã duyệt; mô phỏng G1 tối đa 6 cảnh/phiên — nếu sai: phiên rất dài có cảnh nhỏ 0 Đạt, chủ bấm Giữ.
  - Targeted: `pytest tests/test_keep_session_logic.py` + 5 fence → 87 passed, 4 subtests passed; `py_compile` 9 file OK; `git diff --check` sạch; file đã sửa đều LF.
- [x] G3 Lean verify: DONE 2026-12-08 — receipts ở G2 (87 passed, py_compile, diff --check, LF). Final review: self-review (no subagent tool, D011) trên 5 mục Review Focus — đều có test pass; không có lỗi Critical/Important.
  - Final: minor (deferred): ảnh mốc (anchor) của dòng "Cùng phiên chụp với …" có thể bị trần cắt sau đó, câu vẫn nhắc tên nó (giống SIMILAR ở v2).
- [x] G4 Build DEV: BUILD_PASS 2026-12-08 — `dist\dev-candidate-2a2859a27f67-27554-8581\OTIS_CULLING.exe`, build-report `PACKAGE_CONTENTS_VERIFIED`, `DEV_CANDIDATE`, `SHARED_CHECKOUT`, không có `models/` cạnh EXE, exe_sha256 `[private-id]…18ff`.
- [x] G5 Run (AI phần EX): DONE 2026-12-08 — báo cáo `mcp-workspace\run1689-v1112\REPORT-1689-V1112.md`. Owner GUI: PENDING.
  - EX-02: `sessions-v3.db` + `analysis-fresh-2c2b….db` → `backup-20261208-v1112`.
  - EX-01: run `[private-id]` PASS 1689/1689, Đạt 414 (24,5%, dưới mốc), Dự phòng 236 (167 trùng + 69 SESSION), 8 phiên / 23 cảnh, `session_ms` 95 676 (lạnh, 383 vector mới).
  - B1 33 Đạt (81 trước), B2 6/5/2, B3 0 SESSION, B4 như v11.11, B5 13/216, B6 SESSION 69 = 69 trùng từng ảnh (Lọc lại qua `refilter_saved_run`, `session_ms` 376), B7 5 Đạt. N1–N3, N5 ✅; N4 chỉ test.
  - G5: Ruling: B2 chấm theo thành viên phiên (6 Đạt), không theo khoảng số ảnh (8 Đạt, thêm 2 ảnh UNKNOWN sample_158/sample_161) — PD-02/N1 cấm cắt ảnh UNKNOWN — nếu sai: phải nới luật UNKNOWN, mâu thuẫn yêu cầu của chủ.
  - Finding (ngoài phạm vi, V10 READ_ONLY): Lọc lại cache-only V10 xét 0 cụm (lượt mới 17) → Đạt 414 → 413, 22 ảnh đổi; A4 thành sample_242 + sample_273 (sample_263 vào Dự phòng), A2 sample_261 thành cùng khoảnh khắc. Tập SESSION không đổi. Chưa kiểm có từ v11.11 không.
    - Điều tra (chủ yêu cầu): V10 cố ý trả `FRESH_REQUIRED` khi identity `cached_only` (`lean_pair_v10.background_pair`, có từ `7daf35a` 2026-12-02, luật v9-r3 "Lọc lại không decode/không dùng bằng chứng cũ") → mọi Lọc lại trên run V10 mất 19 ảnh V10 thả (log: deep_attempts 0, FRESH_REQUIRED 2538). sample_261: lượt mới dùng `streamed_scenes` (v11.7 `faecd2c`), Lọc lại dựng cảnh một lần → so với ảnh khác (VARIANT với sample_274 → MOMENT với sample_241/sample_260), khả năng cao, chưa chứng minh bằng chạy thử. Không do v11.12. Hướng sửa cần plan mới + chủ duyệt.
- [x] G6: `g1_vectors.json` đã xóa; commit docs local; không push, không handoff.

Statuses:
- CODE_DONE · TARGETED_LOGIC PASS (87) · BUILD_PASS (`2a2859a`).
- GUI_PENDING_OWNER · REAL_RUN_EFFECTIVENESS PASS (EX-01, AI) · PERFORMANCE_NOT_TESTED (chỉ số đo quan sát).

## Receipts

- (G1 2026-12-08) Dữ liệu đọc: bản sao catalog `mcp-workspace\run1689-v1111\catalog-copy\sessions-v3.db` (run `[private-id]`); trace `%LOCALAPPDATA%\OTIS_CULLING\diagnostics\v9-[private-id].jsonl`.
- (G1) Spike SFace ngoài app, chỉ đọc ảnh `[dataset]`, dùng YuNet + SFace trong `models/`, cắt mặt theo `SFaceAdapter.vector`.
  - 621 ảnh SOLO/DUO, 775 mặt, 80 thiếu vector, 167 s (gồm decode bằng script).
  - Script và kết quả trong scratchpad `%USERPROFILE%\AppData\Local\Temp\claude\s\451324073293\scratchpad\`: `sface_spike.py`, `g1_vectors.py`, `g1_sim.py`, `g1_sim2.py`, `g1_vectors.json` (vector, xóa ở G6), `sheet_1230.jpg`, `sessions.jpg`, `faces_2530.jpg`.
- Quyết định chủ 2026-12-08 (trong phiên):
  - 1–2 ảnh mỗi người mỗi chỗ;
  - luật áp cho cả app, phải tránh conflict với ảnh in, tượng, mặt mờ, người nền;
  - bỏ "cô dâu nhiều hơn" khỏi plan này;
  - dùng lại roster + `solo_cap`/`duo_cap`, không đồ thị toàn album.
