# OTIS v11.20 — Sửa khung RAW bị lệch và tăng tốc phân tích RAW

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (một agent chính, D011). Mỗi bước là một checkbox `- [ ]`.

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.1 cùng 01, 02, 03, 04, 06, 07 (đã đọc trong phiên 2026-12-09/10). `PLAN_CONTRACT_ACK=v1.1`.

**D IDs áp dụng:** D001–D006 và D009–D016.
- **D007 áp dụng trực tiếp.** Plan này đổi khung ảnh mà các phép đo mặt và tay dùng khi phân tích RAW mới.
  - Gắn version `raw_quality_version = 4`, chốt tại lúc bắt đầu Phân tích, giống revision 3.
  - Lọc lại và lịch sử cũ giữ nguyên kết quả cũ.
- D008 không áp dụng.

**Trạng thái:** DRAFT, chờ chủ duyệt OD-1..OD-3.

**Baseline:** `v9/update`, HEAD `5c5d8a3`, ahead origin 22 commit, working tree sạch. Kiểm lại ở G0.

**Build mode:** `DEV_CANDIDATE`. Bản cài v1.0.1 chỉ làm khi chủ yêu cầu riêng sau G5.

**GUI / real-run:**
- Chủ chạy **Phân tích mới** bộ `[dataset] file` bằng EXE mới.
- AI đọc log `ASSET_STAGE_TIMING`, `V11_WORKER_RESULT`, `RESOURCE_SAMPLE` và `KEEP_BUDGET_SUMMARY` của đúng lượt đó.

**Ngoài phạm vi:**
- Bước "kiểm tra lại lần cuối" (~1,7 phút) và bước chọn ảnh Đạt (~1,7 phút).
- Bật GPU.
- Đổi ngưỡng nhắm mắt/mờ.
- Đổi model.
- Ảnh JPG.

**Goal:**
1. Khung RAW giải mã đúng vùng ảnh thật, để bước soi kỹ mặt nhỏ và bước đo tay/tư thế trên ảnh gốc thực sự chạy.
2. Rút thời gian phân tích bộ 576 RAW từ 23,6 phút xuống khoảng 13–15 phút trên máy test 16 GB. Đây là ước tính, sẽ đo ở G5.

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

## Quyết định cần chủ duyệt

| ID | Câu hỏi | Đề xuất | Hệ quả |
|---|---|---|---|
| OD-1 | Sửa cắt khung RAW (bật lại soi kỹ mặt nhỏ và đo tay trên ảnh gốc) cho các lần Phân tích mới? | **Có** | Kết quả mắt và tay ở **mặt nhỏ** có thể đổi so với v1.0.0, vì app đo trên ảnh nét hơn. Album cũ chỉ đổi khi Phân tích lại. |
| OD-2 | Độ phân giải khung RAW sau khi sửa | **AI chọn theo luật ở T2**: dùng nửa độ phân giải nếu ≥ 19/20 ảnh cho cùng quyết định và cùng trạng thái mắt ở các mặt được soi; nếu không thì giữ đủ độ phân giải. | Nửa độ phân giải nhanh hơn ~2,5 lần mỗi ảnh. Đủ độ phân giải an toàn hơn cho mặt rất nhỏ. |
| OD-3 | Sửa luôn viền thừa ở "Xem lớn" ảnh RAW? | **Có**, luôn dùng đủ độ phân giải, không theo OD-2 | Chỉ đổi hiển thị, không đổi quyết định. |

## Impact map (G1 phải kiểm lại trên source thật)

| File / symbol | Action | Bất biến cần giữ | Kiểm tra |
|---|---|---|---|
| `analysis.py`: hàm mới `decode_raw_sensor(path, *, half=False)` và hàm thuần `raw_crop_box(sizes, shape, half)` | EDIT | Cùng cờ `use_camera_wb`, `no_auto_bright`, 8 bit, sRGB. Giữ giới hạn 80 MP. Ảnh dựng đúng chiều như hiện nay. | test non-Qt cho `raw_crop_box` (ngang, dọc, half, sizes thiếu hoặc lệch) |
| `analysis.py: load_raw_sensor_rgb` | EDIT | Chữ ký giữ nguyên. Thêm tham số `half` mặc định False. | như trên |
| `engine.py` ~336: chọn loader cho `FrameLease` | EDIT | Chỉ khi `raw_quality_version >= 4` mới dùng khung mới (đã cắt, half theo T2). Version cũ dùng loader cũ y nguyên. | test chọn loader theo version |
| `models/face_detail.py: _source` | EDIT | Nhánh không có lease (đường cũ) dùng `decode_raw_sensor` đã cắt khi version ≥ 4. Gate tỉ lệ/tương quan giữ nguyên ngưỡng. | probe đọc-chỉ T1 |
| `models/variant_landmarks.py: _source_rgb` | EDIT | Như trên. Gate 0,015 giữ nguyên. | probe đọc-chỉ T1 |
| `media/full_preview.py: _decode_raw` | EDIT (OD-3) | Luôn đủ độ phân giải, đã cắt. Giữ `MAX_PIXELS`. | chủ xem bằng mắt |
| `otis_profiles.py`: `RAW_QUALITY_VERSION = 4`, `raw_quality_revision_enabled`, `raw_quality_nearby` | EDIT | Version 1/2/3 giữ nguyên hành vi. Version 4 bao gồm mọi thứ của 3 cộng khung mới. | `tests/unit/test_v11_3_quality.py` cập nhật + test mới |
| `lean_pair_v10.py`, `lean_selector_v10.py`, `engine.py`, `media/motion_blur.py`, `culling/table_toast.py`: các chỗ kiểm `in (2, 3)` / `== 3` | EDIT | Version 4 kế thừa đúng nhánh của 3. File `table_toast.py` mixed EOL: sửa một dòng, giữ EOL. | grep không còn chỗ sót `raw_quality_version` |
| `domain/settings.py`: validator `raw_quality_version` | EDIT | Chấp nhận 4. | test validator |
| Cache: `storage/observation_cache.py` / `analysis_checkpoints` | CONDITIONAL | Quan sát RAW đo bằng khung cũ **không được** dùng lại như mới cho run version 4. G1 phải chỉ rõ khoá cache và cách tách (thêm version khung vào chữ ký RAW), không xoá cache cũ. | test khoá cache khác nhau giữa v3 và v4 |
| `performance/lane_profile.py: media_class` | CONDITIONAL | Lane profile `RAW-32` đo theo khung cũ (956 MB/lane). Thêm hậu tố version để lần đầu đo lại, không dùng số cũ. | test media_class |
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
  - trường hợp `half` (chia đôi, làm tròn an toàn);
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

### T2 Chọn độ phân giải khung (OD-2)
- [ ] Chạy lại `raw_decode_exp.py` trên cùng 20 ảnh với khung đã cắt, so đủ và nửa độ phân giải. Ghi:
  - thời gian;
  - số mặt `SOURCE_CROP`;
  - trạng thái mắt từng mặt;
  - vấn đề và quyết định.
- [ ] Áp luật OD-2. Ghi kết quả và lựa chọn vào PROGRESS (PD-…). Nếu chọn nửa độ phân giải thì loader version 4 dùng `half=True`.

### T3 Version, cache, lane
- [ ] `RAW_QUALITY_VERSION = 4` cùng validator và mọi chỗ kiểm version (bảng impact). Test: version 3 giữ hành vi cũ, version 4 bật khung mới.
- [ ] Tách khoá cache quan sát RAW theo version khung (G1 chốt cách làm). Test: v3 và v4 không dùng chung quan sát.
- [ ] Lane profile: hậu tố version trong `media_class` cho RAW.

### G3 Verify lean
- [ ] AST và `git diff --check` các file đổi.
- [ ] Chạy test mới, `tests/unit/test_v11_3_quality.py`, `tests/test_v11_19_modes_logic.py`, cụm test keep budget đã có.
- [ ] Không chạy Qt, full suite hay album.

### G4 Build
- [ ] `build.cmd` (DEV_CANDIDATE). Kiểm build-report, không có `models/` cạnh EXE, `runtime_model_relative_path` đúng.

### G5 Owner run
- [ ] Chủ: **Phân tích mới** `[dataset] file` bằng EXE mới. Báo tổng thời gian.
- [ ] Chủ: mở "Xem lớn" vài ảnh RAW (ngang và dọc), kiểm hết viền thừa.
- [ ] AI đọc log lượt đó:
  - thời gian từng giai đoạn so với 23,6 phút;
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
| thử nghiệm 20 ảnh đủ / nửa độ phân giải | T2 | < 12 phút; chỉ chạy khi app của chủ không phân tích | NOT_RUN |
| DEV build | G4 | < 10 phút | NOT_RUN |
| Owner GUI + real run 576 | G5 | OWNER | UI_PENDING_OWNER / PERFORMANCE_NOT_TESTED |

**Retry budget:** theo D014. Nếu T1 không cắt đúng sau hai hướng thì BLOCKED, giữ loader cũ, báo chủ.
