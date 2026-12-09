# v11.16 QA manifest (LEAN)

Python: `build/eta-python/cpython-3.12.10-windows-x86_64-none/python.exe`, `PYTHONPATH=src`.

| Check | Khi nào | Giới hạn | Trạng thái | Phủ |
|---|---|---|---|---|
| `py_compile` các file đã đổi | Mỗi batch | ≤ 60 s | PASS (13) | Cú pháp |
| `git diff --check` | Mỗi batch | ≤ 30 s | PASS (cr-at-eol: timing.py CRLF) | Whitespace |
| `pytest tests/test_keep_pose_logic.py -q` | Sau Task 1–3 | ≤ 120 s | PASS (17) | B1–B4, B6, N1–N5, RF1–RF5 |
| Fence `tests/test_keep_series_logic.py tests/test_keep_session_logic.py tests/test_keep_budget_logic.py tests/test_keep_budget_v2_logic.py tests/integration/test_editorial_disposition.py tests/unit/test_v10_lean_culling.py tests/test_v9_phase2_contracts.py` | Sau Task 3 | ≤ 240 s | PASS (109; tổng 126 + 4 subtests) | v1–v5, gu, V10, disposition |
| **EX-01** replay chỉ đọc: script scratchpad gọi `apply_keep_budget` gu v6 trên bản sao `sessions-v3.db` + bản sao checkpoint DB (preview), ảnh gốc chỉ đọc; run `[private-id]` ([dataset]), `[private-id]` ([dataset]), `[private-id]` ([dataset]) | Sau Task 3 | ≤ 15 phút | OBSERVED (xem PROGRESS) | B5, thời gian `subject_ms` |
| DEV build `build.cmd` + build-report | Sau commit | ≤ 15 phút | PASS (`faa1b6f`, ~2,3 phút) | D002/D003 |
| Owner GUI: 3 ô gu v6, nhãn trần, chữ POSE, Lọc lại / Phân tích | Sau build | Owner | PASS (chủ xác nhận 3 ô gu, 2026-12-09) | PD-10 |
| Owner real-run logs: `KEEP_BUDGET_SUMMARY` v6 (cả Lọc lại) | Sau khi chủ chạy | Owner + AI đọc | OBSERVED (3 album, xem PROGRESS) | pose_groups, reserved_*, rep_*, look_source, subject_missing |
| Owner performance: `subject_ms`, `rep_ms`, `elapsed_ms` | Sau khi chủ chạy | Owner + AI đọc | OBSERVED (18–61 s, máy test) | Chi phí pass mới |

Không Qt, không full suite, không chạy lại album. EX-01 chỉ dùng bản sao trong scratchpad.
