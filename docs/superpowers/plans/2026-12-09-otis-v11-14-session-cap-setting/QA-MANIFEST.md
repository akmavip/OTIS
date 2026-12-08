# v11.14 QA manifest (LEAN)

| Check | When | Budget | Status | Covers |
|---|---|---|---|---|
| `py_compile` file đã đổi | Mỗi batch | ≤ 60 s | PASS (5 file) | Cú pháp |
| `git diff --check` + CR | Mỗi batch | ≤ 30 s | PASS (CR=0) | Whitespace/CRLF |
| `pytest tests/test_keep_session_logic.py -q` | Sau Task 1–2 | ≤ 120 s | PASS (24) | B1, N1–N3, chữ editor |
| Fence `tests/test_keep_budget_logic.py tests/test_keep_budget_v2_logic.py tests/integration/test_editorial_disposition.py tests/unit/test_v10_lean_culling.py tests/test_v9_phase2_contracts.py` | Sau Task 2 | ≤ 180 s | PASS (112 tổng) | Ngân sách, gu, V10 |
| DEV build `build.cmd` + build-report | Sau commit | ≤ 15 phút | PASS (`c16e331`) | D002/D003 |
| Owner GUI: ô mới, lăn chuột, ẩn ô, Lọc lại với 1 | Sau build | Owner | GUI_PENDING_OWNER | B2–B4 |
