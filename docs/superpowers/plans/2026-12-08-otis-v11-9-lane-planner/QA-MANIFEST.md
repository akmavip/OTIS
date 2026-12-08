# QA Manifest — v11.9 lane planner

Theo `02-LEAN-QA-LOGS.md`. Chỉ non-Qt. Không full suite, không Qt/GUI automation, không chạy lại 576.

Interpreter: `build\eta-python\cpython-3.12.10-windows-x86_64-none\python.exe`, `PYTHONPATH=.venv-build\Lib\site-packages;<repo>\src`, `PYTHONNOUSERSITE=1`.

| Selector / evidence | Trigger | Budget | Status | Why |
|---|---|---|---|---|
| `py_compile` + `git diff --check` | Mỗi batch | ≤ 60 s | PASS (`git diff --check 4cc309c 0c9251f` sạch) | Cú pháp/whitespace |
| `pytest tests/test_lane_planner_logic.py -q` (mới) | Task 1–3 | ≤ 120 s | PASS 11/11 trên `0c9251f` | Công thức, áp lực, seed, hồ sơ |
| `pytest tests/test_analysis_pool_logic.py -q` (fence) | Task 2–3 | ≤ 120 s | PASS 7/7 trên `0c9251f` (cùng lượt: 18 passed, 3,38 s) | ORDER/hysteresis/witness/backpressure không vỡ |
| DEV build `build.cmd` + kiểm độc lập | Sau commit code | ≤ 15 phút | BUILD_PASS `dist\dev-candidate-0c9251fe6e1c-15707-32005` (sha256 [private-id]…, không có models cạnh EXE, EXE gốc 165846548 B không đổi) | D002/D003 |
| Probe A (code `4cc309c`), 96 ảnh, AppData cô lập (EX-01) | Trước khi sửa code | ≤ 15 phút | OBSERVED 265,4 s | Baseline cùng máy, cùng bộ đệm |
| Probe B1 (v11.9 lạnh) + B2 (có hồ sơ) | Sau build | ≤ 15 phút mỗi lượt | OBSERVED B3 215,4 s / B4 211,8 s, 96/96 = A, RAM trống thấp nhất 4,77 GiB (`probe-v119\REPORT-PROBE-V119.md`) | s/ảnh, lane, RAM trống thấp nhất; kết quả 96/96 = A |
| Owner GUI + log máy 64 GB | Sau candidate | OWNER | PERFORMANCE_NOT_TESTED | Máy thật của chủ |

## Owner checklist

1. Mở candidate v11.9, lọc một bộ ảnh như bình thường (máy 64 GB). Ghi lại thời gian tổng.
2. Lọc lại lần nữa cùng bộ ảnh với "Phân tích mới": lần 2 phải vào thẳng nhiều lane ngay từ đầu (hồ sơ máy).
3. Gửi thư mục `%LOCALAPPDATA%\OTIS_CULLING\diagnostics` (file mới nhất) để AI đọc `V11_ANALYSIS_PLAN` / `V11_LANE_PROFILE`.
4. Kết quả lọc (Đạt/Dự phòng/Lỗi/Duyệt) phải giống lần trước trên cùng bộ ảnh.
