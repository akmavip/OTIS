# v11.12 QA manifest (nguồn duy nhất cho lệnh kiểm tra)

Interpreter (giống v11.11): `build\eta-python\cpython-3.12.10-windows-x86_64-none\python.exe`, `PYTHONPATH=.venv-build\Lib\site-packages;<repo>\src`, `PYTHONNOUSERSITE=1`. Chạy từ thư mục repo.

| Selector / evidence | Trigger | Time budget | Status | Why |
|---|---|---|---|---|
| `py_compile` các file Python đã đổi | Mỗi batch | ≤ 60 s | PASS (9 file, `2a2859a`) | Cú pháp |
| `git diff --check` (+ kiểm không đổi line ending) | Mỗi batch | ≤ 30 s | PASS (file đã sửa đều LF) | Whitespace/CRLF (bài học v11.11) |
| `pytest tests/test_keep_session_logic.py -q` | Sau Task 1–3 | ≤ 120 s | PASS 19 test | Logic phiên, v3, disposition, settings, chữ |
| Fence `pytest tests/test_keep_budget_v2_logic.py tests/test_keep_budget_logic.py -q` | Sau Task 2 | ≤ 120 s | PASS (3 kỳ vọng factory/version sửa theo PD-09, ruling trong PROGRESS) | v1/v2 không đổi (N4) |
| Fence `pytest tests/test_table_coverage_logic.py tests/test_decision_profiles032.py tests/test_v9_phase2_contracts.py -q` | Sau Task 2 | ≤ 120 s | PASS (tổng 87 passed cùng các file trên) | `policy_disposition`, Gu dùng chung |
| DEV build `build.cmd` (nền) + đọc build-report | Sau G3 + commit | ≤ 15 phút | BUILD_PASS `dev-candidate-2a2859a27f67-27554-8581`, không có `models/` | D002/D003 |
| EX-02 move dữ liệu → `backup-20261208-v1112` | Trước EX-01, nếu duyệt | one-off | DONE (2 DB đã move) | Chạy sạch |
| EX-01 fresh 1689 qua MainWindow + Lọc lại cache-only (B6) | Sau G4, nếu duyệt | ≤ 3 giờ (nền) | PASS run `[private-id]` (1983 s) + Lọc lại 281 s; B1–B7 ✅, N1–N3/N5 ✅, N4 chỉ test | B1–B7, N1–N5, `session_ms` |
| Owner GUI checklist (bên dưới) | Sau build | OWNER | GUI_PENDING_OWNER | UI/UX |
| Owner performance (`KEEP_BUDGET_SUMMARY.session_ms`, ANALYSIS_START→END) | Lượt chạy thật | OWNER/AI đọc log | PERFORMANCE_NOT_TESTED | PD-12 |

Không full suite, không Qt/GUI automation, không benchmark. Ngoại lệ duy nhất là EX-01, nếu chủ duyệt.

## Owner GUI checklist

1. Mở run mới: tab Dự phòng có ảnh với chi tiết "Cùng phiên chụp với …".
2. Phiên cô dâu áo đỏ (sample_258–sample_271): mỗi chỗ chụp chỉ còn 1–2 ảnh Đạt; bấm Giữ một ảnh Dự phòng thì ảnh đó về Đạt.
3. Phiên trước standee (sample_275–sample_276), ảnh nhóm, ảnh bàn: không có ảnh nào vào Dự phòng với lý do "phiên chụp".
4. Thiết lập gu: nhóm "Ngân sách giữ ảnh" vẫn có Bật, Trần đầu ra, Mốc dưới; không có ô mới.
5. Lọc lại: tập ảnh Dự phòng "phiên chụp" không đổi. **Lưu ý (AI đã thấy ở EX-01):** số Đạt có thể lệch nhẹ (414 → 413) vì V10 không xét cụm khi Lọc lại cache-only; đây là hành vi V10 có sẵn, không do v11.12. Xem phần "Phát hiện ngoài phạm vi" trong `run1689-v1112\REPORT-1689-V1112.md`.
6. Mở lại một run cũ (v11.11 hoặc v11.8) từ lịch sử: kết quả như trước.
