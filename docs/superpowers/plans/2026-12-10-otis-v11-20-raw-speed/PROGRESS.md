# v11.20 PROGRESS (checkpoint duy nhất)

PLAN_CONTRACT_ACK=v1.1 · D001–D007, D009–D016 · Build mode DEV_CANDIDATE · Baseline `perf/pr00-pr04-import` @ `7f699aa` (branch `v11.20/raw-speed`).

## Quyết định owner 2026-12-25

- Duyệt OD-1, OD-3, OD-4, OD-5. Ưu tiên tốc độ; chất lượng không đổi hoặc đổi ít chấp nhận được.
- LẬT OD-2: khung RAW phân tích dùng nửa độ phân giải, đã cắt đúng vùng ảnh (`half_size`). Zoom/Xem lớn vẫn đủ độ phân giải + cắt đúng viền (OD-3).
- T4 = DONE_BY_PR01 (scheduler liên tục trong perf import); không triển khai lookahead theo plan cũ, chỉ kiểm bất biến.
- T5 ghi theo lô làm trong đợt này. T6 làm, mặc định tắt, hệ số lane/luồng hiệu chỉnh lại trên nền perf + half-res (tối đa hai lần chỉnh, D014).
- G0: đã đọc AGENTS.md + contract 00/01/02/03/04/06/07 ngày 2026-12-25; Git thật: branch mới `v11.20/raw-speed` từ `perf/pr00-pr04-import` @ `7f699aa`, tree sạch khi bắt đầu. Không merge `v9/update`, không đụng `main`.

| Gate | Trạng thái | Receipt |
|---|---|---|
| Plan | APPROVED 2026-12-25 (OD-1, OD-3..OD-5; OD-2 lật sang half-res) | 00-README.md |
| G0 | PASS 2026-12-25 | contract read; branch v11.20/raw-speed @ 7f699aa |
| T1 | NOT_RUN | |
| T2 | NOT_RUN | |
| T3 | NOT_RUN | |
| T4 | DONE_BY_PR01 | scheduler liên tục; kiểm bất biến ở G3 |
| T5 | NOT_RUN | |
| T6 | NOT_RUN | |
| G3 | NOT_RUN | |
| G4 | NOT_RUN | |
| G5 | UI_PENDING_OWNER / PERFORMANCE_NOT_TESTED | |

## Bằng chứng trước plan (2026-12-10, đọc-chỉ)

- Log của chủ: run `[private-id]…`, bản cài v1.0.0, 576 ARW, 23,6 phút. Giải mã RAW chiếm 60% thời gian worker.
- `raw_decode_exp.py`, 20 ảnh có mặt:
  - đủ độ phân giải 8,1 giây/ảnh, nửa độ phân giải 3,3 giây/ảnh;
  - quyết định giống hệt 20/20;
  - 0 mặt `SOURCE_CROP` ở cả hai cách.
- `probe_detail.py`, 6 ảnh / 13 mặt cần soi:
  - khung 7168×5120 (tỉ lệ 1,4) so với ảnh xem trước 3:2;
  - tương quan 0,61–0,83;
  - `SOURCE_REJECTED` 13/13.
- LibRaw 0.22.2 / rawpy 0.28.0: crop 7008×4672 tại (left 12, top 8) có trong `raw.sizes` nhưng `postprocess()` không áp dụng.
- Log bộ 1689 JPG (run `[private-id]…`, 31,6 phút): tiến trình chỉ làm việc 61% thời gian, chờ trung vị 2,5 giây giữa 2 ảnh (576 RAW: 67%, 3,9 giây). Nguyên nhân: `stream_analysis` chờ hết từng đợt quét (~8 ảnh) mới nạp đợt sau.
- `thread_exp.py` (12 ảnh JPG, chạy riêng): ONNX 1 luồng 1,98 giây/ảnh, 3 luồng 1,66 giây/ảnh (−16%).
- `mem_probe.py` (một worker từ source): 6 model ~215 MB; đỉnh JPG ~570 MB, RAW 740–920 MB (giải mã đủ). Arena ONNX tắt: −85 đến −90 MB, tốc độ không đổi.
- `sim_pool.py` (pool thật, 72 RAW): v1.0.0 1,37 giây/ảnh ổn định → T1+T2+T4 0,74 giây/ảnh (−46%). Trần ở 12 lane (nhân thật − 2); 14/16 lane chậm hơn. 8 × 2 đạt 0,78 với 4,6 GB RAM so với 7,3 GB ở 12 × 1.
- 2026-12-10 chủ chốt OD-2: "ưu tiên chất lượng tuyệt đối hơn tốc độ" → bỏ `half_size`.
- Giả lập khung đủ đã cắt: tốt nhất 10 lane × 2 luồng ONNX × 2 luồng giải mã = 1,20 giây/ảnh (−12% so với A); 6 × 3 × 3 = 1,36 giây/ảnh với 4,8 GB RAM.
- LibRaw OpenMP: sample_342 1 luồng 6,3 giây, 2 luồng 4,0, 4 luồng 3,2; SHA-256 mảng điểm ảnh giống hệt giữa 1 và 4 luồng (2 file).
