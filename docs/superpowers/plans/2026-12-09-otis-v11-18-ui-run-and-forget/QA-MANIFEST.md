# v11.18 QA manifest (LEAN)

Python: `build/eta-python/cpython-3.12.10-windows-x86_64-none/python.exe`, `PYTHONPATH=src`. Không Qt, không full suite, không chạy album thật (D004/D005/D011).

| Check | Khi nào | Giới hạn | Trạng thái | Phủ |
|---|---|---|---|---|
| `py_compile` các file đã đổi | Mỗi task | ≤ 60 s | PASS (14) | Cú pháp |
| `git -c core.whitespace=cr-at-eol diff --check` | Mỗi task | ≤ 30 s | PASS | Whitespace |
| `pytest tests/test_v11_18_ui_logic.py -q` (mới, non-Qt) | T2, T4, T5 | ≤ 60 s | PASS (7) | PD-02 mask, PD-04 `snap_thumbnail_width`, PD-07/08 `format_clock`/`format_elapsed`, `_validated` elapsed/folder + N2, `notification_text` COMMITTED/CANCELLED, PD-12 `stop_gate` + N3 |
| Fence `tests/unit/test_v9_ui_export_hotfix.py tests/unit/test_v6_notification_text.py tests/unit/test_labels_cleanup.py` | T2, T4 | ≤ 120 s | PASS (16 tính cả test mới) | Mask/xuất ảnh theo mask, thông báo cũ, nhãn |
| Fence nếu T5 PD-13 chạm pool: test non-Qt hiện có của `analysis_pool` (xác định khi làm) | Chỉ khi PD-13 | ≤ 180 s | NOT_REQUESTED | Kết quả chấm ảnh/thứ tự không đổi |
| DEV build `build.cmd` + build-report | T6 | ≤ 15 phút | PASS (`54f72f8`, ~2,2 phút) | D002/D003, models chung |
| Qt tests liệt kê ở impact map | — | — | NOT_RUN (STALE_RISK) | Thay bằng owner GUI |
| `tests/unit/test_live_lane_counts.py`, `test_live_preview_size.py` | — | — | NOT_RUN (cần QApplication) | Thay bằng owner GUI |

## Owner GUI checklist (sau build T6)

1. Double-click một thư mục trên cây → ô đường dẫn đổi theo; không còn nút "Chọn thư mục"; Enter vẫn chọn. (A1)
2. Mở phiên đã lọc → "Thêm bộ lọc": "Biến thể khác" đã tick; số trên nút "Chuyển ảnh đạt" khớp gallery. (A2, Review Focus 4)
3. Cài đặt lọc: không còn Phân tích lại / Thư mục JPG/RAW / Ý nghĩa các nhãn; các mục còn lại có vạch chia nhóm. (A3)
4. Lưới: kéo thanh phóng thấy mượt, thả ra nhảy nấc; đóng mở app vẫn giữ nấc. (A4)
5. Phân tích một thư mục: trang tiến độ chỉ có thẻ tóm tắt + đồng hồ chạy; không ảnh, không Duyệt ngay; nút Nhóm cần ghép/Nhóm trùng/Lọc lại/Chuyển ảnh ẩn. Thu nhỏ app, để chạy hết. (A5)
6. Khi xong: toast + chuông "Đã lọc xong <thư mục> trong X phút Y giây", có Gu và Tổng/Đạt/Duyệt/Lỗi; taskbar nháy. Bấm Lọc lại: chuông báo tương tự. (A6)
7. Phân tích lại, giữa chừng bấm Dừng rồi bấm Phân tích ngay: không bị khoá, có thông báo "sẽ tự phân tích", lượt mới tự chạy. Chuông có "Đã dừng phân tích … · x/N ảnh". (A7, A8)
8. Sau khi xong, double-click ảnh trong lưới vẫn mở chi tiết. (N4)

## Owner real-run log (G5)

- Lượt ở mục 7: AI đọc `diagnostics/v9-<run>.jsonl` mới nhất có `ANALYSIS_CANCEL_REQUESTED` → `ANALYSIS_POOL_CLOSE` → `ANALYSIS_WORKER_FINISHED`; báo số ms từng đoạn, số lane, có đang spawn không. Quyết định PD-13 theo bằng chứng. Trạng thái: PERFORMANCE_NOT_TESTED.
- Lượt ở mục 5–6: so `elapsed_s` trong thông báo với start/end trong run log. Trạng thái: REAL_RUN_NOT_TESTED.
