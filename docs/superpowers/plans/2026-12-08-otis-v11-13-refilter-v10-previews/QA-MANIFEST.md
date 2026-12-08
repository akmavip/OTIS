# v11.13 QA manifest (nguồn sự thật duy nhất cho lệnh được chạy)

| Selector / evidence | Trigger | Time budget | Status | Why |
|---|---|---|---|---|
| `py_compile` các file Python đã đổi | Mỗi batch | ≤ 60 s | PASS (4 file) | Cú pháp |
| `git diff --check` (+ kiểm không đổi line ending) | Mỗi batch | ≤ 30 s | PASS (CR=0) | Whitespace/CRLF |
| `pytest tests/test_v10_preview_store.py -q` | Sau Task 1 | ≤ 60 s | PASS (5) | Kho thumbnail, SHA, giới hạn, chỉ đọc |
| `pytest tests/unit/test_v10_refilter_previews.py -q` | Sau Task 2 | ≤ 120 s | PASS (8) | Ghi/phát lại, N1–N4, lỗi ghi |
| Fence `pytest tests/unit/test_v10_lean_culling.py tests/unit/test_v11_3_quality.py -q` | Sau Task 2 | ≤ 180 s | PASS | V10 lượt mới không đổi |
| Fence `pytest tests/test_v9_phase2_contracts.py tests/test_keep_session_logic.py -q` | Sau Task 2 | ≤ 120 s | PASS | Lọc lại cache-only, SESSION |
| DEV build `build.cmd` (nền) + đọc build-report | Sau G3 + commit | ≤ 15 phút | PASS (`580df54`) | D002/D003 |
| EX-02 move dữ liệu → `backup-20261208-v1113` | Trước EX-01, nếu duyệt | one-off | PASS (BACKUP_MOVE_OK) | Chạy sạch |
| EX-01 fresh 1689 qua MainWindow + Lọc lại (`refilter_saved_run`) | Sau G4, nếu duyệt | ≤ 3 giờ (nền) | PASS (B1–B5; N1 thật, N6 NOT_RUN) | B1–B5, N1–N6 |
| Owner GUI checklist (bên dưới) | Sau build | OWNER | GUI_PENDING_OWNER | UI/UX |
| Owner performance (`V10_PREVIEW_STORE`, `DELIVERY_SELECTION_SUMMARY.elapsed_ms`, thời gian Lọc lại) | Lượt chạy thật | OWNER/AI đọc log | PERFORMANCE_NOT_TESTED (đọc log: write 2,5 s; Lọc lại 344,5 s) | B4/B5 |

Không full suite, không Qt/GUI automation, không benchmark. Ngoại lệ duy nhất là EX-01, nếu chủ duyệt.

## Owner GUI checklist

1. Phân tích mới một album (Không dùng cache), rồi bấm Lọc lại ngay, không đổi Gu: dòng "V10: … cụm xét chọn, giảm … ảnh" sau Lọc lại phải giống lúc vừa phân tích.
2. Số Đạt / Dự phòng sau Lọc lại: giống hoặc chỉ lệch vài ảnh (đã biết: ảnh kiểu sample_261, do dựng cảnh).
3. Mở lại một run cũ (v11.12) và Lọc lại: kết quả như trước bản này (V10 vẫn "0 cụm").
4. Thời gian Lọc lại: chậm hơn trước khoảng 1 phút với album 1689 ảnh.
