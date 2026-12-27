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
