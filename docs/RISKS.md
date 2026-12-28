# Sổ tổng hợp vấn đề và rủi ro OTIS

Rà lại ngày 28/12/2026 · Source `3ae7f49` và [đợt P1 v2.1 cục bộ](superpowers/plans/2026-12-28-otis-contract-v21-p1/PROGRESS.md). [D031](engineering-contract/10-DELIVERY.md) · [Cách đánh giá](architecture/AI-REVIEW.md) · [Quy chuẩn AI](architecture/AI-DEVELOPMENT.md).

Đây là sổ duy nhất. Chủ dự án quyết định sửa. Giữ nguyên mã R01–R11, bổ sung R12–R17. Mức ưu tiên theo tác động, khả năng gặp trong quy trình được hỗ trợ, khả năng phát hiện và đường phục hồi. Chưa có tần suất đo trên máy người dùng. Một mức có thể chỉ yêu cầu **xác minh** trước khi quyết định sửa.

- **P0** dừng ngay đường gây mất nguồn, ghi sai không thể phục hồi hoặc phát tán dữ liệu riêng đã được xác nhận. Chưa xác nhận P0 trong phạm vi rà soát. Khi phát hiện dấu hiệu mất dữ liệu, dừng thao tác liên quan ngay cả khi chưa đủ căn cứ xếp P0.
- **P1** xử lý trong đợt gần nhất, trước khi mở rộng hoặc nghiệm thu luồng liên quan.
- **P2** lên kế hoạch theo tính năng, có cách giảm thiểu hoặc cần quyết định thiết kế.
- **P3** cải thiện khi chạm đúng module. Không trộn vào bản sửa khẩn.
- **Điều kiện** chỉ chặn mốc cụ thể. **Chấp nhận** giữ giới hạn hiện tại. **Đóng** chỉ mở lại khi có bằng chứng mới.

| Mã | Mức | Việc tiếp theo | Bằng chứng |
|---|---|---|---|
| R12 | P1 · chờ GUI | Xác nhận thông báo và lưu đích | 6 ca ghi, đọc và rollback đạt |
| R13 | Đóng · tài liệu | Giữ chính sách hiện tại | Đối chiếu main, maintain, SPEC và SECURITY |
| R15 | P1 · chờ GUI | Xác nhận chặn kế hoạch mâu thuẫn | 9 ca nhập lịch sử và 1 ca loại trừ đạt |
| R01 | P1 · chờ GUI | Đối chiếu thanh gọn và bảng mở | 2 ca nhiều lô, phục hồi và tổng kết đạt |
| R14 | P2 · chờ GUI | Mở lại khi hết việc | Nút nằm ngoài phần thu gọn |
| R02 | P2 · chờ GUI | Xác nhận thẻ tự ẩn | SPEC khớp thiết kế hiện hành |
| R03 | Đã xử lý | Giữ hai kiểu và phép chiếu chung | Ca cấu hình, snapshot, worker |
| R05 | P2 · một phần | Hoãn tách sâu pipeline | Đã tách lưu trữ, chuyển cấu hình, cập nhật sau commit |
| R11 | Đã giảm thiểu | Kiểm theo index, tiếp tục review thủ công | Test tệp thiếu và đường dẫn |
| R16 | Đã giảm thiểu | Kiểm tra checkout và ký hiệu trước khi sửa | AST và ca âm |
| R04 | Đã xử lý | Bỏ ngoại lệ import | Kiểm tra kiến trúc và giao dịch |
| R08 | P3 · một phần | Giữ callback đồng bộ trong thuật toán | 23 B023 và 3 F401 được giữ lại |
| R17 | P3 · chờ GUI | Xác nhận cảnh báo JSON | Ca lỗi ghi giả, SQLite là căn cứ chính |
| R07 | Điều kiện | Trước nghiệm thu EXE mới, đối chiếu đúng mốc build | Biên nhận lịch sử |
| R09 | Điều kiện | Trước phát hành, quyết định điều khoản phân phối | Chưa thấy LICENSE cấp dự án |
| R06 | Chấp nhận | Giữ giới hạn khi tắt xác thực và nguồn bất biến | Thiết kế đã chấp nhận |
| R10 | Đóng | Không sửa chuỗi RAW | Đã loại trừ tại source |

## Đợt P1 · 28/12/2026 trên nền 3ae7f49

Các mô tả lỗi và số liệu đối chứng dưới đây thuộc mốc trước sửa. Kết quả hiện tại ghi riêng ở từng mục. Chưa có bằng chứng ảnh hoặc cài đặt thật bị ảnh hưởng.

### R12 · Chỉ lưu đích xuất cũng có thể ghi đè cấu hình không tương thích

[GeneralSettingsDialog.save_destination](../src/otis_culling/desktop/general_settings.py) gọi [MainWindow.save_destination_root](../src/otis_culling/app.py) trước khi ghi Boost và Xác thực ảnh. `SessionStore.load_settings` trả cấu hình mặc định khi có một số lỗi đọc hoặc kiểm tra. `save_settings` lại lấy mặc định nếu không kiểm tra được payload trước rồi UPSERT cả hàng `ui_settings`. Transaction vẫn có thể thành công. Đây là vấn đề ngữ nghĩa khi ghi.

**Đối chứng** dùng SQLite trong bộ nhớ, tách nguyên thân phương thức bằng AST để không nạp Qt. Chỉ gọi `save_destination_root(None)`. Dữ liệu ban đầu có `keep_percent=70`, `recursive_scan=False`, `worker_count=8`.

| Đầu vào độc lập | Sau khi đọc lại hàng đã lưu |
|---|---|
| Hợp lệ | 70, False, 8 |
| Thêm một trường chưa biết | 30, True, 0 và mất trường lạ |
| Đổi schema thành 3 khi trình đọc chỉ nhận 2 | 30, True, 0 và schema về 2 |
| Đặt keep_count bằng 0 | 30, True, 0 |

Không kết luận Gu, ảnh, lịch sử hoặc cài đặt thật của chủ dự án đã mất. [Test validator](../tests/unit/test_domain_settings.py) và [test hợp đồng](../tests/regression/test_settings_contract.py) dừng ở bước từ chối dữ liệu sai. **Đã sửa trong source.** Kiểm tra dữ liệu trước khi ghi, không nhập mặc định thay JSON lỗi. [Kiểm tra R12](../tests/regression/test_p1_settings.py) giữ nguyên chuỗi SQLite khi có trường lạ, sai schema, sai giá trị hoặc JSON lỗi. Thử rollback, lưu đích hợp lệ, khởi tạo mới và nhập lại JSON hợp lệ. Chưa chạy hộp thoại hoặc toàn bộ luồng lọc lại.

### R13 · Lịch sử quá 30 ngày và dữ liệu còn lại

[app.main](../src/otis_culling/app.py) có thể gọi [maintain](../src/otis_culling/storage/maintenance.py) sau khi đóng bình thường và đủ điều kiện. `_expire_history` xét **thời điểm tạo**, không xét lần mở hoặc chỉnh cuối. Mốc đúng 30 ngày còn giữ, quá 30 ngày thì thuộc diện xóa. Chế độ dọn cache thủ công không gọi `_compact_history`. [Hộp lịch sử](../src/otis_culling/desktop/history_dialog.py) và [hộp dung lượng](../src/otis_culling/desktop/storage_dialog.py) đã cảnh báo. Tại lần rà này, SPEC 01–06 và hướng dẫn đang dùng chưa nói rõ giới hạn. Đây là hành vi đã thiết kế.

**Đối chứng** trên schema tối thiểu trong bộ nhớ với hai lượt đúng 30 ngày và quá một giây. Sau `_expire_history`, chỉ lượt đúng 30 ngày còn trong catalog, snapshot và lịch sử duyệt. Cả hai thông báo và hai hàng khóa duyệt giả vẫn còn trong các bảng riêng. Trình dọn có đường chuyển dữ liệu học sang `LEARNING_ONLY` khi thích hợp. Xóa phiên không bảo đảm xóa mọi dấu vết liên quan. Không xóa ảnh gốc bằng thủ tục này.

**Đóng phần tài liệu.** [SPEC 01](../SPEC/01_SAN_PHAM_VA_CHUC_NANG.md), [SPEC 03](../SPEC/03_KIEN_TRUC_SOURCE_VA_DU_LIEU.md), [hướng dẫn](guides/troubleshooting.md) và [riêng tư](../SECURITY.md) đã nêu hạn, điều kiện dọn và dữ liệu còn lại. Không thay đổi thời hạn hoặc chạy dọn. Bảo vệ riêng lượt vừa chỉnh sẽ cần quyết định chính sách khác.

### R15 · Phiên bản của ảnh và kết quả chính sách có thể lệch nghĩa

[disposition](../src/otis_culling/core.py) đọc `policy_result` nếu có. `review_outcome` và [bộ đếm catalog](../src/otis_culling/storage/session_catalog.py) chỉ dùng chính sách này khi phiên bản là 3 hoặc thiếu. [Gallery và danh sách giao](../src/otis_culling/desktop/review_filters.py) tiêu thụ hai phép chiếu khác nhau.

**Đối chứng** chín tổ hợp giả, cùng trạng thái OK, tự động giữ và không có override. Với phiên bản 3 hoặc thiếu, ba lựa chọn keep, review và reject nhất quán giữa chỉ mục, bộ đếm và danh sách Đạt. Với phiên bản 2 **cố ý gắn chính sách mới**, hai trường hợp review và reject vẫn lọt vào danh sách Đạt, catalog đếm Đạt. Đã kiểm tiếp qua hai snapshot JSON giả, bảng SQLite trong bộ nhớ, `SessionCatalog.load_run_snapshot`, `MainWindow._current_transfer_records` và `TransferPlanDialog._selection` không có loại trừ. Dùng nguyên thân hai phương thức cuối qua AST, không nạp Qt. Ở cùng trạng thái REVIEW, bản 3 cho 0 ảnh Đạt, bản 2 trộn chính sách cho 1 ảnh Đạt. Bản ghi tối thiểu không chứa bằng chứng nguồn để chuyển tệp. Chưa lập kế hoạch, xác nhận hay ghi COPY.

[Evaluator](../src/otis_culling/culling/decision_policy.py) chỉ sinh chính sách trên workflow 3. [Lọc lại](../src/otis_culling/workflows/reclassify.py) xóa kết quả cũ trước khi tính lại. Chưa có bằng chứng thao tác bình thường tạo dữ liệu trộn. **Đã xác minh và chặn tại biên COPY.** [Ca R15](../tests/regression/test_p1_export.py) tạo JPEG và fingerprint giả, ghi qua record_run, nhập bằng catalog_for_workflow rồi mở lại. Bản ghi v2 cố ý mang chính sách khác nghĩa vượt qua đường nhập này. Ba ca mâu thuẫn đều bị chặn trước COPY, sáu đối chứng giữ nghĩa cũ. select_export_records dùng chung khi liệt kê, xem trước và đối chiếu lại. Giữ nguyên bộ đếm, quyết định và snapshot. Chưa chứng minh bộ phân tích thông thường sinh bản ghi bất nhất. Không thực hiện chuyển tệp.

### R01 · Bộ đếm và lỗi có thể lẫn lô

[FolderQueue.cards](../src/otis_culling/storage/folder_queue.py) lấy mọi mục chưa ẩn theo thứ tự lô, `Card` không có `batch_id`. [QueuePanel.render và QueueSession.refresh](../src/otis_culling/desktop/folder_queue_panel.py) đếm tất cả thẻ, lấy lỗi đầu tiên và có thể ghi đè lời nhắc phục hồi bằng lỗi cũ. `_finish` vẫn tính tổng kết có điều kiện theo lô.

**Đối chứng** dùng `FolderQueue._recover` và `cards` thật, SQLite trong bộ nhớ và biểu thức AST của panel. Lô A có DONE và FAILED, lô B có RUNNING và WAITING. A chưa ẩn cho 2/4 và lỗi A. Ẩn A cho 0/2 và hết lỗi cũ. Chưa thấy bằng chứng ghi sai kết quả ảnh. Không chạy GUI.

**Đã sửa trong source.** QueueSession chỉ đọc thẻ chưa ẩn của lô còn việc. Lỗi không thay lời nhắc phục hồi hoặc nhường tài nguyên. [Ca R01](../tests/regression/test_p1_queue.py) kiểm tra nhiều lô, trạng thái kết thúc, rút, hủy, phục hồi, tổng kết và outbox. Không thay _finish hay xóa lịch sử. Còn chờ GUI. Hành vi thẻ ở R02 tách riêng.

## Đợt P2 và P3 · 1.0.0 · 28/12/2026

### R14 · Nút mở khi rảnh

[QueuePanel](../src/otis_culling/desktop/folder_queue_panel.py) đặt nút chờ và cảnh báo ngoài vùng thu gọn. Kiểm trên máy đích khi thu bảng, bấm thông báo lúc bận, chờ việc cuối kết thúc rồi mở lại. Đối chiếu đúng lượt. Chưa nghiệm thu GUI.

### R02 · Thẻ kết thúc

Giữ hành vi tự ẩn hiện có. Mở kết quả qua thông báo hoặc lịch sử. [SPEC 02](../SPEC/02_GIAO_DIEN_VA_TUONG_TAC.md) đã đồng bộ. Kiểm trạng thái hoàn tất, lỗi, hủy và rút.

### R03 · Hai kiểu thiết lập

[Phép chiếu](../src/otis_culling/workflows/settings_projection.py) chỉ truyền các trường worker, giữ enum ở đường trực tiếp, giá trị đã tuần tự hóa ở hàng đợi và Path của đích. Sử dụng ở cả hai đường phục hồi catalog. [Test](../tests/regression/test_settings_contract.py) kiểm giá trị khác mặc định, ON/OFF và trường chỉ thuộc domain. Không gộp hai kiểu vì khóa cache và khả năng đọc phiên cũ.

### R05 · Cô lập thay đổi

[SessionStore](../src/otis_culling/storage/session_store.py) đã tách khỏi Qt. _apply_committed_review tách cập nhật giao diện khỏi phần ghi quyết định. app.py giảm từ 3.939 xuống 3.815 dòng. Chưa tách _analyze_stream và _analyze_asset. Chỉ tiếp tục sau khi có đối chứng từng ảnh, hủy, cache và thứ tự lưu, tránh thay logic chọn ảnh trong bản đầu tiên.

### R11 · Phạm vi kiểm tra

[check_quality](../tools/check_quality.py) kiểm tài liệu, liên kết và một số symbol từ index khi --staged. Chặn khi công cụ hoặc pyproject lệch bản định commit. [Ca âm](../tests/architecture/test_quality_scope.py) kiểm trường hợp thiếu đích và sai method. Vẫn cần review metadata, import động và dữ liệu riêng tư. Test giả cách ly model, không thay nghiệm thu máy thật. Không tự cài Pyright hoặc hook.

### R16 · Nhầm phiên bản và caller

Kiểm checkout chính, Git root và một số điểm vào trong đúng module. [Bảng tra cứu](architecture/AI-DEVELOPMENT.md) cần được đối chiếu với caller, trạng thái và phiên bản. AST không chứng minh luồng được chạy.

### R04 · Phụ thuộc domain vào storage

[DecisionService](../src/otis_culling/domain/decision_engine.py) nhận protocol, ngoại lệ revision ở domain được tái xuất theo đường import cũ. Bỏ ngoại lệ kiểm tra import. Sáu ca [quyết định](../tests/unit/test_decision_snapshots.py) kiểm lựa chọn, giao dịch, undo/redo và revision. Service cũ vẫn dùng SQL và chưa thấy caller desktop. Không thay toàn bộ persistence.

### R08 · Vệ sinh mã

Đính chính sau kiểm tra bản 1.0.0. Trong IdentityRun._collect, import timing đầu hàm bị xóa trong khi hàm con cần nó trước lần import cuối. Đã chuyển lần import còn lại lên trước khi dùng. Khi dọn import lặp, cần chạy cả đường trượt cache và kiểm thứ tự gán biến mà hàm con đọc. Xem [kiểm tra SFace](superpowers/plans/2026-12-28-otis-sface-timing/00-README.md).

Đã bỏ 26 import dư, loại phép tính has_moments không dùng, bỏ import lặp, khai báo rõ SCENE_CODES dùng lại và gắn dữ liệu tại hai callback desktop. Hoãn bỏ hai import trong perf_probe vì scanner gắn cờ GUID hệ thống sẵn có. Giữ một import runtime và 23 cảnh báo B023 trên các closure thuật toán chạy đồng bộ. Không cố định vectors ở đầu vòng vì nó được thay khi chia đoạn. Kiểm lại khi chuyển callback sang xử lý trễ.

### R17 · Bản sao quyết định

[SessionStore.save_overrides](../src/otis_culling/storage/session_store.py) báo lỗi ghi JSON sau commit. MainWindow chuyển kết quả cho _apply_committed_review để cập nhật cảnh báo sau bộ đếm. [Test lỗi ghi](../tests/regression/test_p1_settings.py) kiểm quyết định trong bộ nhớ, bản sao trước đó và mã lỗi. Cần xác nhận hiển thị thật.

## Theo điều kiện, giới hạn đã chấp nhận và mục đóng

### R07 · Gói cũ và lịch sử Git đã thay đổi

EXE gốc, candidate trước chuẩn hóa và HEAD là các mốc khác nhau. Khi cần nghiệm thu EXE mới, xác minh đúng bản DEV, model, queue, GUI và log. Không sửa biên nhận cũ. Cấu hình công cụ thay đổi byte của pyproject.toml, phiếu băm cả tệp phải đối chiếu đúng mốc dù runtime không đổi. Xem [trạng thái](../CURRENT_STATE.md).

### R09 · Phân phối

Có giấy phép tài nguyên và SFace, chưa thấy LICENSE cấp dự án. Trước khi công bố, chủ dự án quyết định điều khoản mã và kiểm quyền phân phối từng tài nguyên. Không tự thêm giấy phép.

### R06 · Xác thực nhanh

Chủ dự án đã xác định gốc bất biến. [Phân tích nhanh](../src/otis_culling/sources/verification.py) dùng metadata. Khi COPY tắt xác thực, [bind_decisions](../src/otis_culling/desktop/transfer_dialog.py) đối chiếu tập đường dẫn và kích thước với bằng chứng cũ. [Bộ đọc tệp](../src/otis_culling/transfers/copy_transaction.py) còn kiểm định danh và kích thước theo kế hoạch hiện tại. Không suy ra đã so SHA hoặc đối chiếu đủ mọi trường metadata lịch sử. Giữ cảnh báo giới hạn bản sao lỗi cùng kích thước. Không biến giả thuyết đổi byte giữ nguyên định danh và metadata thành cổng kiểm tra. Chỉ xem lại nếu quy trình nguồn thay đổi.

### R10 · Hiển thị tiếng Việt khi rà source

Đọc [raw_decoder.py](../src/otis_culling/sources/raw_decoder.py) bằng UTF-8 cho chuỗi tiếng Việt đúng. Lỗi hiển thị trước đây ở công cụ đọc. Chỉ mở lại nếu có bằng chứng từ ứng dụng.

## Cách cập nhật

Giữ mã ổn định. Khi đóng, ghi ngày, phạm vi, mốc sửa và kiểm tra. Chỉ thêm kết quả đã ẩn danh, không lưu liên kết phiên riêng, tên ảnh hoặc đường dẫn cá nhân.
