# Phase 10 · Bảo toàn luật rung khi đổi Gu và kiểm nguồn RAW

`PLAN_CONTRACT_ACK=v1.1` · D001–D016 · NO_BUILD · [Kế hoạch](PLAN-V2.md) · [Nhật ký](EVIDENCE-LOG.md) · [Đối chứng Phase 9](PHASE-9-QC.md)

G0 trên `overnight/2026-12-27-quality-perf`, HEAD 95bae42c91eb9f01e3fea537b878c5beee68006b trùng upstream và cây sạch trước khi làm. Muse chấp nhận bằng chứng Phase 9 ở mức báo cáo. **Muse chưa xác minh push trực tiếp**, Desktop Commander trả FAILED no result, lần kiểm trực tiếp gần nhất lúc 08:29 ở 3c35458. Các đối chiếu Git sau đó do Codex thực hiện.

## M1 · A030 lọt Đạt sau khi chuyển Gu

**Tái hiện.** [Kiểm thủ công]([private-table-removed]) ghi vệt kéo trên chữ và hoa. Trong bản sao Setup `[private-id]`, chỉ A030 có `severe_raw_motion`, bản 2, góc 90°, 4 vùng. Engine xác nhận hướng rung trên hai kích cỡ ảnh nguồn 450 và 600 px. Phase 9 a2 giữ nguyên bằng chứng nhưng lọc lại bằng Gu QC9 cho Đạt, NO_ISSUE. Đây là Gu sao chép Ít duyệt, workflow 3, selector 4, budget v8 theo nội dung. Không có kết luận về A030 trong phiên TEST1 thật.

**Nguyên nhân.** Khi thay ID Gu, `otis_profiles.snapshot_settings` không mang theo phiên bản chất lượng của phiên gốc. Đây là ràng buộc bảo vệ các luật khác. `media.motion_blur.has_severe_raw_motion` trước sửa chỉ nhận bằng chứng nếu có cờ đó. Vì vậy `decision_policy.evaluate` không kích hoạt MOTION_BLUR dù phép đo còn hợp lệ.

**Sửa.** Tách điều kiện cảnh trống dùng chung với `severe_raw_motion_scope`. Khi không có cờ phiên, chỉ nhận lại bằng chứng v2 cho RAW thuộc Gu tùy chỉnh hợp lệ, selector 4. Giữ các điều kiện có sẵn gồm 4–9 vùng, không xung đột cặp, đã đo tư thế, không có người hoặc mặt, cho phép xét mờ. Vẫn qua luật Gu và lựa chọn tay. Không bật đo mới, không gắn lại raw_quality_version hay context_review_version. Không đổi ngưỡng, quota, cache, model hoặc DB lịch sử. Không mở rộng nhánh này cho JPG, Gu gốc thiếu phiên bản hoặc bằng chứng v1 chỉ có thumbnail.

**Test.** Dùng `tests.py` trong `build/overnight-20261227/phase10-qc`, `tools.qa_v5.run_child` 120 s. Chọn `tests/unit/test_v11_3_quality.py tests/unit/test_v11_20_raw_speed.py -k "motion or copied_profile or snapshot_settings or version_checks_include_4"`. Trước sửa `red1/results.xml` có 1 lỗi đúng ca keep thay vì reject, 6 đạt. Sau sửa `green1/results.xml` đạt 7/7. Có ca âm bằng chứng yếu/sai phiên bản, JPG, mặt/người, tắt luật, tắt xét mờ, chọn tay, Gu gốc và không kế thừa cờ phiên.

**Replay.** Dùng `run.py` và `probe.py` cục bộ, supervisor 720 s, Qt offscreen, thư mục dữ liệu và DB thử mới mỗi lần. Đối chiếu manifest 576 RAW, model, SHA DB thử trước/sau. Không mở DB chủ, không ghi ảnh nguồn. Lượt `quality` gián đoạn sau heartbeat 50,719 s, không còn PID 12504/13856, không có receipt hay snapshot kết quả. Giữ nguyên thư mục, dùng `quality2` với cùng mã và công cụ đo. Đối chiếu `phase9-qc/a2` trên cùng dữ liệu đầu vào và policy trừ ID Gu sinh mới. `probe.py` gọi hàm xác minh thật, ghi bộ đếm và thời gian, kiểm DB đầu ra khớp bộ nhớ.

| Đối chiếu | Đạt | Dự phòng | Duyệt | Bỏ |
|---|---:|---:|---:|---:|
| Trước, a2 | 364 | 48 | 13 | 151 |
| Sau, quality2 | 363 | 48 | 13 | 152 |

- **Đúng 1/576 ảnh đổi quyết định, A030 Đạt → Bỏ**. NO_ISSUE → MOTION_BLUR nhờ xác nhận rung 4 vùng. Không ảnh nào khác đổi nhãn, lý do, đại diện, quan hệ thay thế, manual hoặc merge.
- `verify2.py` kiểm 21 trường. A030 là thành viên duy nhất của ks-0012. Khi bỏ loạt này, `keep_budget.py` đánh số tuần tự lại. 383 ảnh chỉ đổi series và pose, số loạt giảm đúng 1, hậu tố tư thế và tập thành viên từng loạt/tư thế giữ nguyên. 192 ảnh trùng cả 21 trường. `quality2/delta.json` chứa từng mã và giá trị trước/sau, SHA-256 `[private-digest]`.
- Trace `[private-id]`, generation 1, exit 0, không sót PID. Một luồng xác minh 576 SHA-256, 22.482.157.568 byte trong 79,998 s. Đến thông báo 146,121 s. SHA-256 fields.json `[private-digest]`. CODE_COMPLETE M1 · TARGETED_CHECKS_PASS · GUI_PENDING_OWNER.

## M2 · Xác minh theo cặp khi lọc lại toàn RAW

Mốc chất lượng đã đẩy `849534af44f3f93550020487da6d7cd472a4b234`, Codex kiểm HEAD trùng nhánh trên origin và cây sạch trước khi sửa M2. M2 không đổi bất kỳ luật phân loại nào.

### Cách vận hành và kiểm tra lỗi

- `workflows/reclassification_evidence._verified_sources` dùng tối đa hai tác vụ đọc khi tất cả bản ghi là RAW và không có source_proof. Chỉ cấp một cặp mỗi lần, trả kết quả theo thứ tự ban đầu, chờ đóng pool trước khi rời phạm vi. Một bản ghi, dữ liệu có JPG và đường proof tiếp tục tuần tự. Giữ nguyên `source_matches_saved` cho từng họ tệp, SHA-256 toàn bộ, kiểm danh tính trước và sau đọc, cổng I/O và kiểm hủy mỗi khối 1 MiB.
- Mỗi lần submit lấy một `copy_context()` riêng. Hai luồng dùng chung bộ đếm có khóa của `diagnostics.timing.perf_run`. Không gửi DB hay việc phân loại sang pool. Trên 5 RAW giả, dùng barrier buộc hai tác vụ cùng chạy, xác minh đúng thứ tự, đủ 5 hash và 35 byte. Có một bản ghi lẻ.
- `PermissionError` giữa lúc đọc khiến source_valid=False. Trước bổ sung thông báo, `redMessage` cho thấy lỗi nguồn dùng chung thông báo không khớp mô hình. Nay `ReclassificationWorker._check_current_evidence` báo “Không thể xác minh ảnh nguồn hoặc tệp đi kèm. Kiểm tra quyền đọc và xem tệp có bị thay đổi không.” Đây là trạng thái không xác minh được, không thể chỉ từ cờ này kết luận cụ thể thiếu quyền hay nội dung thay đổi. Giữ đường failed, evidence_unavailable, không có updated_records. Lỗi bằng chứng tư thế vẫn dùng thông báo riêng.
- Hủy ngay sau khối đầu tiên của tệp giả. Kiểm tra trước lần đọc kế tiếp ném FingerprintCancelled, không cấp cặp thứ hai, worker dừng rồi chỉ phát cancelled, không có contexts hay updated_records. Ca này kiểm biên trả kết quả của worker. Theo đường gọi `MainWindow._run_evidence_validation`, hủy dừng trước khi lưu và thông báo thành công. Không chạy giao dịch trên DB thật.
- `tests/integration/test_reclassification_evidence.py`, pytestqt offscreen qua supervisor 120 s, chọn `raw_pair or same_size_same_mtime or worker_cancellation or native_only_interruption or worker_delivers or strict_refilter_abstains`. `red2` thất bại đúng barrier trên đường tuần tự, `green2` 9/9. Ca thông báo `redMessage` thất bại đúng chuỗi cũ. Lượt cuối `greenMessage/results.xml` **12/12** gồm thay nội dung tệp chính và tệp đi kèm cùng kích thước, khôi phục chính xác mtime_ns, proof giữ ở luồng gọi, kiểm hủy, lỗi đọc, phân biệt lỗi mô hình. Không cộng dồn các lần chạy trùng.

### Phương pháp đối chiếu

Lượt b1 lúc 21:15:20 chạy khi máy ban đầu rảnh nhưng nhiều tiến trình OTIS khác bắt đầu từ 21:15:47. Trước khi có tổng thời gian đã loại lượt này khỏi cặp đo tốc độ. Vẫn ghi nhận 176,807 s đến thông báo, 56,983 s kiểm nguồn, 576 hash đủ byte, 0/576 khác biệt với M1. Trace `[private-id]`. Không dừng các tiến trình khác. Để tách ảnh hưởng tải máy và thay đổi thông báo, dùng bốn lượt riêng sau khi máy rảnh, có lấy mẫu tải ngoài trong từng lượt.

- Mỗi lượt khởi động tiến trình mới, cùng `probe.py` (SHA-256 `[private-digest]`). `control.py` nạp riêng mô-đun reclassification_evidence của 849534a từ Git vào RAM trước khi bắt đầu A, SHA-256 khớp đầu vào quality2. B dùng trực tiếp mô-đun đã sửa. Cùng worker gồm thông báo lỗi mới, cùng code A030, không thay tệp theo lượt đo.
- `verify2.py`, `compare.py`, `score.py` kiểm biên nhận, cờ thoát, thế hệ, hash đầu vào, policy, thời gian, bộ đếm và diff theo ID. Mốc lọc lại từ lúc vào refilter_saved_run đến lúc vào _notify_committed_result, không cộng mở lịch sử. Kiểm nguồn từ lúc vào source_matches_saved đầu tiên đến khi lời gọi cuối trả về, không cộng thời gian chồng nhau. Giữ kết quả nếu cả hai cặp giảm ít nhất 1% và cả 21 trường trùng khớp cho 576 ID.
- Bộ đo tạm dừng sau a10 vì giới hạn theo mẫu 5 s phát hiện I/O của tiến trình OTIS khác. Kiểm lại thấy hai đợt khoảng 94 và 88 MB, tổng 9,578 giây CPU ngoài trong cả lượt, không có đợt phân tích kéo dài như b1. Giữ biên nhận a10, chuyển cảnh báo tải giữa lượt sang ghi nhận để xem từng cặp. Giữ kiểm tải trước mỗi lượt. Không loại số liệu chỉ vì thời gian bất lợi. Hai cặp cùng máy, không kiểm soát cache đĩa của Windows.

### Kết quả ghép cặp

| Lượt | Bắt đầu +07 | Luồng | CPU trước (%) | CPU ngoài (s) | I/O ngoài (MB) | Kiểm nguồn (s) | Đến thông báo (s) | Trả về (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| a10 | 21:25:05 | 1 | 3,6 | 9,578 | 181,495 | 74,632 | 134,796 | 135,785 |
| b10 | 21:28:04 | 2 | 3,1 | 0,000 | 0,000 | 46,158 | 107,014 | 107,995 |
| b11 | 21:30:20 | 2 | 2,1 | 0,031 | 0,000 | 47,177 | 108,772 | 109,737 |
| a11 | 21:32:39 | 1 | 2,0 | 0,297 | 0,001 | 75,918 | 137,060 | 137,982 |

| Lượt | Trace | SHA-256 stats.json |
|---|---|---|
| a10 | [private-id] | [private-digest] |
| b10 | [private-id] | [private-digest] |
| b11 | [private-id] | [private-digest] |
| a11 | [private-id] | [private-digest] |

CPU trước là tỷ lệ sử dụng toàn máy trước chạy. CPU và I/O ngoài là mức tăng bộ đếm quan sát ở các tiến trình OTIS khác, không phải lưu lượng đĩa vật lý. Đỉnh RSS cây đo 915–919 MB. Cả bốn receipt exit 0, không còn PID của lượt đo. Cùng run ID thử của M1, generation 1 trên từng bản sao. Các hash của mô-đun và công cụ đo lưu trong inputs.json, control.json (A) và load.json.

| Chỉ số | A trung bình | B trung bình | Giảm ở a10/b10 | Giảm ở b11/a11 | Giảm theo trung bình |
|---|---:|---:|---:|---:|---:|
| Kiểm nguồn | 75,275 s | 46,667 s | 38,15% | 37,86% | 38,00% |
| Lọc đến thông báo | 135,928 s | 107,893 s | 20,61% | 20,64% | 20,62% |
| Lọc đến khi hàm trả về | 136,883 s | 108,866 s | 20,47% | 20,47% | 20,47% |

**Giữ tích hợp.** Tiết kiệm trung bình 28,035 s đến thông báo. Cặp đảo có rất ít tải ngoài vẫn giảm 20,64%. Mỗi lượt ghi đúng 576 hash và 22.482.157.568 byte qua perf_run, 557 thumbnail trúng cache, không giải mã bù hoặc nhận diện mới. Các fields.json trùng byte với quality2 (SHA-256 ở M1). **0/576 ảnh khác trên cả 21 trường**, danh sách lật do hai luồng rỗng. Vẫn 363 Đạt, 48 Dự phòng, 13 Duyệt, 152 Bỏ. Không gộp thay đổi chất lượng của A030 vào phép so tốc độ.

## Giới hạn và bàn giao

- Chưa tái hiện 315 s của TEST1 v9. Không suy ra nguyên nhân từ lượt b1 có tải ngoài. [Phase 7](PHASE-7-QC.md) và [Phase 9](PHASE-9-QC.md) ghi rõ khác biệt giữa phiên thật, cấu hình thử và dữ liệu đo.
- Gu gốc vẫn còn 68/576 Duyệt (11,81%) và 17/26 lượt bàn có Đạt theo đối chứng trước. A263 còn rủi ro nhận nhầm mặt. Không đổi mặc định trần Duyệt, không ép nâng bàn hay thay ngưỡng. Kiểm M1 và M2 giới hạn ở QC9, không suy rộng độ chính xác sang album khác.
- CODE_COMPLETE · TARGETED_CHECKS_PASS · NO_BUILD · GUI_PENDING_OWNER · REAL_RUN_EFFECTIVENESS NOT_TESTED · PERFORMANCE_EVIDENCE trên bản sao cách ly. Chủ nghiệm thu GUI và đối chiếu log lượt thực tiếp theo. Bản phát hành chưa ký số, chưa thử máy đích, không chứa sửa Phase 10. Không build, không thay EXE gốc hay Drive. Dừng tại Phase 10 chờ Muse QC.
