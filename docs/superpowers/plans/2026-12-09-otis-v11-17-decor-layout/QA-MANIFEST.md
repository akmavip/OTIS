# v11.17 QA manifest (LEAN)

Python: `build/eta-python/cpython-3.12.10-windows-x86_64-none/python.exe`, `PYTHONPATH=src`.

| Check | Khi nào | Giới hạn | Trạng thái | Phủ |
|---|---|---|---|---|
| `py_compile` file đã đổi | Task 1 | ≤ 60 s | PASS (11) | Cú pháp |
| `git -c core.whitespace=cr-at-eol diff --check` | Task 1 | ≤ 30 s | PASS | Whitespace |
| `pytest tests/test_keep_decor_logic.py -q` | Task 1 | ≤ 120 s | PASS (9) | B1, B2, N1–N4, PD-03 |
| Fence `tests/test_keep_pose_logic.py tests/test_keep_series_logic.py tests/test_keep_session_logic.py tests/test_keep_budget_logic.py tests/test_keep_budget_v2_logic.py tests/integration/test_editorial_disposition.py tests/unit/test_v10_lean_culling.py tests/test_v9_phase2_contracts.py` | Task 1 | ≤ 240 s | PASS (126; tổng 135 + 4 subtests) | v1–v6, gu, V10, disposition |
| **EX-01** replay chỉ đọc v7 trên bản sao `db3/sessions-v3.db` + bản sao checkpoint; run `[private-id]`, `[private-id]`, `[private-id]` | Task 2 | ≤ 15 phút | OBSERVED (xem PROGRESS) | B3, `layout_*`, thời gian |
| DEV build `build.cmd` + build-report | Task 2 | ≤ 15 phút | PASS (`b8255e7`, ~2,4 phút) | D002/D003 |
| Owner GUI: ô "Tách ảnh decor theo bố cục", Lọc lại | Sau build | Owner | PASS (chủ xác nhận, 2026-12-09) | PD-06 |
| Owner real-run log `KEEP_BUDGET_SUMMARY` version 7 | Sau khi chủ chạy | Owner + AI | OBSERVED (Image 310, Image 54) | pose_groups, layout_* |

Không Qt, không full suite, không chạy lại album trên dữ liệu thật.
