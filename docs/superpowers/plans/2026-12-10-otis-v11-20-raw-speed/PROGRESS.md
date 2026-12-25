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
| T1 | PASS 2026-12-25 | `e46d40f`; probe 6 ARW thật: ratio lệch ≤0,0005, corr 0,957–0,984, validate_raw_source OK 6/6 (trước: REJECTED 13/13 mặt); flip 5 (dọc) đúng hướng |
| T2 | PASS 2026-12-25 | `e670fb9`; hash điểm ảnh giống hệt OMP 1/2/4/8 (2 ARW, half+full); half decode 1,52s→1,29s (1→4 luồng) |
| T3 | PASS 2026-12-25 | `e46d40f`; RAW_QUALITY_VERSION=4, v3 giữ hành vi, cache key `raw_frame=crop-half-v4`, lane profile `RAW4-*` |
| T4 | DONE_BY_PR01 | scheduler liên tục PR-01; test_perf_continuous_logic PASS trong G3 (thứ tự/hủy/cặp) |
| T5 | PASS 2026-12-25 | `e670fb9`; batch_observations 32/txn trong final_pass, hủy/lỗi bỏ buffer chưa flush; test đọc lại = ghi lẻ |
| T6 | PASS 2026-12-25 | `e670fb9`; balanced ≤6 lane 2×2 Below Normal, max ≤12 lane (cores−2) 1×2, reserve max(1GiB,6%), arena OFF trong lane, mặc định tắt |
| G3 | PASS 2026-12-25 | 96 passed: test_v11_20 (9) + test_v11_3_quality + test_v11_19_modes + keep-budget ×2 + test_perf_* ×7; git diff --check sạch. Không Qt/full suite |
| G4 | PASS 2026-12-25 | DEV_CANDIDATE `dist/dev-candidate-0baf62d8c20e-6073-24076/OTIS_CULLING.exe`, PACKAGE_CONTENTS_VERIFIED, exe sha256 `fc4e7eaf6653658af9c9140207e2b1d007f3f2a35d72adcbde51023d15a78202`, 163.613.865 byte, shared models `../../models`, native_gui_smoke NOT_RUN (owner) |
| G5 | UI_PENDING_OWNER / PERFORMANCE_NOT_TESTED | owner chạy 576 + 1689, GUI acceptance 100% |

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

## Receipt triển khai 2026-12-25 (branch v11.20/raw-speed)

- Commits: `62e837a` docs, `e46d40f` T1+T3, `e670fb9` T2+T5+T6, `642345d` test freeze v4.
- Benchmark decode đọc-chỉ, 24 ARW thật (mỗi 24 file của bộ 576), OMP=1 như lane cũ:
  cũ full không cắt median 7,08 s/ảnh, tổng 160,3 s; mới half đã cắt median 1,50 s/ảnh,
  tổng 33,4 s → decode nhanh 4,79×. Đây là decode thuần, chưa phải thời gian Phân tích
  toàn album (G5 owner đo).
- Probe 6 ARW (gồm dọc flip=5 và file nhỏ 14 MP): khung half 3504×2336 (hoặc dọc),
  ratio lệch preview ≤0,0005, tương quan 0,957–0,984, `validate_raw_source` nhận 6/6.
- Đánh đổi đã duyệt: mặt rất nhỏ (preview < ~24 px) không còn qua cổng tile soi chi
  tiết ở khung half; cổng giữ nguyên, không nới ngưỡng.
- Một số file nguồn CRLF được chuẩn hoá LF khi sửa (face_detail, app, general_settings);
  nội dung logic ghi trong diff từng commit.

## Gói sửa 2026-12-25 (owner duyệt 09:40 +07) — xem 01-FIX-PACKAGE-2026-12-25.md

- Phần 1 fit cứng 25–30%: `add7eb5`. 576: Đạt 172 (29,9%), cắt 194 RANGE
  vào Dự phòng, mất 40 series, mất 0 ảnh bàn; thiếu lấy Dự phòng rồi Bỏ
  trùng lặp không lỗi nặng; manual không cắt, table cắt cuối.
- Phần 2 max lane D014 lần hai: `30a7d33`. Trần max 8 (guard ≥ balanced),
  full-res gate k=4 + io=6 ở max, ThroughputWindows probe 3/4 một lần
  (kích hoạt thật: max 8→6, balanced 6→4), sửa nhãn CAP.
- Phần 3 cắt đuôi: `c4192b0`. Final pass + delivery source stat-verify
  (size+mtime, đổi thì hash đầy đủ). Đuôi 198,6→112,3 s; hash 97,4→68,9 GB.
  Chưa đạt <80 s: delivery 66,9 s + keep-budget 24,8 s còn lại.
- Đo lại 576 fresh (run576-v1120-fix/REPORT-576-FIX.md): A cân bằng 519,3 s,
  B tối đa 512,6 s, cả hai 172/391/13, A/B 0 diff, diff vs cũ đúng 194 RANGE.
- Build DEV_CANDIDATE dist/dev-candidate-c4192b08d1ca-32720-11136,
  PACKAGE_CONTENTS_VERIFIED, shared models, EXE gốc không đè.
- Tests: 160 targeted non-Qt passed. GUI + merge: owner quyết.

## Sửa refilter mất thumbnail phân tích (owner duyệt 2026-12-25 14:29 +07)

- Phụ lục: `02-REFILTER-THUMBNAIL-2026-12-25.md`. Gốc rễ: catalog mở lại
  `thumbnail_png=b""`, framing ORB cần thumbnail 450px cho cặp gap 2-10s,
  đường bổ sung từ source loại trừ RAW; refilter không đổi gu trôi
  172/391/13 + Dự phòng 239 thành 172/390/14 + Dự phòng 282.
- Sửa: `CachedReclassifier` nạp thumbnail phân tích theo fingerprint đã lưu
  (direct=False rồi direct=True) trước grouping, cache miss thì decode preview
  đã kiểm chứng fingerprint trước/sau rồi lưu cache, không được thì ghi
  diagnostic `REFILTER_THUMBNAIL_EVIDENCE_UNAVAILABLE`; giải phóng thumbnail
  đã nạp sau grouping. Không đổi ngưỡng/chính sách.
- Tests: `test_refilter_thumbnail_hydration` 5 passed (đỏ trước khi sửa);
  cached reclassification + burst rule 15 passed cùng lượt; keep-budget 37 passed.
  Một test dispatch snapshot fail sẵn ở fixture `burst_gap_s` ngoài phạm vi.
- Nghiệm thu thật bản sao cách ly (`ui-test-v1120-2/refilter-fix-accept.log`):
  refilter không đổi gu 148,2s về đúng base 172/391/13, Dự phòng 239,
  SAME_MOMENT 146, diff 0 từng ảnh; tắt mục tiêu 143,8s ra 366 Đạt;
  bật lại 147,9s diff 0; refilter nữa 144,5s diff 0. RSS 240 -> ~394 MB.
- JPG 1689 (`refilter-fix-jpg.log`): refilter không đổi gu 374,4s,
  506/1180/3, Dự phòng 150, diff 0 từng ảnh.

## Gu save raw-quality freeze fix (owner approved 2026-12-25)

- Appendix: 03-GU-RAW-QUALITY-FREEZE-2026-12-25.md. Root cause: Gu draft from
  profile store has no raw_quality_version; applying it to the open session dropped
  the session freeze (sample_193 revived, candidates 411 -> 412, reserve 239 -> 240).
- Fix: snapshot_settings carries a valid session freeze only for the same
  id/mode/delivery selector; the store snapshot payload is not mutated, so saving
  Gu for future scans does not store the freeze.
- Tests: 3 new freeze tests (red before fix); targeted set 35 passed
  (v11.20 raw speed, decision profiles, v11.19 modes, refilter hydration,
  keep-range hard). git diff --check clean.
- Real acceptance, isolated copy (ui-test-v1120-2/gu-freeze-accept.log): store
  snapshot freeze None, applied/catalog freeze 4 at every step; Gu-save no-change
  refilter 148.5s diff 0 (172/391/13, reserve 239, candidates 411, series 212);
  target off 144.8s = 366 keeps; target on 145.7s diff 0. sample_193 stays
  reject/MOTION_BLUR.
