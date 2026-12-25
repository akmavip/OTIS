# OTIS v11.20 — Sửa khung RAW bị lệch và tăng tốc phân tích (RAW + JPG)

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (một agent chính, D011). Mỗi bước là một checkbox `- [ ]`.

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 cùng 01, 02, 03, 04, 06, 07 (đã đọc trong phiên 2026-12-09/10). `PLAN_CONTRACT_ACK=v1.1`.

**D IDs áp dụng:** D001–D006 và D009–D016.
- **D007 áp dụng trực tiếp.** Plan này đổi khung ảnh mà các phép đo mặt và tay dùng khi phân tích RAW mới.
  - Gắn version `raw_quality_version = 4`, chốt tại lúc bắt đầu Phân tích, giống revision 3.
  - Lọc lại và lịch sử cũ giữ nguyên kết quả cũ.
- D008 không áp dụng.

**Trạng thái:** APPROVED 2026-12-25. Chủ duyệt OD-1, OD-3..OD-5, ưu tiên tốc độ. **OD-2 lật ngày 2026-12-25**: khung RAW phân tích dùng **nửa độ phân giải đã cắt đúng** (`half_size`); Zoom/Xem lớn vẫn đủ độ phân giải.

**Baseline:** `perf/pr00-pr04-import` @ `7f699aa`; branch triển khai `v11.20/raw-speed`. T4 đã xong bằng PR-01, không làm lookahead theo bản cũ.

**Build mode:** `DEV_CANDIDATE`. Bản cài v1.0.1 chỉ làm khi chủ yêu cầu riêng sau G5.

**GUI / real-run:**
- Chủ chạy **Phân tích mới** bộ `[dataset] file` bằng EXE mới.
- AI đọc log `ASSET_STAGE_TIMING`, `V11_WORKER_RESULT`, `RESOURCE_SAMPLE` và `KEEP_BUDGET_SUMMARY` của đúng lượt đó.

**Ngoài phạm vi:**
- Bước chọn ảnh Đạt và keep budget (1,7–3,5 phút, chạy một luồng). Để plan sau.
- Đổi thuật toán demosaic. (`half_size` cho khung phân tích đã được chủ duyệt 2026-12-25; Zoom vẫn đủ độ phân giải.)
- Bật GPU; chia sẻ model giữa các tiến trình. Hướng GPU để plan sau (giải phóng CPU cho giải mã RAW, không đổi ảnh đầu vào).
- Đổi ngưỡng nhắm mắt/mờ.
- Đổi model.

**Goal:**
1. Khung RAW giải mã đúng vùng ảnh thật, **đủ độ phân giải**, để bước soi kỹ mặt nhỏ và bước đo tay/tư thế trên ảnh gốc thực sự chạy. Chất lượng ưu tiên trên tốc độ.
2. Tiến trình phân tích không phải ngồi chờ giữa các đợt ảnh (T4). Áp dụng cho mọi album, RAW và JPG.
3. Bước "kiểm tra lại lần cuối" ghi dữ liệu theo lô thay vì từng ảnh (T5).
4. Giải mã RAW nhiều luồng (OpenMP của LibRaw), cho ra ảnh **giống hệt từng điểm ảnh** (T2).
5. Nút **"Dùng tối đa tài nguyên"** trong Cài đặt chung (T6). Chủ tự bật/tắt tùy lúc. Số tiến trình và số luồng chọn theo số liệu giả lập, không mở tối đa cho có.
6. Ước tính trên máy test 16 GB, sẽ đo ở G5:
   - bộ 576 RAW: 23,6 phút → khoảng 15–18 phút. Phần phân tích ở trần giả lập nhanh hơn ~12%; lượt thật v1.0.0 còn bị giới hạn RAM (5–7 lane) và chờ theo đợt, nên có thể lợi hơn, nhưng chưa đo;
   - bộ 1689 JPG: 31,6 phút → khoảng 20–22 phút.

## Số liệu làm căn cứ

### Lần chạy thật của chủ

Bản cài v1.0.0, 2026-12-09 22:54, run `[private-id]…`, 576 ARW, máy Xeon 14 nhân / 28 luồng, RAM 16 GB, chỉ chạy CPU.

| Giai đoạn | Thời gian |
|---|---|
| Phân tích từng ảnh (pass initial) | 19,9 phút; mỗi ảnh tốn 9,6 giây trong worker |
| Kiểm tra lại lần cuối (final_verify) | 1,7 phút |
| Chọn Đạt và keep budget | 1,7 phút |
| **Tổng** | **23,6 phút** |

- `V11_RAW_SENSOR_DECODE` chạy 470 lần, trung bình 7,1 giây mỗi lần. Đó là 60% thời gian worker.
- Chạy 7 tiến trình con. CPU chỉ dùng 20–25%; số lane bị giới hạn bởi RAM (lane profile `RAW-32`: typical 956 MB, spike 1,19 GB).

### Thử nghiệm đọc-chỉ 20 ảnh

Chạy 2026-12-10, script `scratchpad/exp/raw_decode_exp.py`, dùng đúng `analyze_asset` như worker.

| | Đủ độ phân giải | Nửa độ phân giải (`half_size`) |
|---|---|---|
| Giải mã RAW | 6,0 giây | 1,2 giây |
| Khung ảnh | 105 MB | 26 MB |
| Phân tích 1 ảnh | 8,1 giây | 3,3 giây |
| Mắt / vấn đề / quyết định | — | giống hệt 20/20 ảnh |

### Nguyên nhân gốc (probe `scratchpad/exp/probe_detail.py`, 6 ảnh, 13 mặt cần soi)

- LibRaw 0.22.2 (rawpy 0.28.0) trả khung **7168×5120** (tỉ lệ 1,4), trong khi ảnh xem trước là **3:2**.
- `raw.sizes` có `crop_left_margin=12`, `crop_top_margin=8`, `crop_width=7008`, `crop_height=4672`, nhưng `postprocess()` không cắt theo các giá trị này.
- Hậu quả:
  - `models/face_detail.py: validate_raw_source` loại khung vì lệch tỉ lệ (> 0,025) và tương quan thấp (0,61–0,83 < 0,94). Cả **13/13 mặt bị loại**. Trong lần chạy thật cũng **0/576 ảnh** có mặt `SOURCE_CROP`.
  - `models/variant_landmarks.py: _source_rgb` cũng ném `FULL_SOURCE_ORIENTATION_UNCERTAIN` khi lệch > 0,015. Đo tay/tư thế trên ảnh gốc vì thế cũng không chạy.
  - **Mỗi ảnh mất ~6–7 giây giải mã mà kết quả không được dùng.** Vì vậy bản đủ và bản nửa độ phân giải cho kết quả giống hệt nhau.
- "Xem lớn" ảnh RAW (`media/full_preview.py: _decode_raw`) dùng cùng khung này, nên đang hiện viền đen/thừa khoảng 160 px ngang và 448 px dọc. Cần chủ xác nhận bằng mắt.

### Lần chạy thật bộ 1689 JPG (`[dataset]`, run `[private-id]…`, 2026-12-09 23:32)

| Giai đoạn | Thời gian |
|---|---|
| Phân tích từng ảnh | 24,2 phút; mỗi ảnh 4,2 giây trong worker (chạy riêng một ảnh chỉ mất 2,0 giây) |
| Kiểm tra lại lần cuối | 2,8 phút; `ASSET_RAW_STORE` 73 ms × 1689 = 123 giây, ghi từng ảnh một |
| Chọn Đạt (166 giây) + keep budget (46 giây) | 4,3 phút |
| **Tổng** | **31,6 phút** |

- Trong worker: FACE_STACK 42% (riêng `SELFIE_FACE` 318 ms × 3,6 lần/ảnh), FACE_DETAIL 20%, POSE_HAND 8%.
- 8–12 tiến trình, CPU 20–30%, RAM trống khoảng 4 GB. Lane profile `RASTER-8`: typical 729 MB.

### Điểm nghẽn chung: tiến trình đứng chờ giữa các đợt

| Lượt | Tỉ lệ thời gian tiến trình làm việc | Chờ giữa 2 ảnh (trung vị / p90) |
|---|---|---|
| 1689 JPG | 61% | 2,5 / 4,3 giây |
| 576 RAW | 67% | 3,9 / 10,4 giây |

- Nguyên nhân (đọc code): `workflows/stream_analysis.py` ~291 gọi `pool.score_batch(flat)` cho từng đợt quét (~8 ảnh, 212 đợt ở bộ 1689).
- Sau đó nó tiêu thụ hết kết quả của đợt theo thứ tự rồi mới đọc đợt quét tiếp theo.
- Dispatcher (`performance/analysis_pool.py: _dispatch_loop`) chỉ còn việc khi đợt mới được nạp. Vì vậy cuối mỗi đợt các lane rảnh dần và phải chờ ảnh chậm nhất của đợt.
- Docstring `score_batch` mô tả ý định "keeps lanes busy across batch boundaries", nhưng vòng lặp gọi nó chưa nạp trước đợt kế tiếp.

### Giả lập song song bộ RAW (2026-12-10, `scratchpad/exp/sim_pool.py`)

- Dùng `OrderedAnalysisPool` thật, tiến trình spawn thật, 72 ảnh rải đều bộ 576 (68 ảnh có người), chỉ đọc nguồn.
- Các biến thể được bật qua `simhook/sitecustomize.py`: cắt khung, nửa độ phân giải, tắt arena ONNX, số luồng.
- "Ổn định" = tốc độ sau 16 ảnh đầu, bỏ qua phần khởi động lane.

| Cấu hình | Giây/ảnh ổn định | So với v1.0.0 | Tiến trình × luồng | CPU | RAM lane đỉnh | RAM trống thấp nhất |
|---|---|---|---|---|---|---|
| A. v1.0.0 (theo đợt 8, khung đủ) | 1,37 | — | 11 × 1 | 27% | 7,4 GB | 3,7 GB |
| B. Giao liên tục (T4) | 1,18 | −14% | 11 × 1 | 41% | 9,8 GB | 1,7 GB |
| C. B + cắt khung (T1) | 1,30 | −5% | 11 × 1 | 41% | 10,3 GB | 1,2 GB |
| D. C + nửa độ phân giải (đã bỏ, OD-2), tự chọn | **0,74** | **−46%** | 12 × 1 | 48% | 7,4 GB | 4,1 GB |
| D + arena tắt | 0,81 | −41% | 6 × 3 | 29% | 3,4 GB | 7,9 GB |
| D + arena tắt | 0,78 | −43% | 8 × 2 | 39% | 4,6 GB | 6,8 GB |
| D + arena tắt | 0,74 | −46% | 12 × 1 | 44% | 7,3 GB | 4,2 GB |
| D + arena tắt | 0,74 | −46% | 12 × 2 | 54% | 7,0 GB | 4,5 GB |
| D + arena tắt | 0,76 | −45% | 14 × 1 | 54% | 8,1 GB | 3,5 GB |
| D + arena tắt | 0,79 | −42% | 16 × 1 | 60% | 8,6 GB | 3,1 GB |

**Khung đủ độ phân giải, đã cắt đúng (hướng được chọn theo OD-2):**

| Cấu hình | Giây/ảnh ổn định | So với A | Tiến trình × luồng ONNX × luồng giải mã | CPU | RAM lane đỉnh | RAM trống thấp nhất |
|---|---|---|---|---|---|---|
| 6 × 3 × 1 | 1,66 | +21% (chậm hơn) | | 27% | 4,9 GB | 6,3 GB |
| 8 × 2 × 1 | 1,41 | +3% | | 34% | 6,4 GB | 5,0 GB |
| 10 × 2 × 1 | 1,23 | −10% | | 43% | 7,8 GB | 3,6 GB |
| 12 × 1 × 1 | 1,31 | −4% | | 48% | 9,6 GB | 1,8 GB (gần cạn) |
| **6 × 3 × 3** | **1,36** | −1% | | 40% | **4,8 GB** | 6,4 GB |
| 8 × 2 × 2 | 1,31 | −4% | | 44% | 6,0 GB | 5,3 GB |
| **10 × 2 × 2** | **1,20** | **−12%** | | 54% | 7,9 GB | 3,6 GB |
| 12 × 1 × 2 | 1,31 | −4% | | 59% | 9,1 GB | 2,4 GB |

- Giải mã nhiều luồng (đo riêng sample_342): 1 luồng 6,3 giây, 2 luồng 4,0 giây, 4 luồng 3,2 giây. Hash SHA-256 của mảng điểm ảnh **giống hệt** giữa 1 và 4 luồng (sample_342, sample_343). rawpy flags: `OPENMP: True`. Worker hiện ép `OMP_NUM_THREADS=1` (`analysis_pool._serve`).
- Với khung đủ, trần máy test khoảng **1,20 giây/ảnh ở 10 × 2 × 2**. Từ 12 lane trở lên RAM gần cạn và không nhanh hơn.
- 6 × 3 × 3 gần bằng v1.0.0 nhưng chỉ dùng 4,8 GB RAM và 40% CPU, nên máy vẫn làm việc khác được.

**Các dòng nửa độ phân giải ở bảng trên chỉ để tham khảo; không dùng vì OD-2.**

- Máy test (Xeon 14 nhân thật / 28 luồng, 16 GB), nửa độ phân giải, đạt **trần ~0,74 giây/ảnh ở 12 tiến trình** (= số nhân thật − 2, đúng giới hạn CPU hiện có của `plan_lanes`). Quá số nhân thật (14, 16) thì **chậm đi** và tốn RAM hơn.
- **8 × 2** chỉ chậm hơn trần 5% nhưng dùng ít hơn khoảng 35% RAM và để lại nửa CPU cho việc khác.
- Ở v1.0.0, lượt thật chỉ chạy được 5–7 lane vì mỗi lane RAW cần ~956 MB (khung đủ). Nửa độ phân giải gỡ giới hạn RAM đó.
- Không phải do ổ đĩa (SSD NVMe) và không phải do `REORDER_CAP=24` (nới lên 500 không đổi).

## Quyết định cần chủ duyệt

| ID | Câu hỏi | Đề xuất | Hệ quả |
|---|---|---|---|
| OD-1 | Sửa cắt khung RAW (bật lại soi kỹ mặt nhỏ và đo tay trên ảnh gốc) cho các lần Phân tích mới? | **Có** | Kết quả mắt và tay ở **mặt nhỏ** có thể đổi so với v1.0.0, vì app đo trên ảnh nét hơn. Album cũ chỉ đổi khi Phân tích lại. |
| OD-2 | Độ phân giải khung RAW sau khi sửa | **ĐÃ CHỐT: luôn đủ độ phân giải** (chủ, 2026-12-10) | Chất lượng tuyệt đối; tốc độ chỉ lợi từ T2 (giải mã nhiều luồng, ảnh giống hệt), T4, T5, T6. |
| OD-3 | Sửa luôn viền thừa ở "Xem lớn" ảnh RAW? | **Có**, đủ độ phân giải | Chỉ đổi hiển thị, không đổi quyết định. |
| OD-5 | Thêm nút "Dùng tối đa tài nguyên" (T6) với hai mức như bảng T6? | **Có** | Tắt (mặc định): ~6 lane, máy vẫn làm việc khác được, tốc độ khoảng bằng v1.0.0 trên máy test với ít RAM hơn. Bật: ~10 lane, nhanh hơn ~12% so với trần cũ, không chừa RAM/CPU cho việc khác. |
| OD-4 | Làm luôn T4 (nạp trước đợt kế tiếp) và T5 (ghi theo lô ở bước kiểm tra cuối) trong v11.20? | **Có** | Chỉ đổi cách xếp việc và ghi dữ liệu, không đổi kết quả lọc. Áp dụng cho mọi album. |

## Impact map (G1 phải kiểm lại trên source thật)

| File / symbol | Action | Bất biến cần giữ | Kiểm tra |
|---|---|---|---|
| `analysis.py`: hàm mới `decode_raw_sensor(path)` và hàm thuần `raw_crop_box(sizes, shape)` | EDIT | Cùng cờ `use_camera_wb`, `no_auto_bright`, 8 bit, sRGB, **đủ độ phân giải**. Giữ giới hạn 80 MP. Ảnh dựng đúng chiều như hiện nay. | test non-Qt cho `raw_crop_box` (ngang, dọc, sizes thiếu hoặc lệch) |
| `analysis.py: load_raw_sensor_rgb` | EDIT | Chữ ký giữ nguyên. | như trên |
| `engine.py` ~336: chọn loader cho `FrameLease` | EDIT | Chỉ khi `raw_quality_version >= 4` mới dùng khung đã cắt. Version cũ dùng loader cũ y nguyên. | test chọn loader theo version |
| `performance/analysis_pool.py: _serve` (`OMP_NUM_THREADS`) | EDIT (T2) | Số luồng giải mã lấy từ kế hoạch T6; ảnh giải mã giống hệt 1 luồng. | test hash cùng ảnh với 1 và N luồng (đọc-chỉ, 1 file RAW nếu có; nếu không có file RAW trong test thì ghi NOT_RUN và dùng receipt 2026-12-10) |
| `models/face_detail.py: _source` | EDIT | Nhánh không có lease (đường cũ) dùng `decode_raw_sensor` đã cắt khi version ≥ 4. Gate tỉ lệ/tương quan giữ nguyên ngưỡng. | probe đọc-chỉ T1 |
| `models/variant_landmarks.py: _source_rgb` | EDIT | Như trên. Gate 0,015 giữ nguyên. | probe đọc-chỉ T1 |
| `media/full_preview.py: _decode_raw` | EDIT (OD-3) | Luôn đủ độ phân giải, đã cắt. Giữ `MAX_PIXELS`. | chủ xem bằng mắt |
| `otis_profiles.py`: `RAW_QUALITY_VERSION = 4`, `raw_quality_revision_enabled`, `raw_quality_nearby` | EDIT | Version 1/2/3 giữ nguyên hành vi. Version 4 bao gồm mọi thứ của 3 cộng khung mới. | `tests/unit/test_v11_3_quality.py` cập nhật + test mới |
| `lean_pair_v10.py`, `lean_selector_v10.py`, `engine.py`, `media/motion_blur.py`, `culling/table_toast.py`: các chỗ kiểm `in (2, 3)` / `== 3` | EDIT | Version 4 kế thừa đúng nhánh của 3. File `table_toast.py` mixed EOL: sửa một dòng, giữ EOL. | grep không còn chỗ sót `raw_quality_version` |
| `domain/settings.py`: validator `raw_quality_version` | EDIT | Chấp nhận 4. | test validator |
| Cache: `storage/observation_cache.py` / `analysis_checkpoints` | CONDITIONAL | Quan sát RAW đo bằng khung cũ **không được** dùng lại như mới cho run version 4. G1 phải chỉ rõ khoá cache và cách tách (thêm version khung vào chữ ký RAW), không xoá cache cũ. | test khoá cache khác nhau giữa v3 và v4 |
| `performance/lane_profile.py: media_class` | CONDITIONAL | Lane profile `RAW-32` đo theo khung cũ (956 MB/lane). Thêm hậu tố version để lần đầu đo lại, không dùng số cũ. | test media_class |
| `workflows/stream_analysis.py` ~268–300: vòng `scan_events` → `pool.score_batch` | EDIT (T4) | Kết quả vẫn được tiêu thụ đúng thứ tự (`route_scored`, `ANALYSIS_ORDER_MISMATCH` giữ nguyên). Cache probe `misses` của từng đợt giữ nguyên. Ghép cặp JPG/RAW theo `by_stem` qua nhiều đợt không đổi. Hủy giữa chừng không mất ảnh: các seq bị bỏ vẫn chạy serial như cũ. | test non-Qt với pool giả: đợt N+1 được nạp trước khi đợt N tiêu thụ xong; thứ tự kết quả và tập ảnh giống hệt chạy tuần tự |
| `performance/analysis_pool.py: score_batch / _dispatch_loop` | READ_ONLY (CONDITIONAL nếu T4 cần) | `REORDER_CAP=24`, lane timeout, calibration witness giữ nguyên | test pool giả |
| `engine.py` ~487 `put_observation` (pass final_verify), `storage/analysis_checkpoints` | EDIT (T5) | Mỗi quan sát vẫn được xác minh nguồn trước khi ghi. Lỗi một ảnh không làm mất các ảnh khác trong lô. Hủy thì không ghi dở. | test non-Qt: ghi lô N ảnh = N lần ghi đơn (cùng nội dung đọc lại) |
| `performance/perf_planner.py: plan_lanes` | EDIT (T6) | Gọi cũ không truyền `mode` thì giữ nguyên kết quả cũ (giới hạn CPU = nhân thật − 2). | test planner |
| `performance/analysis_pool.py: _Lane`, `_serve`, `_target` | EDIT (T6) | Lane chết vì RAM vẫn rơi về serial như cũ; `MEMORY_PRESSURE` vẫn nhả lane ngay. | test planner + đọc code |
| `performance/session_factory.py: make_session` | EDIT (T6) | Chỉ tắt arena khi đang trong lane (có `_worker_threads`); tiến trình chính giữ nguyên. | test non-Qt |
| `workflows/adaptive_prefetch.py: RunStrategy` | EDIT (T6) | Thêm field có giá trị mặc định, nên các chỗ tạo `RunStrategy` cũ không vỡ. | test |
| `desktop/general_settings.py`, `app.py` ~1702 | EDIT (T6) | "Tối ưu hiệu năng tự động" giữ nguyên ý nghĩa. Ô mới chỉ có tác dụng khi ô đó bật. | chủ kiểm GUI |
| `merge_review.py`, `sources/raw_decoder.py`, fallback xem trước trong `analysis.py` | READ_ONLY | Chỉ dùng khi không có ảnh nhúng; ngoài phạm vi. | — |

**Hard negatives:**
- JPG không đổi.
- Lọc lại không đổi.
- Run và snapshot cũ mở lại cho kết quả cũ.
- Ngưỡng `validate_raw_source` và variant không đổi.
- Không thêm model hoặc thư viện.

## Tasks

### G0 Preflight
- [ ] Đọc AGENTS.md và contract 00/01/02/03/06/07. Ghi ACK và D IDs vào PROGRESS. Kiểm Git: branch, HEAD, status.

### T1 Cắt khung RAW đúng vùng ảnh (OD-1, OD-3)
- [ ] **Witness đỏ:** test non-Qt cho `raw_crop_box`, dùng `ImageSizes` giả của sample_342:
  - khung đầu vào (5120, 7168, 3) → vùng 4672×7008 bắt đầu (8, 12);
  - trường hợp dọc (đã xoay);
  - sizes thiếu crop thì trả nguyên khung.
- [ ] Viết `decode_raw_sensor`.
  - Đề xuất: postprocess với `user_flip=0`, cắt theo crop margins, rồi xoay theo `sizes.flip` bằng numpy.
  - Bắt buộc: kiểm chiều và tỉ lệ so với ảnh nhúng trên probe thật.
- [ ] Nối vào `load_raw_sensor_rgb`, `face_detail._source`, `variant_landmarks._source_rgb`, `full_preview._decode_raw`, theo bảng impact.
- [ ] **Probe đọc-chỉ** trên 6 ảnh của `[dataset] file` (chỉ đọc nguồn). Đạt khi:
  - tỉ lệ khung = tỉ lệ ảnh xem trước (lệch ≤ 0,005);
  - tương quan ≥ 0,94;
  - `validate_raw_source` nhận khung;
  - ghi số mặt chuyển sang `WOULD_REFINE`.

### T2 Giải mã RAW nhiều luồng, ảnh giống hệt (thay cho phương án nửa độ phân giải đã bỏ)
- [ ] `_serve` đặt `OMP_NUM_THREADS` theo số luồng giải mã của kế hoạch T6 (mặc định 1 nếu không có kế hoạch), **trước** lần giải mã đầu tiên trong lane.
- [ ] Kiểm: hash mảng điểm ảnh giống hệt giữa 1 và N luồng trên ảnh RAW thật (đọc-chỉ).
- [ ] Ghi vào PROGRESS: số mặt `SOURCE_CROP` và thời gian trên 20 ảnh (`raw_decode_exp.py`, chỉ chế độ đủ, khung đã cắt), làm mốc cho G5.

### T3 Version, cache, lane
- [ ] `RAW_QUALITY_VERSION = 4` cùng validator và mọi chỗ kiểm version (bảng impact). Test: version 3 giữ hành vi cũ, version 4 bật khung mới.
- [ ] Tách khoá cache quan sát RAW theo version khung (G1 chốt cách làm). Test: v3 và v4 không dùng chung quan sát.
- [ ] Lane profile: hậu tố version trong `media_class` cho RAW.

### T4 Nạp trước đợt kế tiếp cho pool (OD-4)
- [ ] **Witness đỏ:** test non-Qt dùng pool giả có ghi thứ tự `score_batch`. Hiện tại đợt N+1 chỉ được nạp sau khi đợt N tiêu thụ xong.
- [ ] Sửa vòng lặp: đọc trước tối đa 1–2 đợt quét và gọi `score_batch` cho chúng trước khi tiêu thụ kết quả đợt hiện tại.
  - Giữ thứ tự tiêu thụ và `route_scored`.
  - `misses` được tính trên `records` tại thời điểm nạp; G1 phải xác nhận ảnh của đợt sau không phụ thuộc kết quả đợt trước, nếu có thì nạp trước chỉ các ảnh độc lập.
- [ ] Test xanh: thứ tự, tập ảnh, hủy giữa chừng.

### T5 Ghi theo lô ở bước kiểm tra cuối (OD-4)
- [ ] **Witness:** đo trong test `put_observation` N lần (mỗi lần một transaction).
- [ ] Gom các lần ghi quan sát của pass final_verify vào transaction theo lô (ví dụ 32 ảnh). Giữ kiểm nguồn từng ảnh trước khi đưa vào lô.
- [ ] Test xanh: đọc lại giống hệt ghi đơn; lỗi giữa lô không làm hỏng ảnh đã ghi.

### T6 Nút "Dùng tối đa tài nguyên" (OD-5)

**Cài đặt chung:** thêm ô `Dùng tối đa tài nguyên (máy sẽ chậm khi làm việc khác)`, khoá `performance/max_resources`, mặc định tắt. Giá trị được chốt lúc bấm Phân tích và ghi vào log `V11_ANALYSIS_PLAN` (`resource_mode`).

Số liệu căn cứ: bảng "Khung đủ độ phân giải" ở trên (máy test 14 nhân thật / 28 luồng, 16 GB).

| | Tắt (Cân bằng) | Bật (Tối đa) |
|---|---|---|
| Số tiến trình | min(lane theo RAM, max(2, nhân thật ÷ 2 − 1)) → máy test: 6 | min(lane theo RAM, max(2, nhân thật − 4), 16) → máy test: 10 |
| Luồng ONNX / luồng giải mã RAW mỗi tiến trình | 3 / 3 | 2 / 2; nếu RAM chỉ cho ít tiến trình hơn thì tăng tới 3 / 3 |
| Tổng luồng | ≤ số luồng logic × 2/3 | ≤ số luồng logic − 4 |
| RAM chừa cho Windows / việc khác | như hiện nay: max(2,5 GiB, 15% RAM) | max(1 GiB, 6% RAM) |
| Độ ưu tiên tiến trình | Below normal (máy vẫn mượt) | Normal |
| Không bao giờ | vượt số nhân thật − 2 | vượt số nhân thật − 2 (giả lập: 12 lane đủ khung cạn RAM, không nhanh hơn) |
| Máy test (giả lập) | 1,36 giây/ảnh, 4,8 GB RAM, CPU 40% | 1,20 giây/ảnh, 7,9 GB RAM, CPU 54% |

- Các hệ số (÷2 − 1, − 4) hiệu chỉnh trên **một máy**. Máy 64 GB của chủ có thể khác: G5 đọc `V11_ANALYSIS_PLAN` + tốc độ để chỉnh lại nếu cần (D014: tối đa hai lần chỉnh).
- Arena ONNX tắt trong worker ở cả hai mức: tiết kiệm 0,7–0,9 GB khi nhiều lane, tốc độ không đổi.
- Áp dụng cho mọi loại ảnh. Số liệu chỉ có cho RAW trên máy test; JPG và máy 64 GB của chủ sẽ đo ở G5.
- [ ] **Witness đỏ:** test non-Qt cho `plan_lanes(..., mode=...)` với máy 14/28 nhân, 16 GB, lane 650 MB / spike 1,1 GB:
  - Cân bằng → 6 × 3;
  - Tối đa → 10 × 2;
  - Tối đa khi RAM chỉ đủ 6 lane → 6 × 3;
  - gọi cũ không có `mode` → kết quả như trước.
- [ ] Sửa `perf_planner.plan_lanes` (thêm `mode`, trả về số luồng). `analysis_pool` truyền số luồng vào lane: `_serve` dùng `set_worker_thread_limit(threads)` và `OMP_NUM_THREADS` (T2) thay cho 1 cố định. Đặt độ ưu tiên tiến trình lane.
- [ ] `session_factory.make_session`: `enable_cpu_mem_arena = False` khi chạy trong lane.
- [ ] `desktop/general_settings.py`: ô mới và lưu/đọc khoá. `app.py`: truyền mode vào `RunStrategy` (thêm field `max_resources`).
- [ ] Test xanh: planner, chuỗi chọn mode (non-Qt), arena trong lane.

### G3 Verify lean
- [ ] AST và `git diff --check` các file đổi.
- [ ] Chạy test mới, `tests/unit/test_v11_3_quality.py`, `tests/test_v11_19_modes_logic.py`, cụm test keep budget đã có.
- [ ] Không chạy Qt, full suite hay album.

### G4 Build
- [ ] `build.cmd` (DEV_CANDIDATE). Kiểm build-report, không có `models/` cạnh EXE, `runtime_model_relative_path` đúng.

### G5 Owner run
- [ ] Chủ: **Phân tích mới** `[dataset] file` và `[dataset]` bằng EXE mới. Báo tổng thời gian.
- [ ] Chủ: mở "Xem lớn" vài ảnh RAW (ngang và dọc), kiểm hết viền thừa.
- [ ] Chủ: chạy bộ 576 một lần với "Dùng tối đa tài nguyên" **tắt** và một lần **bật**; thử làm việc khác lúc đang chạy ở mức tắt.
- [ ] AI đọc log lượt đó:
  - thời gian từng giai đoạn so với 23,6 phút (576) và 31,6 phút (1689);
  - tỉ lệ thời gian tiến trình làm việc (mục tiêu ≥ 85%);
  - số mặt `SOURCE_CROP`;
  - lane và RAM;
  - số Đạt/Duyệt/Bỏ so với v1.0.0 (274/12/147/143 ở lượt cũ cùng bộ);
  - danh sách ảnh đổi kết quả để chủ xem.

## QA manifest

| Selector / evidence | Trigger | Budget | Status |
|---|---|---|---|
| AST + `git diff --check` | mỗi nhóm sửa | < 1 phút | NOT_RUN |
| test `raw_crop_box`, chọn loader theo version, cache key, media_class | T1, T3 | < 2 phút | NOT_RUN |
| `test_v11_3_quality.py`, `test_v11_19_modes_logic.py`, cụm keep budget | T3 | < 3 phút | NOT_RUN |
| probe đọc-chỉ 6 ảnh RAW | T1 | < 3 phút | NOT_RUN |
| hash giải mã 1 vs N luồng + 20 ảnh khung đủ đã cắt | T2 | < 6 phút; chỉ chạy khi app của chủ không phân tích | NOT_RUN |
| test pool giả nạp trước đợt (T4), ghi lô (T5) | T4, T5 | < 2 phút | NOT_RUN |
| test `plan_lanes` mode, arena trong lane, RunStrategy (T6) | T6 | < 1 phút | NOT_RUN |
| giả lập lại `sim_pool.py` 72 RAW với code thật (thay hook) ở 2 mức | sau T6 | < 6 phút; chỉ khi app của chủ không chạy | NOT_RUN |
| DEV build | G4 | < 10 phút | NOT_RUN |
| Owner GUI + real run 576 | G5 | OWNER | UI_PENDING_OWNER / PERFORMANCE_NOT_TESTED |

**Retry budget:** theo D014. Nếu T1 không cắt đúng sau hai hướng thì BLOCKED, giữ loader cũ, báo chủ.
