# v11.17 PROGRESS (checkpoint + ledger)

PLAN_CONTRACT_ACK=v1.1 · D001–D007, D009–D016 · DEV_CANDIDATE · baseline `276b4e5`

- [x] G0 Preflight 2026-12-09: AGENTS.md + contract đã đọc trong phiên; Git sạch, đồng bộ origin; code gu v6 đã rà (settings, profiles, editor, keep_series, keep_budget).
- [x] G1 Plan (`c23d12f`) + hiệu chỉnh ngưỡng (46 ảnh decor, 3 album) · APPROVED theo yêu cầu trực tiếp của chủ.
- [x] G2 Task 1: code commit `b8255e7`.
- [x] G3 Verify lean:
  - py_compile PASS (11 file).
  - `diff --check` (cr-at-eol) PASS.
  - `tests/test_keep_decor_logic.py` 9 PASS, thấy RED trước (lỗi import `KEEP_BUDGET_DEFAULTS_V7`).
  - Fence 126 PASS (tổng 135, 4 subtests).
- [x] EX-01 OBSERVED (xem receipt).
- [x] G4 Build DEV: BUILD_PASS.
  - `dist/dev-candidate-b8255e797c02-5980-6209`, source `[private-id]`, PACKAGE_CONTENTS_VERIFIED.
  - DEV_CANDIDATE, SHARED_CHECKOUT `../../models`, không có `models/` cạnh EXE.
  - exe_sha256 `[private-id]…`, ~2,4 phút. native_gui_smoke NOT_RUN.
- [x] G5 Owner real run OBSERVED 2026-12-09 (Lọc lại [dataset], [dataset] trên EXE `[private-id]…`); chủ xác nhận ô "Tách ảnh decor theo bố cục" ổn (GUI_OWNER PASS).

Statuses: CODE_COMPLETE · TARGETED_LOGIC_PASS · EX-01 OBSERVED · BUILD_PASS · GUI_OWNER_PASS · REAL_RUN_OBSERVED · PERFORMANCE_OBSERVED (máy test: 21–64 s mỗi lượt Lọc lại).

## Rulings

- Thực thi inline, một agent, không worktree (D001/D011). Final review là tự review có phạm vi. Nếu sai: thiếu một cặp mắt độc lập; GUI và lượt chạy thật của chủ bù lại.
- `is_reserve` nhận marker `keep_budget_v6` có version 6 **hoặc 7**. Plan PD-03 nói "các chỗ đọc không phải sửa", nhưng `is_reserve` so khớp version theo từng khoá; test B1 lộ ra điều này (ảnh Dự phòng v7 vẫn hiện Đạt). Nếu sai: không có, đây là sửa tối thiểu đúng ý PD-03.
- Ngưỡng `DECOR_LAYOUT` chốt 0,80 (README ghi trước khi code). Lý do: 0,75 gộp nhầm sample_321 với sample_060/sample_061. Nếu sai: decor gần giống nhau (0,77–0,79) có thể giữ 2.
- 6 test factory (CONDITIONAL trong impact map) đổi kỳ vọng v6 → v7.

## Receipts

- (EX-01) Script `ex03_replay.py` (scratchpad), code `b8255e7`.
  - Đầu vào: chạy v6 rồi v7 trên **bản sao** `db3/sessions-v3.db` (14:47) và bản sao checkpoint (mode=ro). Ảnh gốc chỉ đọc, DINO CPU.

  | Album | Đạt v6 → v7 | Nhóm tư thế v6 → v7 | layout encoded / missing | Tổng v6 → v7 |
  |---|---|---|---|---|
  | [dataset] | 299 → 310 (18,4%) | 327 → 338 | 26 / 0 | 58,9 s → 60,1 s |
  | [dataset] | 176 → 176 | 205 → 205 | 2 / 0 | 41,5 s → 36,2 s |
  | [dataset] | 46 → 54 (11,4%) | 50 → 58 | 16 / 0 | 18,4 s → 20,3 s |

  - [dataset] (46 tính cả 2 ảnh chủ Giữ tay):
    - Series `ks-0002` thêm sample_324, sample_322, sample_326, sample_327, sample_323, sample_325, sample_328.
      - sample_319 / sample_285 → POSE~sample_324; sample_320 → POSE~sample_328; sample_315 vẫn Đạt.
    - Thêm sample_329 (cô dâu quay lưng, không phát hiện mặt nên xử lý như decor; khác dáng tay so với sample_330).
  - [dataset]: thêm sample_331, sample_332, sample_333, sample_334, sample_335, sample_336, sample_321, sample_060, sample_337, sample_338, sample_339.
  - Không ảnh nào bị bớt.

- **(G5) Lượt Lọc lại thật của chủ**, EXE `b8255e7`, máy test.
  - Nguồn: log `v9-refilter-*.jsonl` (`KEEP_BUDGET_SUMMARY` version 7) và so **bản sao** catalog trước (`db3`, 14:47) với sau (`db4`).

  | Album | Đạt (log) | Nhóm tư thế | layout encoded / missing | subject_ms | Tổng |
  |---|---|---|---|---|---|
  | [dataset] | 310 (18,4%) | 339 | 27 / 0 | 47,4 s | 64,3 s |
  | [dataset] | 54 (11,4%) | 58 | 16 / 0 | 16,6 s | 20,5 s |

  - Khớp EX-01. Ảnh mới Đạt đều là decor (không có box người/mặt):
    - [dataset]: sample_331, sample_332, sample_333, sample_334, sample_335, sample_336, sample_321, sample_060, sample_337, sample_338, sample_339.
    - [dataset]: sample_324, sample_322, sample_326, sample_327, sample_323, sample_325, sample_328, sample_329.
  - [dataset] có 4 ảnh rời Đạt, không do v7:
    - sample_311, sample_312, sample_340: chủ chọn Loại tay sau lượt Lọc lại.
    - sample_341: MOMENT~sample_311 (lúc Lọc lại, sample_311 đang được chủ Giữ tay).
