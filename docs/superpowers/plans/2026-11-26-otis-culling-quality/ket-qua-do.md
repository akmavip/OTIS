
## Đợt 2 · P0

Thư mục 1 (844 ảnh), `tools/eval/run_folder.py`:

| Chỉ số | Mốc (a4fad4f) | Sau P0 | Mục tiêu |
| --- | --- | --- | --- |
| Tổng số mặt | 2637 | 2839 | |
| Mặt chỉ có khung (không điểm mắt) | 575 (0,218) | 383 (0,135) | ≤ 0,15 (ĐẠT) |
| Thời gian chạy | 1267 giây | 1393 giây (×1,10) | ≤ ×1,30 |

## Đợt 3 (thư mục 1)
- Thời gian: 1496 s so với 1267 s nền, tỉ lệ x1.18 (yêu cầu <= 1.30): đạt.
- sample_002/sample_001: sample_001 KEEP, sample_002 REJECT SAME_MOMENT. Đạt.
- sample_015/sample_050: sample_015 KEEP, sample_050 REJECT SAME_MOMENT. Đạt.
- sample_014/sample_051: sample_014 KEEP, sample_051 REJECT SAME_MOMENT. Đạt.
- sample_009/sample_052: sample_052 KEEP, sample_009 REJECT SAME_MOMENT. Đạt.
- Nhóm sample_053/sample_054/sample_055: chỉ sample_053 KEEP; sample_054 và sample_055 REJECT (EYES_CLOSED). Giữ đúng 1 ảnh. Đạt.
- Thư mục 2: đang chạy, chưa có số liệu.

## Đợt 3 (thư mục 2)
- Không đo: tiến trình thư mục 1 bị treo lúc thoát nên thư mục 2 không chạy; theo yêu cầu của người dùng, bỏ thư mục 2 trong phần còn lại của plan.

## Đợt 4
- Toàn bộ test: 983 passed, 15 skipped (lần chạy sạch thứ 4; 3 lần trước segfault Qt chập chờn).
- Đo thư mục 1 (eval/dot4-1.json): 844 ảnh, 1559.7 s so với 1266.5 s nền, tỉ lệ x1.23.
- Phân loại: KEEP 404, REJECT 389, REVIEW 51. review_rate = 0.060 (yêu cầu <= 0.10): đạt. Nền: 0.031, Đợt 3: 0.002.
- Lý do của 51 ảnh Duyệt: SUSPECT_REVIEW 48, EYES_CLOSED 3.
- Bốn cặp sample_002/sample_001, sample_015/sample_050, sample_014/sample_051, sample_009/sample_052 vẫn đúng 1 KEEP + 1 REJECT SAME_MOMENT.
- Nhóm sample_053/sample_054/sample_055: sample_054 và sample_055 vẫn REJECT (EYES_CLOSED). sample_053 nay REJECT SAME_MOMENT vì ảnh đại diện của cảnh đổi sang sample_059 (sample_053 có EYE_UNCERTAIN nên bị hạn mức rủi ro). Cảnh M-418b vẫn giữ đúng 1 ảnh (sample_059). Không phải lỗi, là tác dụng của task 4.4.
- Ghi chú: tiến trình run_folder treo lúc thoát sau khi ghi xong JSON (lần 2); đã dừng tay. Chưa tìm nguyên nhân.

## Đợt 5 · U3
- Không chạy bước 6 (thư mục 2, 1.291 ảnh) theo yêu cầu của người dùng. Chưa xác định được nguyên nhân "không tự sang màn kết quả". Mốc nhật ký đã có sẵn: đặt OTIS_CULLING_TIMING_LOG=<file> rồi chạy app để thu.
- Ghi chú liên quan: run_folder.py treo lúc thoát sau khi đã ghi JSON (2 lần, thư mục 1). Chưa tìm nguyên nhân; có thể liên quan tới đóng cửa sổ/luồng worker sau khi xong.
