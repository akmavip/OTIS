# v11.20 PROGRESS (checkpoint duy nhất)

PLAN_CONTRACT_ACK=v1.1 · D001–D007, D009–D016 · Build mode DEV_CANDIDATE · Baseline `v9/update` @ `5c5d8a3`.

| Gate | Trạng thái | Receipt |
|---|---|---|
| Plan | DRAFT, chờ duyệt OD-1..OD-3 | 00-README.md |
| G0 | NOT_RUN | |
| T1 | NOT_RUN | |
| T2 | NOT_RUN | |
| T3 | NOT_RUN | |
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
