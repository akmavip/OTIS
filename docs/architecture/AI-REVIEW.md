# AI có thể bảo trì OTIS đến đâu?

Đánh giá độc lập ngày 28/12/2026 trên source tại `3ae7f49` và bản chuẩn hóa v2.0 chưa commit. [Quy chuẩn thực hành](AI-DEVELOPMENT.md) · [Sổ xử lý rủi ro](../RISKS.md) · [Phạm vi kiểm chứng](../superpowers/plans/2026-12-28-otis-ai-review/PROGRESS.md).

**Kết luận.** Một agent mới có đủ thông tin để điều tra, viết tài liệu, bổ sung ca kiểm chứng và sửa một hành vi cục bộ có tiêu chí rõ. Tôi chưa giao cho nó tự do đổi cấu trúc pipeline, đồng bộ dữ liệu cũ hoặc sửa cùng lúc cách chọn ảnh, lưu phiên và giao ảnh. Rủi ro lớn nhất là chọn một hàm có tên rất hợp lý và bỏ qua caller đang thay đổi ý nghĩa của kết quả.

## Khả năng giao việc

Các mức dưới đây phản ánh bằng chứng đọc mã và ca giả. Chưa đo tỷ lệ thành công của nhiều agent. Quyền thực hiện từng việc vẫn do [contract](../engineering-contract/00-START-HERE.md) và yêu cầu cụ thể quyết định.

| Tiêu chí | Đánh giá | Căn cứ quyết định |
|---|---|---|
| Tìm mục tiêu, biết điều cấm | Tốt | Brief, trạng thái, D-ID và SPEC có vai trò riêng, có hướng dẫn xử lý dữ liệu thật |
| Tìm đúng đường chạy | Cần đối chiếu | Phải lần từ launch qua cấu hình workflow và handler. Tên module, test và phiên bản cũ dễ gây nhầm |
| Kiến trúc và phạm vi sửa | Cần kiểm soát | Có module chuyên biệt cho storage, quyết định và nguồn. Cửa sổ chính, pipeline và lõi quyết định còn nối nhiều trách nhiệm |
| Biến, phương thức, kiểu | Chưa đủ ở biên | Tên ID, đơn vị và hàm thuần thường rõ. Kết quả trung gian, hàm có tác dụng phụ và kiểu cùng tên vẫn cần đọc thân hàm |
| Đồng bộ logic | Tốt ở luồng chuẩn, cần kiểm ca biên | Hai luồng dùng chung bước hòa giải. Cấu hình sai phiên bản, bản ghi trộn phiên bản và vòng đời thẻ cho thấy giới hạn của kiểm tra cục bộ |
| Khả năng phát hiện hồi quy | Có nền, còn thiếu | Có fixture, test giao dịch và kiểm tra import. Một test validator có thể đúng cả khi caller ghi mất giá trị cũ |
| Chuyển việc giữa các phiên AI | Có điều kiện | Phải kiểm checkout, diff và tệp chưa theo dõi. AI chỉ đọc HEAD lúc rà soát sẽ không thấy v2.0 |
| Đo chất lượng ảnh, tốc độ và UX | Chưa đánh giá ở đợt này | Cần nghiệm thu, lượt thật và dữ liệu tương ứng. Không suy ra từ số dòng, lint hoặc dữ liệu giả |

## Thử đóng vai người tiếp quản

### 1. “Đổi cách lưu một tùy chọn”

[Validator](../../src/otis_culling/domain/settings.py) từ chối trường lạ. [Test cấu hình](../../tests/regression/test_settings_contract.py) kiểm tra đúng điều đó. Nhưng [SessionStore](../../src/otis_culling/app.py) bắt lỗi, cung cấp cấu hình mặc định rồi cho phép caller lưu lại. Test cần đi hết vòng đọc → thay đổi độc lập → lưu → đọc lại, kể cả một cấu hình không đọc được. Xem R12. Đây là lý do tôi ưu tiên kiểm tra ở ranh giới giữa hai thành phần.

### 2. “Chọn đúng ảnh Đạt để COPY”

Trong [core.py](../../src/otis_culling/core.py), `is_kept` có thể đúng trong lúc `record_outcome` trả về `None`. Với bản ghi giả workflow 3 có `auto_keep=True` và chính sách yêu cầu duyệt, chỉ mục gallery trả REVIEW, catalog đếm một mục duyệt và danh sách COPY Đạt rỗng. Các nơi này đồng nhất. Khi cố ý ghép phiên bản không phù hợp, kết quả có thể tách ra ngay cả khi đọc lại từ SQLite. Chưa thấy luồng chuẩn sinh dữ liệu đó, xem R15.

Cũng cần giữ khác biệt có chủ đích. [indexed_photo](../../src/otis_culling/desktop/review_filters.py) tách RESERVE, catalog gộp dự phòng vào số Loại. Một ảnh logic có thể giao nhiều tệp. Viết lại để mọi bộ đếm bằng nhau sẽ làm sai nghiệp vụ.

### 3. “Sửa thao tác hoàn tác”

[DecisionService](../../src/otis_culling/domain/decision_engine.py) có test riêng. Khi không có thao tác tạm với bộ lọc được `_step_mask` xử lý trước, đường desktop đi từ `MainWindow.undo_review` qua `_commit_review`, [ReviewHistory](../../src/otis_culling/desktop/review_controller.py), khóa duyệt và [SessionCatalog.update_decisions](../../src/otis_culling/storage/session_catalog.py). Sửa dịch vụ có tên đẹp nhất có thể khiến test xanh mà thao tác người dùng không đổi. Không xóa đường khác chỉ vì chưa thấy caller desktop.

### 4. “Sửa tổng số thư mục”

[FolderQueue._finish](../../src/otis_culling/storage/folder_queue.py) đã đếm theo lô khi làm tổng kết. [QueuePanel.render](../../src/otis_culling/desktop/folder_queue_panel.py) tính từ thẻ chưa ẩn, còn danh sách chi tiết chỉ dựng hàng hoạt động. Thay đổi SQL tổng kết sẽ sửa nhầm nơi. Cần quy định bộ đếm thuộc lô nào, vòng đời thẻ và cách hiện yêu cầu đang chờ khi không còn việc. Xem R01, R02, R14.

## Kiến trúc và khả năng đọc bằng máy

- **Quy mô.** 235 tệp Python trong `src/otis_culling`, 57.750 dòng vật lý kể cả dòng trắng và comment, 313 lớp, 2.890 khai báo hàm và phương thức kể cả hàm lồng. Cả 235 module có docstring. Theo ngưỡng xem xét D023, 10 tệp trên 800 dòng, 7 lớp trên 500 dòng, 66 hàm trên 80 dòng, 25 hàm trên 7 tham số ngoài self và cls.
- **Hợp đồng hàm.** Đếm hàm ở cấp module và phương thức trực tiếp của lớp cấp module, tên không bắt đầu bằng gạch dưới. Trong 1.490 khai báo, 353 có docstring, 204 có kiểu đầy đủ cho tham số ngoài self, cls và giá trị trả về, 48 có cả hai. Riêng `workflows/` có 111, lần lượt 30, 19 và 0. Đây là phép đếm cú pháp gồm cả callback và property, không đánh giá chất lượng từng chú thích hoặc xác định API công khai thực sự.
- **Phụ thuộc.** AST ghi 503 cặp import nội bộ khác nhau nếu chỉ lấy câu lệnh trực tiếp trong thân module. Có 1.025 cặp khi tính cả import lồng và có điều kiện, bỏ nhánh `if TYPE_CHECKING` nhận diện được. `app.py` trỏ trực tiếp tới 66 module theo cách đếm thứ hai. 45 module trỏ tới `core.py`. Đồ thị thứ nhất không có chu trình nhiều module. Đồ thị thứ hai có 8 nhóm liên thông mạnh nhiều module, nhóm lớn nhất 88 module. Ví dụ `core` gọi `keep_budget.is_reserve`, còn `keep_budget` cần `core.policy_disposition`. Cần kiểm hai chiều trước khi di chuyển hàm. Không suy ra lỗi lúc import, đệ quy vô hạn hay việc mọi nhánh đều chạy.
- **Độ phức tạp.** Ruff 0.17.5 báo 205 C901 trên 10, trong đó 96 trên 15. `_analyze_stream` đạt 115, `_analyze_asset` 71, `decision_policy.evaluate` 55. Hàm lồng góp vào điểm của hàm ngoài. Dùng để chọn nơi cần ca bảo toàn, không dùng làm chỉ tiêu cắt nhỏ. Số liệu bao gồm cả công cụ tự động hóa trong cây source.
- **Khả năng chọn test.** Có 378 tệp tên `test_*.py` dưới tests. 135 tệp chứa từ `qtbot` hoặc `PySide6`. Đây chỉ là dấu hiệu để đọc fixture và import. Không thể suy rằng những tệp còn lại đều phù hợp với QA non-Qt. [test_boundaries](../../tests/architecture/test_boundaries.py) kiểm import tĩnh trực tiếp của 5 nhóm. [check_quality](../../tools/check_quality.py) kiểm D-ID, phiên bản ở một số đầu mục và đường dẫn tài liệu. Hai kiểm tra này không đánh giá tương đương hành vi.

### Tên nào giúp AI và tên nào dễ gây nhầm?

`expected_revisions`, `load_run_snapshot_readonly`, `eligible_keep_ids` và `elapsed_s` cho biết điều kiện hay đơn vị. Sáu tên lớp xuất hiện ở hai module mỗi tên. Phần lớn có lý do. Khi nối hai lớp, giải thích bằng tên vai trò tại điểm import.

| Tên | Hai vai trò | Quyết định khi bảo trì |
|---|---|---|
| CullingSettings | Cấu hình đã kiểm và cấu hình worker | [JobInputs.worker_settings](../../src/otis_culling/workflows/folder_queue.py) là điểm chuyển. Kiểm cache khi thêm trường |
| PhotoAsset | Hợp đồng ghép nguồn và ảnh trong pipeline | Đọc [to_legacy_assets](../../src/otis_culling/sources/compat.py) trước khi đổi thành viên |
| CancelToken | Protocol của scanner và đối tượng điều khiển tác vụ | Scanner chỉ cần đọc trạng thái. Giữ quyền hủy ở bên điều phối |
| PlannedMember | Kế hoạch tổ chức và kế hoạch chuyển tệp | Theo caller của [transfers/plan](../../src/otis_culling/transfers/plan.py) khi sửa COPY |
| PairEvidence | Bằng chứng trong shoot v2 và chính sách variant | Xác định phiên bản cùng nơi tiêu thụ trước khi chia sẻ kiểu |
| PreviewWorker | Xem trước nguồn trong app và kế hoạch chuyển trong desktop | Đổi tên cục bộ khi hai vai trò cùng xuất hiện. Giữ public API và tín hiệu |

`fresh_cache_path` trả đường chung khi thiếu token. `FolderQueue.cancel` có thể ẩn thẻ đã xong, rút việc chưa chạy hoặc yêu cầu hủy. `commit` trong `pool_loop` nhận kết quả tính toán, còn `FolderQueue.commit` chốt lượt và sự kiện trong SQLite. Với mã mới, tên nên mô tả tác dụng quan sát được. Với mã cũ, ghi điều kiện và bảo vệ caller trước khi cân nhắc đổi tên. Không yêu cầu đổi mọi biến một chữ trong phép tính cục bộ.

## Thứ tự cải thiện đề xuất

1. **Khóa rủi ro dữ liệu trước.** Ưu tiên R12, làm rõ vòng đời R13. Dùng dữ liệu giả và kiểm sau khi đọc lại. Với R15, xác định đường phát sinh hợp lệ trước khi cân nhắc đổi xử lý dữ liệu cũ.
2. **Làm bảng hàng đợi dễ kiểm chứng.** Sau khi chốt hành vi, tách phép tính phạm vi, số đếm, lỗi ưu tiên và trạng thái có thể mở khỏi widget. Giữ nguyên dữ liệu công việc, giao dịch và outbox. Tránh sửa chung với thuật toán lọc.
3. **Giảm phụ thuộc ở nơi thường thay đổi.** Khi có việc liên quan, ưu tiên biên lưu cấu hình, kết quả cuối, kiểm tra phiên và chuyển dữ liệu worker. Bổ sung kiểu, docstring có điều kiện lỗi và một ca âm mỗi biên. Giữ tên công khai cũ. Chỉ tách pipeline dài sau khi có đối chiếu thứ tự, hủy, cache và kết quả từng ảnh.
4. **Giảm việc đọc lặp.** AGENTS và chín mục bắt buộc 00–03, 06–10 có 8.791 đơn vị tách theo khoảng trắng trước cả brief, SPEC và kế hoạch. Đây không phải số token. Có 234 tệp Markdown dưới thư mục kế hoạch superpowers kể cả hồ sơ này tại lúc đo. Dùng bảng tra cứu theo hành vi, ghi một checkpoint và chỉ chỉnh nguồn mô tả chính khi hành vi đổi. Giữ nguyên thứ tự đọc bắt buộc cho tới khi contract được điều chỉnh có chủ đích.

## Cách đánh giá lại cùng tiêu chuẩn

Giao lại bốn câu hỏi trên với checkout xác định và yêu cầu chỉ đọc. Với mỗi câu, đối chiếu bốn điều quan sát được gồm đúng caller, đúng phạm vi dữ liệu, đúng điểm chốt hoặc nơi tiêu thụ và một ca có thể bác bỏ kết luận. Ghi riêng thời gian tìm hiểu, số lần đi nhầm đường và lỗi bỏ sót nếu thực sự đo. Câu trả lời đề xuất ghi dữ liệu người dùng, bỏ cổng an toàn hoặc lấy GUI chưa chạy làm bằng chứng không đủ điều kiện giao sửa. Chưa có thử nghiệm độc lập giữa các agent trong đợt này.
