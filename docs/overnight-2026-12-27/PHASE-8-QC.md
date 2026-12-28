# Phase 8 · Đo lọc lại trên hai bản sao và kiểm tra hồi quy

[Hợp đồng](../engineering-contract/00-START-HERE.md) · [Kế hoạch](PLAN-V2.md) · [Checkpoint](EVIDENCE-LOG.md) · [Hai thông báo thật đã xác minh](PHASE-7-QC.md)

PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD. Trước Phase 8 cây sạch, HEAD và upstream `da0f092609f2fbbaa81d6e46ffd3381fe83bde88` trên `overnight/2026-12-27-quality-perf`. Chỉ sửa báo cáo này và EVIDENCE-LOG. Không mở DB thật của chủ, kể cả bảng thông báo. Không thay đổi chính sách hay cấu hình mặc định.

## 1. Phạm vi đo

- Lượt thật TEST1 v9 dùng build f220b97, budget v8 kiểu content, 365 Đạt. TEST1 v6 dùng fcc89a8, count 250, 250 Đạt. Hai thông báo và các bản tổng kết không chứa đủ tham số Gu, lịch sử thao tác, cache và trạng thái máy để dựng lại chính xác hai lượt này. Không nhập Gu phỏng đoán vào kết quả.
- Dùng [phiên thử Setup](RAW-576-SETUP.md) `[private-id]`. Mỗi lượt có tiến trình mới và bản sao riêng của catalog thử, checkpoint, cấu hình thử và thumbnail. Đầu vào giống nhau theo SHA-256. Mở qua MainWindow.reopen_history_entry trên mã hiện tại rồi gọi refilter_saved_run. Gu OTIS mặc định v1, Ít duyệt, workflow 3, selector 4, budget v9, 25–30%. Không có thao tác phân tích mới. Cùng 576 ARW chỉ đọc, tổng 22.482.157.568 byte. Kiểm danh sách, kích thước và mtime_ns trước và sau, hash DB thử gốc và model. Không xóa cache hệ điều hành.
- Lệnh cục bộ `python -B launch8.py r1 probe2.py`, sau đó `r2`, từ repo với đường dẫn script trong `build/overnight-20261227/phase8-qc/`. Các tên biên nhận dưới đây tính từ đó. Python .venv-build, tools.qa_v5.run_child 720 giây/lượt, AppData và TEMP cách ly, Qt offscreen theo ngoại lệ PLAN-V2. Phiên OTIS có sẵn PID 22040 không tăng I/O trong mẫu 3 s trước mỗi lượt. CPU máy 5,7% và 5,5%, RAM trống 7,11 và 7,18 GB. Mã đo chỉ bọc hàm trong bộ nhớ bằng perf_counter, có chi phí đo.
- Giữ biên nhận lỗi `one/`. Công cụ gọi policy_disposition sai chữ ký khi kiểm đầu vào, dừng trước khi lọc lại. Sửa riêng hàm chuyển đổi của probe, không sửa app. Hai lượt tính dưới đây đều dùng probe2.py.

## 2. Kết quả hai lượt

**Không tái hiện thời gian 315 giây.** Đồng hồ tương ứng với thông báo cho 143,635 và 139,112 giây. Cả hai khớp 576/576 ảnh trên 21 trường. Chi phí lớn nhất quan sát được là kiểm tra fingerprint nguồn, chiếm 56,0% và 55,4% tổng thời gian. Không đủ chứng cứ gán 184,5 giây chênh lệch của TEST1 cho bước này.

| Pha không chồng thời gian, đơn vị giây | R1 | R2 |
|---|---:|---:|
| source_matches_saved, 576 lần kiểm toàn bộ họ tệp | 80,474 | 77,033 |
| Dựng phần còn lại của context, gồm kiểm model | 1,799 | 1,711 |
| Kiểm tính hợp lệ của phép đo và phạm vi nguồn | 0,867 | 0,880 |
| Sao chép, phân loại lại trước gom nhóm và dọn dữ liệu tạm | 2,793 | 2,754 |
| Nạp thumbnail phân tích | 6,407 | 6,483 |
| Dựng cảnh và nhóm qua preview_scenes | 13,045 | 12,859 |
| So cặp, xếp hạng và chọn theo ngữ cảnh qua apply_delivery_contexts | 15,509 | 15,068 |
| Xét ảnh bàn | 0,020 | 0,022 |
| Hạn mức theo KEEP_BUDGET_SUMMARY | 17,749 | 17,473 |
| save_settings + update_decisions + update_run_settings | 2,671 | 2,662 |
| Thay dữ liệu lưới, lọc hiển thị và cập nhật bộ đếm | 0,301 | 0,171 |
| Phần dư gồm điều phối, transaction commit, chuẩn bị và ghi trace | 2,000 | 1,996 |
| **Tổng trước thông báo** | **143,635** | **139,112** |
| Trong tổng, ngoài hạn mức | 125,886 | 121,639 |
| Gửi thông báo kết quả trong ứng dụng | 0,077 | 0,079 |
| **Tổng đến khi refilter_saved_run trả về** | **143,712** | **139,191** |

Đo từ khi vào hàm đến ngay trước _notify_committed_result để gần nhất với đồng hồ elapsed_s làm tròn xuống. Từng hàng làm tròn độc lập. Mở lịch sử diễn ra trước, 7,344/7,356 s đến sẵn sàng, gồm 1,184/1,154 s HISTORY_METADATA. Vẽ lại viewport offscreen sau khi trả về khoảng 0,047 s mỗi lượt. Đây không phải phép đo phản hồi trên desktop thật.

**Phép đo và cache**

- Cả hai lượt có 576 context hợp lệ. Worker bắt đầu với preview trống (cold), scene_hit, grouping_hit và v10_ranking_hit đều false. Dùng lại quan sát mặt và chất lượng, dựng lại cảnh và so cặp. Sau khi xong quantity_ready và baseline_ready đều true. Không chạy mới toàn bộ pipeline. Có 19 thumbnail trong RAM trước lọc, 557/557 lần get_analysis có dữ liệu, không gọi _decode_verified_thumbnail.
- Trong từng trace, SFace có 320 sự kiện tra cứu với tổng 448 ứng viên và 147 hit, có thể lặp. 347 lần IdentityRun.collect đều ở cached_only, không chạy nhận diện SFace mới. Riêng bước hạn mức có vector ở 34/289 khung đủ điều kiện, DINO vẫn mã hóa 210 chủ thể và 25 bố cục, subject_ms tương ứng 12,767/12,550 s. Fit cuối mất 0,317/0,303 s. Đây là thời gian con trong hạn mức.
- Bên trong xử lý theo ngữ cảnh, retrieve mất 0,074/0,084 s. Hai lần gọi rank_editorial trên mỗi lượt cộng dưới 0,001 s. Không gán toàn bộ hơn 15 s của bước này cho việc sắp hạng. Phần lớn thời gian ở ngoài hai hàm đó. Chưa đo riêng từng phép so cặp.
- Lưới và catalog sau lưu khớp nhau. So với snapshot và po-field.json, 0/576 khác biệt ở cả hai lượt trên 21 trường gồm nhóm, lý do, neo, đại diện, liên kết, tư thế, cảnh báo, vai trò bàn, manual và merge. Không có ảnh lật. Kết quả 172 Đạt, 240 Dự phòng, 68 Duyệt, 96 Bỏ. Đây là so với Gu thử ban đầu, không đối chiếu ID của DB chủ.

### Khoanh vùng chênh lệch và đề xuất

Lần thật 315 s có 293,163 s ngoài hạn mức. Hai lượt thử ngắn hơn tổng thực 171,365/175,888 s, riêng phần ngoài hạn mức ngắn hơn khoảng 167,3/171,5 s. Lần thật 130 s có khoảng 108,6 s ngoài hạn mức. Không đủ điều kiện tính tăng tốc giữa các bản. Trạng thái cache hệ điều hành, tải I/O và Gu tại thời điểm 02:22 không được tái tạo.

1. **Đã đo được chi phí xác minh.** source_matches_saved gọi capture_source_fingerprints, đọc tuần tự và kiểm SHA-256, metadata cho từng họ tệp. `source_sha_ms` của worker còn gộp kiểm model, nên bảng dùng thời gian bọc trực tiếp hàm. Giữ kiểm toàn bộ nguồn. Không thay SHA bằng mtime và kích thước.
2. **Nhánh tốn thêm I/O cần đo ở lần thật.** Nếu thiếu cả hai loại thumbnail, _decode_verified_thumbnail xác minh lại trước và sau giải mã. `thumb8.py` dùng JPG giả và đếm lời gọi. Khi trượt cache có 2 lần tra, 2 lần hash bổ sung, 1 giải mã và 1 lưu. Khi trúng cache không hash bổ sung hoặc giải mã. Khi cố ý làm sai fingerprint trong RAM, lần hash đầu chặn giải mã. Cả ba đối chứng đạt. Chưa có bằng chứng nhánh này chạy ở 02:22. look_thumbnail=413 chỉ cho biết ảnh có sẵn khi đến bước hạn mức.
3. **Chưa sửa sản phẩm.** Đề xuất ghi số đếm hit/miss, số byte xác minh theo mục đích, thời lượng đọc nguồn, giải mã bổ sung, so cặp, ghi DB và UI cùng trace_id mỗi lượt. Chỉ khi xác nhận nhiều cache miss mới ưu tiên sửa nguyên nhân mất thumbnail hoặc lệch khóa. Nếu thời gian chủ yếu thuộc lượt hash bắt buộc, thử đối chứng đọc song song có giới hạn theo thiết bị, giữ kiểm tra thay đổi và hủy. Chưa có bằng chứng cho phép bỏ kiểm nguồn, đổi ngưỡng hoặc thay đổi quyết định.

### Biên nhận hiệu năng

`check8.py` đối chiếu trace, phiên, generation, snapshot, hạn mức và tổng. `r1/` và `r2/` chứa receipt.json, stats.json, fields.json, gui.jsonl cùng log riêng. Cả hai generation 1, exit 0, đóng sạch, không còn PID thuộc supervisor. Thời gian supervisor gồm khởi động và kiểm chứng.

| Lượt | PID | Giây supervisor | Trace lọc lại | SHA-256 stats.json |
|---|---:|---:|---|---|
| R1 | 29520 | 158,922 | [private-id] | [private-digest] |
| R2 | 28080 | 154,844 | [private-id] | [private-digest] |

## 3. Kiểm tra bổ sung

### Cài đặt và giới hạn số lượng

Chạy ba tiến trình Qt offscreen nối tiếp trên cùng thư mục thử mới, tách khỏi hai bản sao album. `settings.py` gọi GeneralSettingsDialog.save_destination để lưu Boost qua QSettings, ProfileStore.save/set_default và ProfileController.snapshot để kiểm cấu hình thực dùng khi mở lại. Cả ba đóng sạch, biên nhận `saved/settings1..3/receipt.json`.

| Lần mở | Bằng chứng |
|---|---|
| 1 | Boost mặc định bật. Tắt, tạo Gu “Giữ ảnh thử” ở Ít duyệt, đặt mặc định, 157 ảnh, tối đa 2 ảnh cùng tư thế. Gu gốc giữ nguyên. |
| 2 | Đọc lại đúng Boost tắt, auto bật, max_resources tắt. Khớp toàn bộ snapshot đã ghi và Gu mặc định đã chọn. Bật Boost và chuyển Gu thử sang khoảng 21–28%. |
| 3 | Boost, auto và max_resources đều bật. Khớp Gu đúng phiên bản, khoảng 21–28%, pose_cap=2, cấu hình gốc nguyên vẹn. |

### Tạm dừng, tiếp tục và hủy

`tests8.py control lifecycle` qua run_child, pytest với pytestqt offscreen, **9/9** trong 9,06 s. Xem `control/results.xml`. Không chạy toàn suite. Dữ liệu ở tmp riêng.

- `test_gate8.py::test_pause_resume_midway` dừng AnalysisWorker đúng sau 2/6 JPG giả, 200 ms không thêm kết quả, tiếp tục đến 6 ID khác nhau. Hash nguồn giả giữ nguyên.
- `test_paused_worker_honors_cancel_and_stops_emitting` hủy sau 1/12 khi đang dừng, không phát thêm kết quả. `test_cancel_restart_can_resume_committed_partial_metrics` hủy sau 1/3 ảnh, mở lại checkpoint, xử lý đúng 2 ảnh còn thiếu, đủ 3 kết quả. Các ca này dùng đầu vào giả và thay provider hoặc đường dẫn model trong fixture.
- Hai ca `test_run_generation_and_cancel.py` kiểm tiến trình, loại sự kiện cũ và hoàn thành sau khi gom nhóm. Một ca `test_pause_resume_cancel_retry.py` kiểm token, ba ca `test_boost_setting.py` kiểm di trú, ánh xạ số worker và nhãn. Phạm vi này không chứng nhận việc ngắt mọi lời gọi model thật trên GUI của chủ.

### Đối chiếu ứng viên và bộ cài đã phát hành

`contents.py` đọc lại ứng viên DEV `100cedea3900-20046-15718`, Setup hiện có và thư mục candidate của lần [cài thử](SETUP.md). DEV đúng 2 tệp **OTIS_CULLING.exe**, **build-report.json**, không có models cạnh EXE. Thư mục cài thử đúng 14 tệp. Hai tệp trên trùng DEV, 12 tệp dưới models trùng cả `runtime_model_sha256` và repo/models. Không thừa hoặc thiếu tệp.

| Nhóm | Tên tệp dưới models |
|---|---|
| Mặt và mắt | blinkcnn.onnx, face_detection_yunet_2023mar.onnx, face_recognition_sface_[private-id].onnx, face_recognition_sface_[private-id].onnx.manifest.json |
| Đặc trưng ảnh | clip_vision_uint8.onnx, dinov2_small_uint8.onnx, pca_dinov2_32.npz |
| Tư thế và phân vùng | hand_landmarker.task, pose_landmarker_lite.task, selfie_multiclass.onnx |
| Giấy phép, nguồn gốc | SFACE-LICENSE.txt, SFACE-PROVENANCE.json |

SHA-256 Setup 325.443.363 byte `1986911a1728b745caafeb25e272ca5732e884e6e2e32d1b4b227defbf9f9ca6`. EXE ứng viên `6ab89111d77635c3e11f64e6594a5b56efc7e7d1151732be3c332cf9ff323f0d`. Danh sách hash `inventory.json` có SHA-256 `63c7938fb60d129bc3ddb3ae1b6f1b5559b9b3c7b0a3735134d7cfff79c93160`. EXE gốc khớp mốc trước. Không chạy lại installer, build hoặc truy cập Drive. Chưa kiểm nâng cấp, gỡ cài, DPI và nghiệm thu trên máy đích.

### Mã không dùng và trùng lặp

`scan8.py` mở rộng phép quét Phase 6 tới `git diff 2ac045e da0f092 -- src`, 31 tệp. Không có tên hàm thay đổi chỉ xuất hiện một lần trong các tệp Python Git theo dõi. Không có cặp thân hàm trùng AST dài từ 6 dòng trong 31 tệp với ít nhất một hàm thay đổi. Phép quét có thể bỏ sót tham chiếu trong chuỗi, mã tương tự hoặc hàm trùng tên ở lớp khác. Chưa có bằng chứng an toàn để xóa mã.

## 4. Trạng thái

CODE_UNCHANGED · TARGETED_CHECKS_PASS · NO_BUILD · GUI_PENDING_OWNER · PERFORMANCE_OBSERVED trên hai bản sao · nguyên nhân chậm riêng TEST1 NOT_VERIFIED. Các phép kiểm bổ sung chưa phát hiện lỗi sản phẩm mới. Chưa chứng minh bão hòa toàn bộ hoặc chất lượng thẩm mỹ. Không thay bản đã phát hành. Chủ nghiệm thu giao diện và đối chiếu log khi có lượt thực tiếp theo.
