# QA Manifest — v11.11 keep budget v2

Theo `02-LEAN-QA-LOGS.md`, `04-PLAN-TEMPLATE.md`. Chỉ non-Qt có mục tiêu. Không full suite, không Qt/GUI automation, không benchmark. Ngoại lệ duy nhất là EX-01, lượt 1689 do chủ ra lệnh.

Interpreter (giống v11.8): `build\eta-python\cpython-3.12.10-windows-x86_64-none\python.exe`, `PYTHONPATH=.venv-build\Lib\site-packages;<repo>\src`, `PYTHONNOUSERSITE=1`.

| Selector / evidence | Trigger | Budget | Status | Why |
|---|---|---|---|---|
| G1: đọc code + mô phỏng trên bản sao catalog (run [private-id], [private-id]) | Trước code | one-off | DONE 2026-12-08 | Ngưỡng PD-01..PD-03 dựa trên dữ liệu thật |
| `py_compile` file Python đã đổi | Mỗi batch | ≤ 60 s | PASS (G3, 153eb99) | Cú pháp |
| `git diff --check` | Mỗi batch | ≤ 30 s | PASS (G3, 153eb99) | Whitespace |
| `pytest tests/test_keep_budget_v2_logic.py -q` (mới) | Sau Task 1–3 | ≤ 120 s | PASS — chung 68 passed | Thuật toán v2, disposition, settings, chuỗi |
| `pytest tests/test_keep_budget_logic.py -q` (fence v1) | Sau Task 1 | ≤ 120 s | PASS — chung 68 passed | Đường v1 không đổi (N3) |
| `pytest tests/test_table_coverage_logic.py tests/test_decision_profiles032.py tests/test_v9_phase2_contracts.py -q` (fence) | Sau Task 2 | ≤ 120 s | PASS — chung 68 passed | `policy_disposition`, Gu/policy dùng chung |
| EX-02 move dữ liệu → backup-20261208-v1111 | Trước EX-01 | one-off | DONE (3 run cũ trong backup) | Chạy sạch theo lệnh chủ |
| EX-01 fresh 1689 qua MainWindow (driver run1689-v1111, source đã commit) | Sau G4 | ≤ 3 giờ (chạy nền) | PASS run [private-id] 1689/1689; A5 là giới hạn đã biết (REPORT-1689-V1111) | A1–A7, N1–N2, `KEEP_BUDGET_SUMMARY`, thời gian |
| DEV build `build.cmd` (chạy nền) + đọc build-report | Sau G3 + commit | ≤ 15 phút | BUILD_PASS `dist\dev-candidate-153eb99919ae-24915-9365` (sha256 [private-id]…, không có models cạnh EXE, EXE gốc không đổi) | D002/D003 |
| Owner GUI checklist | Sau candidate | OWNER | UI_PENDING_OWNER | Dưới đây |
| Owner real run [dataset] | Sau candidate | OWNER | EFFECTIVENESS_NOT_TESTED | Bảng Acceptance |

## Owner GUI checklist (G5)

1. Mở candidate DEV mới. Cài đặt lọc → OTIS mặc định – Ít duyệt → "Thiết lập gu": nhóm "Ngân sách giữ ảnh" chỉ còn Bật, "Trần đầu ra", "Mốc dưới (cảnh báo)". Giá trị trần/mốc giữ đúng như anh đã đặt trước đó.
2. Lọc lại (hoặc phân tích mới) `[dataset]`. Dòng trạng thái: Đạt ≤ trần; có cảnh báo khi vượt trần hoặc dưới mốc.
3. Soát bảng Acceptance A1–A6 trong gallery (Đạt / Dự phòng).
4. Mở vài ảnh Dự phòng: câu "Trùng với …" hoặc "Cắt theo trần …". Bấm Giữ → ảnh sang Đạt; Undo/Redo đúng.
5. Đổi "Trần đầu ra" (ví dụ 25%), lưu, Lọc lại → số Đạt ≤ trần mới.
6. Mở một phiên cũ (v11.8) → kết quả giữ nguyên như trước.
7. Chuyển ảnh Đạt: không có ảnh Dự phòng.

## Evidence recording

Mọi check ghi lệnh, exit code và nơi lưu receipt vào `PROGRESS.md`. Check chưa chạy là NOT_RUN / NOT_VERIFIED, không bao giờ là PASS.
