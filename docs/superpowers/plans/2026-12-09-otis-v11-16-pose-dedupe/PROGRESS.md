# v11.16 PROGRESS (checkpoint duy nhất)

PLAN_CONTRACT_ACK=v1.1 · D001–D007, D009–D016 · Build mode DEV_CANDIDATE · nhánh `v9/update`, baseline `afeff17`.

- [x] G0 Preflight 2026-12-09: đã đọc AGENTS.md + contract 00–04, 06, 07; Git sạch trừ receipt G5 v11.15 (của AI); packager `build.cmd` như v11.15.
- [x] G1 Impact: `01-SOURCE-IMPACT-MAP.md`.
- [x] Owner approval: tự duyệt ("Tự động duyệt phương án lần này vì nó đang là bản vá thôi").
- [x] G2 Task 1–3: code commit `faa1b6f` (settings, profiles, editor, detail text, keep_series, keep_budget, core, timing + tests).
- [x] G3 Verify lean: py_compile PASS (13 file); `git -c core.whitespace=cr-at-eol diff --check` PASS; `tests/test_keep_pose_logic.py` 17 PASS; fence 109 PASS (tổng 126, 4 subtests).
- [x] EX-01 OBSERVED (xem receipt).
- [x] G4 Build DEV: BUILD_PASS — `dist/dev-candidate-faa1b6fcac38-17744-12939`, source `[private-id]`, PACKAGE_CONTENTS_VERIFIED, DEV_CANDIDATE, SHARED_CHECKOUT (`../../models`), không có `models/` cạnh EXE, exe_sha256 `[private-id]…`, native_gui_smoke NOT_RUN.
- [x] G5 Owner: real run OBSERVED 2026-12-09 (Lọc lại 3 album trên EXE `[private-id]…`); chủ xác nhận 3 ô gu v6 ổn (GUI_OWNER PASS).

Statuses: CODE_COMPLETE · TARGETED_LOGIC_PASS · EX-01 OBSERVED · BUILD_PASS · GUI_OWNER_PASS · REAL_RUN_OBSERVED · PERFORMANCE_OBSERVED (máy test: 18–61 s mỗi lượt Lọc lại).

## Rulings

- Thực thi inline, một agent, không worktree (D001/D011). Ledger là PROGRESS.md này (contract chỉ cho một checkpoint). Final review là tự review có phạm vi (D011, không spawn agent). Nếu sai: thiếu một cặp mắt độc lập; nghiệm thu GUI và lượt chạy thật của chủ bù lại.
- RED gộp cho Task 1–3 vì dùng chung `tests/test_keep_pose_logic.py` (RED = lỗi import `KEEP_BUDGET_DEFAULTS_V6`). Nếu sai: không quan sát được RED riêng của từng test.
- Ảnh không có mặt/box người không có cỡ mặt lẫn vùng người nên chỉ tách theo hướng ảnh (test `test_no_face_series_uses_orientation_only`). Điều này thay cho câu "chỉ dựa hướng + vùng người" ở Review Focus 1. Nếu sai: ảnh decor khác bố cục trong cùng series có thể bị gộp.
- Line ending:
  - `timing.py` ở HEAD là CRLF; dòng thêm giữ CRLF cho khớp, nên diff-check chạy với `core.whitespace=cr-at-eol`.
  - `otis_profiles.py` bị `write_text` đổi sang CRLF giữa chừng; đã đưa về LF như HEAD trước khi commit.
- 5 test factory cũ (CONDITIONAL trong impact map) đổi kỳ vọng v5→v6. Ô `series_cap` trong 2 test save đổi thành `pose_cap` vì v6 không còn `series_cap`.

## Receipts

- (EX-01) Script `ex02_replay.py` trong scratchpad `%USERPROFILE%\AppData\Local\Temp\claude\s\061927308523\scratchpad\`, chạy trên code `faa1b6f`.
  - Đầu vào: `SessionCatalog.load_run_snapshot_readonly` trên **bản sao** `sessions-v3.db` (11:00) và **bản sao** checkpoint DB (preview V10, SFace cache; mode=ro).
  - Ảnh gốc chỉ đọc; DINO thật trên CPU; bộ xếp hạng thật.

  | Album (run) | Đạt v5 → v6 | Series / nhóm tư thế | MOMENT / POSE / REPRESENTATIVE | look preview / source / missing | subject_ms | Tổng |
  |---|---|---|---|---|---|---|
  | [dataset] (`[private-id]`) | 316 (18,7%) → 300 (17,8%) | 276 / 328 | 192 / 128 / 24 (1 đổi) | 567 / 77 / 0 | 39,4 s | 56,1 s |
  | [dataset] (`[private-id]`) | 200 (15,1%) → 176 (13,3%) | 179 / 206 | 183 / 49 / 29 (4 đổi) | 417 / 20 / 0 | 26,8 s | 36,6 s |
  | [dataset] (`[private-id]`) | 39 (8,2%) → 45 (9,5%) | 26 / 50 | 78 / 52 / 1 | 146 / 30 / 0 | 13,4 s | 17,5 s |

  - **B5:**
    - Nâng ly: sample_292 / sample_282 / sample_297 / sample_283 Đạt, sample_291–sample_302 vào MOMENT ✓.
    - sample_300 → REPRESENTATIVE~sample_301 ✓.
    - Series lớn: [dataset] sample_303–sample_304 giữ 8, [dataset] sample_305–sample_306 giữ 5, [dataset] sample_307–sample_308 giữ 6 ✓.
  - **[dataset]:**
    - sample_309 → REPRESENTATIVE~sample_246.
    - sample_060 / sample_061 → POSE~sample_310 (sample_310 đại diện tư thế đó).
    - sample_247 + sample_265 vẫn 2 (bàn tiệc, giới hạn cũ).
  - **Hiệu năng (máy test, CPU):** bước vùng người tốn 13–39 s mỗi lượt Lọc lại, cao hơn v5 (1–9 s). Đây là đo trên bản sao, chưa phải lượt chạy thật.

- **(G5) Lượt Lọc lại thật của chủ** trên EXE `faa1b6f`, máy test.
  - Nguồn: log `diagnostics/v9-refilter-*.jsonl` (đủ `KEEP_BUDGET_SUMMARY` v6) và marker đọc từ **bản sao** `sessions-v3.db` (14:47).

  | Album | Đạt (log) | Series / nhóm tư thế | MOMENT / POSE / REPRESENTATIVE (marker cuối) | look thumb / preview / source / missing | subject_ms | Tổng |
  |---|---|---|---|---|---|---|
  | [dataset] | 299 (17,7%) | 275 / 327 | 192 / 127 / 24 | 10 / 560 / 72 / 0 | 43,9 s | 60,6 s |
  | [dataset] | 176 (13,3%) | 179 / 205 | 183 / 48 / 29 | 7 / 409 / 20 / 0 | 30,8 s | 41,6 s |
  | [dataset] | 45 (9,5%) | 26 / 50 | 78 / 52 / 1 | 9 / 141 / 26 / 0 | 14,2 s | 18,3 s |

  - Khớp EX-01 (±1 ảnh ở [dataset], do catalog đổi sau bản sao 11:00).
  - Các ca B5 giữ đúng như EX-01. Thêm [dataset] sample_129 / sample_259 / sample_257 → POSE, sample_245 → MOMENT.
  - Cả 3 album `below_min=true` so với mốc 25% (chỉ cảnh báo).
  - Chủ bấm Giữ tay 2 ảnh ở [dataset]: sample_311 và sample_312.
    - sample_312 trước đó là MOMENT~sample_311: cùng dáng, khác biểu cảm (mắt mở / nhắm).
  - **Ghi chú log:** trong summary, `reserved_moment` đếm trước bước đổi đại diện, và `rep_reserved` không tính ca đã đổi. Marker cuối là MOMENT = reserved_moment − rep_swapped, REPRESENTATIVE = rep_reserved + rep_swapped. Tổng vẫn khớp.
  - **Ghi chú hiển thị:** [dataset] sample_313 POSE~sample_314, mà sample_314 lại thua đại diện sample_221. Chỉ 1 ca có anchor là ảnh Dự phòng.
