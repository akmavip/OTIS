# G5 — Tiến độ, tốc độ và ETA có căn cứ

**Requirement:** V6.04. **Phụ thuộc:** runner G0, settings ổn định G4. Không thay engine đo ảnh, cấu hình inference hoặc chiến lược cache để làm progress đẹp.

**Revision 4:** AI chỉ U5/S ở manifest06, dùng fake clock và callbacks không QWidget/ảnh thật/model. Owner H04 kiểm GUI 100%, cadence và luồng scan nhỏ trên candidate. Test cũ trong tài liệu là REFERENCE_ONLY.

## 1. Hiện trạng và nguyên nhân đã khoanh vùng

- LiveProgressController.advance lấy completed / thời gian kể từ lúc vào phase, không có cửa sổ 20 ảnh; percent bị ép int.
- analyze_stream gọi on_photo với tổng 0 khi scanner chưa chốt manifest. on_progress chỉ phát ở lượt xác minh manifest cuối. AnalysisWorker hiện bỏ i/n trong callback photo.
- _analysis_live_photo cập nhật model nhưng không đưa đủ metadata tiến độ vào controller. _render_live_updates có thể dùng bộ đếm phase chưa được cập nhật, dẫn đến nhãn 0/0 trong khi ảnh đã có kết quả.
- Nhịp live progress/stats đã có cơ chế coalesce; cần giữ và kiểm các điểm force terminal. complete hiện gọi sau record_run, đây là guard phải bảo toàn.

Đây là kết luận đọc source, chưa phải lần tái hiện runtime mới.

## 2. File và symbol

- desktop/progress_page.py: LiveProgressController.phase/advance/group_advance/complete và thống kê.
- app.py: AnalysisWorker callback wiring; MainWindow._analysis_live_photo/_analysis_progress/_grouping_progress/_render_live_updates/_analysis_done/pause_analysis/resume_analysis.
- workflows/stream_analysis.py: analyze_stream/score và thời điểm chốt manifest.
- engine.py: biên analyze_asset/analyze_folder chỉ khi thiếu timestamp/outcome/cache-origin cần cho telemetry.
- desktop/live_lanes.py và desktop/otis_shell.py: nhãn/số/range bar.
- workflows/events.py: phase/event tối thiểu. workflows/cancel.py chỉ khi cần ghi thời gian worker thực sự chờ pause; ghi bổ sung Impact Map trước sửa.

**Interface chốt:** LiveProgressController.record_sample(asset_id: str, started_active_s: float, finished_active_s: float, outcome: str, origin: str) -> None; set_total(total: int | None) -> None. outcome thuộc VALID/TECHNICAL/SOURCE_ERROR từ kết quả kỹ thuật trước manual override; origin thuộc INFERENCE/CACHE/UNKNOWN từ raw_reused hoặc metadata thật. Không suy origin từ thời gian nhanh/chậm. MainWindow gate run_id/generation trước dispatch; controller reset dữ liệu theo run/generation. phase/advance/group_advance/complete giữ caller-compatible; percent là float, một converter duy nhất đưa lên bar range0–1000.

## 3. Đếm ảnh đúng trong pipeline streaming

1. Định danh theo run_id + generation + canonical asset ID. Một JPEG/RAW family là một ảnh phân tích theo manifest, không đếm mỗi tệp vật lý.
2. Tách ba số: đã phát hiện, đã xử lý xong, xử lý thành công. Số đã xử lý gồm các ảnh đã có kết quả terminal kể cả lỗi kỹ thuật được báo; số thành công chỉ dùng cho tốc độ thành công.
3. Trước khi tổng đã xác minh: ghi “Đã phân tích N · đang xác định tổng” hoặc tương đương, kèm số đã phát hiện. Không dùng 0/0, không gọi số vừa phát hiện là tổng cuối.
4. Khi có manifest đúng generation, chốt tổng thật và hiển thị N/T. Callback retry/final-family-verification/upsert không tăng N hai lần. Xử lý thay đổi identity/family từ scanner bằng mapping canonical đã có.
5. Cập nhật dữ liệu controller từ event worker, không lấy số row đang hiển thị trên tab hoặc số model có cả PENDING làm số đã phân tích.
6. Event từ run/generation cũ bị bỏ. Hủy/retry không trộn samples của phiên trước.

**Nghiệm thu đếm:** fixture streaming có kết quả trước manifest vẫn hiện N>0; manifest đến chốt đúng T; retry cùng ID không cộng trùng; xử lý lỗi không làm completion đứng vô hạn.

## 4. Cửa sổ tốc độ tối đa 20 ảnh

Telemetry tối thiểu theo interface mục2, toàn bộ timestamp thuộc cùng đồng hồ active monotonic của run. AnalysisWorker chuyển tiếp metadata ở biên xử lý thực; raw_reused xác định origin khi có, nếu không đủ dữ liệu ghi UNKNOWN. Không dùng timestamp lúc UI nhận signal làm timestamp inference. Dữ liệu chỉ phục vụ tiến độ; không tạo observation/decision mới.

- Một ảnh thành công là kết quả xử lý hợp lệ, bất kể cuối cùng Đạt/Duyệt/Lỗi. Không đưa PENDING, nguồn lỗi, lỗi giải mã/model hoặc technical-only result vào mẫu. Không đồng nhất status OK đơn lẻ với evidence đã hợp lệ.
- Dùng tối đa20 kết quả VALID duy nhất mới nhất theo completion time; khi có1–19 dùng đúng n. record_sample gọi lại cho cùng asset là upsert, không thêm mẫu; kết quả bị final verification loại phải bỏ đóng góp. Giữ index metadata nhẹ theo asset/completion để cập nhật cửa sổ và lấy lại mẫu hợp lệ trước đó khi cần, không quét gallery/album mỗi tick.
- Rate dùng active wall time của pipeline, không cộng worker-seconds. Với completions a1…an và boundary b trước cửa sổ: rate=n/(an-b), khi hữu hạn và >0. Trước lần trượt đầu tiên, b là active start sớm nhất của các mẫu cửa sổ; sau khi trượt, b là completion hợp lệ ngay trước cửa sổ. Retry không đổi vị trí/timestamp mẫu đã ghi; invalidation cập nhật index và boundary. Ví dụ completions1..20 rồi22: latest20 là2..20,22; b=1; rate=20/21. Bốn job start0/end2 cho rate4/2=2 ảnh/s.
- Khoảng pipeline thực sự ngừng xử lý vì pause bị loại khỏi active time; click pause không tự trừ thời gian khi job vẫn chạy. Không cộng các pause interval của từng worker chồng nhau. Thời gian lỗi trong cửa sổ vẫn là overhead thực nhưng lỗi không tăng số mẫu thành công.
- Cache hits vẫn đóng góp tiến độ; gắn origin để không báo tốc độ đọc cache là tốc độ inference. Giữ thống kê origin trong cửa sổ để quyết định ETA có phù hợp với công việc còn lại hay không.
- Khi chưa có mẫu hợp lệ/khoảng đo dương: speed và ETA là --. Không dùng 4,8 giây/ảnh làm default hoặc seed.
- Chọn đơn vị theo rate đo được: dưới 1 ảnh/giây ưu tiên giây/ảnh; từ 1 ảnh/giây trở lên dùng ảnh/giây. Đơn vị hiển thị không thay công thức.

## 5. ETA và các phase

- Với tổng thật T và số terminal đã xử lý N, phần ảnh còn lại là max(0, T-N). ETA phân tích = phần còn lại / rate thực đo khi cửa sổ hiện tại đại diện được cho loại công việc còn lại.
- Chỉ gắn cold/warm thuần nếu metadata xác minh được. ETA chỉ tính khi biết total và biết loại công việc còn lại phù hợp cửa sổ đo; mixed/UNKNOWN hoặc không biết cache mix còn lại thì ghi --, không đoán từ20 ảnh vừa xong. Speed có thể hiển thị throughput thực kèm loại mẫu; không gọi tốc độ cache là inference.
- ETA này phải được ghi rõ là thời gian phân tích còn lại. Khi chuyển dựng nhóm/lưu mà chưa có tốc độ của phase đó, hiển thị phase và --, không báo “còn 0 giây/đã hoàn tất” sớm.
- Giai đoạn người dùng nhìn thấy: khởi tạo/kiểm model, quét thư mục, phân tích ảnh, dựng nhóm, lưu kết quả. Khi quét và phân tích chồng nhau, nhãn mô tả đúng hai số đang diễn ra.
- Pause/failure/cancel/resume/complete cập nhật ngay, bỏ throttle cho chuyển trạng thái. Đóng/cancel dừng timer/worker theo lifecycle hiện có, không force-exit.

## 6. Phần trăm một chữ số và tỷ trọng

Giữ mốc hiện có do chưa có đo wall time từng phase đủ tin cậy:

| Phase | Khoảng hiển thị | Cơ sở tăng |
|---|---|---|
| Khởi tạo/quét | 0–5% | Mốc/số liệu scanner thật; khi chưa biết tổng không nội suy theo thời gian |
| Phân tích | 5–85% | 5 + 80 × N/T khi T đã xác minh |
| Dựng nhóm | 85–99% | 85 + 14 × nhóm xong/tổng nhóm thật; nhãn “cảnh/nhóm” riêng với ảnh |
| Lưu kết quả | Giữ tối đa 99% | Chờ transaction/session persistence thành công |
| Hoàn tất | 100,0% | Chỉ sau commit bền thành công |

Đây là tỷ trọng công việc kế thừa, không phải phần trăm thời gian đã trôi qua. Số đo owner 4,8 giây/ảnh trên ảnh khoảng 64 MB chưa cho biết tỷ trọng quét/dựng nhóm/lưu nên không đủ lý do đổi trọng số.

Dùng percent float, chốt QProgressBar range0–1000 và text một chữ số thập phân. Mọi setValue qua cùng converter (kể cả history/legacy) để tránh100 thành10%. Trước durable save giới hạn tối đa99.9 kể cả làm tròn; complete chỉ sau persistence thành công. Không tăng progress bằng timer khi không có event mới.

Giữ coalesce khoảng 2 giây cho progress, 5 giây cho rate/ETA/stats khi có dữ liệu mới. Timer không được quét album chỉ để cập nhật nhãn.

## 7. Kiểm thử và acceptance

**RUN_REQUIRED:** U5 với fake clock; chỉ thêm node test_group_progress trong manifest nếu API cũ bị ảnh hưởng. Các test UI/streaming/lifecycle cũ chỉ tham khảo fixture và consumer, không chạy toàn file.

**Các khoảng trống cần bổ sung bằng fake clock/fixture nhỏ, không chờ thật nhiều giây:**

1. 0/1/19/20/21 mẫu, rolling window, technical/source errors bị loại, Đạt/Duyệt/Lỗi đều là thành công.
2. Retry cùng asset, family metadata cập nhật, cache thuần/mixed, unknown total rồi final manifest.
3. Hai job chồng thời gian cho thấy rate không dùng tổng worker-seconds; pause interval không kéo lệch rate.
4. 2s/5s chỉ render khi dirty; complete/error/cancel/pause render tức thời.
5. Save failure không đạt 100%; commit thành công mới 100,0; xử lý xong ảnh nhưng grouping/lưu chưa xong không completed.
6. Fake callbacks không thể kích hoạt inference từ timer/toggle/UI repaint.

U5 có hard timeout30s, không sleep/chờ thật để kiểm cadence. Owner H04 xem thực tế trên tập nhỏ; AI không chạy Qt/native scan/album844 hoặc benchmark mới. Invalidation, unknown origin, parallel và terminal-save guard cùng nằm trong U5, không lập thêm campaign.

**Chốt:** U5/S đạt, counter/rate/save gate được kiểm ở lớp logic; commit/push/checkpoint DATA_CHECKS_PASS và H04 UI_PENDING_OWNER. Không tiếp tục tối ưu engine ngoài V6.04 hoặc giả định rendering đã PASS.
