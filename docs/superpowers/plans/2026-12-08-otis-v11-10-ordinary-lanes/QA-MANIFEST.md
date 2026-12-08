# QA Manifest — v11.10 ordinary lanes

Theo `02-LEAN-QA-LOGS.md`. Chỉ non-Qt. Không full suite, không Qt/GUI automation, không chạy lại 576.

Interpreter: `build\eta-python\cpython-3.12.10-windows-x86_64-none\python.exe`, `PYTHONPATH=.venv-build\Lib\site-packages;<repo>\src`, `PYTHONNOUSERSITE=1`.

| Selector / evidence | Trigger | Budget | Status | Why |
|---|---|---|---|---|
| `py_compile` + `git diff --check` | Mỗi batch | ≤ 60 s | PASS (`py_compile` 4 file + `git diff --check` sạch, `b734190`) | Cú pháp/whitespace |
| `pytest tests/test_ordinary_lanes_logic.py -q` (mới) | Task 1–3 | ≤ 120 s | PASS 7/7 (RED trước: 7 failed đúng lý do) | Cổng, cache chỉ đọc, probe, định tuyến |
| `pytest tests/test_analysis_pool_logic.py tests/test_lane_planner_logic.py -q` (fence) | Task 2–3 | ≤ 120 s | PASS 18/18 (cùng lượt: 25 passed, 3,84 s) | ORDER/hysteresis/planner không vỡ |
| Probe C0/C1 (thường, code `999bc78`), 96 ảnh, AppData cô lập (EX-01) | Task 0 | ≤ 15 phút mỗi lượt | OBSERVED C0 384,1 s (0 lane, 96 trượt) / C1 72,9 s (96 trúng), C1 = C0 96/96 | Baseline đường thường, cache trống và cache đầy |
| DEV build `build.cmd` + kiểm độc lập | Sau commit code | ≤ 15 phút | BUILD_PASS `dist\dev-candidate-b4c2f322e58d-27101-13835` (sha256 [private-id]…, không có models cạnh EXE, EXE gốc 165846548 B không đổi) | D002/D003 |
| Probe D1/D2 (thường, v11.10) | Sau build | ≤ 15 phút mỗi lượt | OBSERVED D1 204,2 s (−47%) / D2 58,2 s (−20%, 0 worker result), 96/96 = C0; RAM trống thấp nhất 4,69 GiB (`probe-v119\REPORT-PROBE-V1110.md`) | D1 = C0, D2 = C1 (96/96); D1 nhanh hơn; D2 có 0 worker result |
| Owner GUI + log máy 64 GB | Sau candidate | OWNER | GUI_PENDING_OWNER / PERFORMANCE_NOT_TESTED | Máy thật của chủ |

## Owner checklist

1. Mở candidate v11.10 và chọn một album **chưa từng phân tích**. Bấm **"Phân tích"** (nút thường), ghi lại tổng thời gian.
2. Đóng app, mở lại, chọn đúng album đó, bấm "Phân tích" lần nữa. Lần này phải trúng cache (nhanh như trước v11.10, không chậm hơn).
3. Kết quả Đạt / Dự phòng / Lỗi / Duyệt hai lần phải giống nhau.
4. Gửi file mới nhất trong `%LOCALAPPDATA%\OTIS_CULLING\diagnostics` để AI đọc:
   - `V11_ANALYSIS_MODE` (phải là ORDINARY_POOL).
   - `V11_CACHE_PROBE`.
   - `V11_ANALYSIS_PLAN`.
5. "Phân tích mới" vẫn hoạt động như v11.9.
