# QA Manifest — v11.8 keep budget

Theo `02-LEAN-QA-LOGS.md`, `04-PLAN-TEMPLATE.md`. Chỉ non-Qt có mục tiêu. Không chạy full suite, không Qt/GUI automation, không benchmark. Ngoại lệ duy nhất là EX-01, lượt 576 do chủ ra lệnh.

Interpreter (giống v11.7): `build\eta-python\cpython-3.12.10-windows-x86_64-none\python.exe`, `PYTHONPATH=.venv-build\Lib\site-packages;<repo>\src`, `PYTHONNOUSERSITE=1`.

| Selector / evidence | Trigger | Budget | Status | Why |
|---|---|---|---|---|
| G1: đọc code + hiệu chỉnh loạt trên bản sao catalog run [private-id] | Trước code | one-off | DONE 2026-12-08 | Ngưỡng PD-03 dựa trên dữ liệu thật |
| `py_compile` các file Python đã đổi | Mỗi batch | ≤ 60 s | DONE 2026-12-08 (exit 0, 13 files) | Cú pháp |
| `git diff --check` | Mỗi batch | ≤ 30 s | DONE 2026-12-08 (exit 0) | Whitespace |
| `pytest tests/test_keep_budget_logic.py -q` (mới) | Sau Task 1–3 + fix review | ≤ 120 s | DONE 2026-12-08 (16 passed sau `d41fad4`; RED đã quan sát) | Thuật toán, disposition, settings, category |
| `pytest tests/test_table_coverage_logic.py -q` (fence) | Sau Task 2 | ≤ 120 s | DONE 2026-12-08 (15 passed) | `policy_disposition` dùng chung với table coverage |
| `pytest tests/test_decision_profiles032.py tests/test_v9_phase2_contracts.py -q` (fence, thêm khi G3 vì `otis_profiles`/`settings` đổi) | Sau Task 2 | ≤ 120 s | DONE 2026-12-08 (16 passed + 4 subtests) | Bảo vệ hợp đồng Gu/policy hiện có |
| DEV build `build.cmd` (chạy nền) + đọc build-report | Sau G3 PASS + commit | ≤ 15 phút | DONE 2026-12-08 (`d41fad4`, PACKAGE_CONTENTS_VERIFIED) | D002/D003 |
| EX-02 move dữ liệu → backup-20261208-v118 | Trước EX-01 | one-off | DONE 2026-12-08 | Chạy sạch theo lệnh chủ |
| EX-01 fresh 576 qua MainWindow (driver run576-v118, source checkout đã commit) | Sau G4 | ≤ 60 phút | DONE 2026-12-08 (lần 2 run [private-id] PASS, 172/246/146/12; lần 1 race driver) | Hiệu quả thật: số Đạt/Dự phòng/Lỗi/Duyệt, loạt, thời gian, `KEEP_BUDGET_SUMMARY` |
| Owner GUI checklist | Sau candidate + run | OWNER | UI_PENDING_OWNER | Dưới đây |

## Owner GUI checklist (G5)

1. Mở candidate DEV mới. Mở phiên 576 mới nhất. Có nút "Dự phòng N" cạnh Đạt/Duyệt/Lỗi. Đạt khoảng 30%.
2. Mở vài ảnh Dự phòng: dòng giải thích "Dư so với ngân sách · Đã giữ …". Bấm Giữ → ảnh sang Đạt. Undo/Redo đúng.
3. Soát các loạt quen thuộc (ví dụ sample_280–sample_281): mỗi khoảnh khắc còn ít nhất 1 tấm và là tấm đẹp. Ảnh đi bàn còn đủ.
4. Cài đặt lọc → OTIS mặc định – Ít duyệt: có nhóm "Ngân sách giữ ảnh" (bật/tắt, số ảnh mỗi loạt, trần, mốc dưới, ngắt loạt, độ dài loạt). Đổi cap thành 3, lưu, Lọc lại → số Đạt tăng (vẫn ≤ trần).
5. Chuyển ảnh Đạt: chỉ ảnh Đạt được chuyển, không có ảnh Dự phòng.
6. Mở lại một phiên cũ từ backup (nếu khôi phục) → kết quả giữ nguyên.

## Evidence recording

Mọi check ghi lệnh, exit code và nơi lưu receipt vào `PROGRESS.md`. Check chưa chạy là NOT_RUN / NOT_VERIFIED, không bao giờ là PASS.
