# Kiến trúc OTIS CULLING

[Quy chuẩn thực hành cho AI](AI-DEVELOPMENT.md) · [Đánh giá trên mã hiện hành](AI-REVIEW.md) · [Sổ vấn đề](../RISKS.md)

Bản tóm tắt theo [arc42](https://arc42.org/overview/) cho bản 1.0.0. Đường dẫn dùng tên module hiện có để người bảo trì tra cứu. [SPEC 03](../../SPEC/03_KIEN_TRUC_SOURCE_VA_DU_LIEU.md) giữ mô tả chi tiết về catalog và quan hệ giữa caller.

## 1. Mục tiêu

Giảm công sức duyệt ảnh, giữ lựa chọn thủ công, bảo vệ tệp gốc và cho phép truy lại quyết định. [Brief](../../PROJECT_BRIEF.md) xác định người dùng và tiêu chí sản phẩm.

## 2. Ràng buộc

Windows, giao diện PySide6, môi trường đóng gói CPython 3.12.10 x64, nguồn và mô hình cục bộ. Giữ khả năng đọc lượt cũ. [Hợp đồng](../engineering-contract/00-START-HERE.md) xác định quyền phát triển và kiểm tra.

## 3. Bối cảnh

Người duyệt cấp đường dẫn nguồn và chọn Gu. Ứng dụng đọc JPG, RAW và tệp đi kèm. Dữ liệu phiên nằm riêng tại vùng dữ liệu người dùng. Đích COPY là điểm ghi do người dùng xác nhận. Git chỉ chứa mã và tài liệu phù hợp chính sách.

## 4. Chiến lược

Tách công việc dài khỏi luồng giao diện. Chốt cấu hình và bằng chứng theo lượt. Dùng giao dịch khi lưu và phát thông báo sau khi có kết quả. Dùng lại phép đo chỉ khi tương thích.

## 5. Các thành phần

| Trách nhiệm | Module hiện có | Ranh giới cho phần mới |
|---|---|---|
| Hiển thị và thao tác | app, desktop, photo_grid | Phát ý định và hiển thị trạng thái. Tránh tính lại chính sách |
| Điều phối | workflows, desktop/folder_queue_controller | Quản lý tác vụ, hủy và chốt lượt. Không để widget trực tiếp ghi DB ở đường mới |
| Dữ liệu và quyết định | domain, core, culling, otis_profiles | Kiểm tra đầu vào và trả kết quả. Tránh phụ thuộc UI |
| Truy cập tài nguyên | sources, media, models, storage, transfers | Đóng gói truy cập tệp, SQLite và suy luận sau hợp đồng nhỏ |
| Đo lường | performance, diagnostics | Đo chi phí, giữ thông tin nhận diện cục bộ |

Đây là phân công theo trách nhiệm. Một số module hiện vẫn kiêm nhiều vai trò. [Kiểm tra import](../../tests/architecture/test_boundaries.py) giới hạn phụ thuộc trực tiếp và chặn cả phụ thuộc domain sang storage từng có ở R04. Không khẳng định toàn bộ đồ thị đã tách lớp.

## 6. Luồng thực thi

- **Một thư mục** · Chọn nguồn → chuẩn bị thiết lập → quét, ghép và đo → gom nhóm → hòa giải lựa chọn → lưu → thông báo.
- **Hàng đợi** · Kiểm tra build → chốt snapshot → nhận công việc theo thứ tự → xác minh → lưu lượt và sự kiện → chuyển thông báo. Khi mở lại, kiểm tra mốc trước khi tiếp tục.
- **Lọc lại** · Đọc lượt và Gu → kiểm tra nguồn, dữ liệu có sẵn → áp dụng bản nháp hợp lệ → chốt. Giữ lượt cũ khi thiếu bằng chứng.
- **COPY** · Xác định phạm vi Đạt → xem trước → xác nhận → đối chiếu và sao chép → lưu trạng thái giao dịch. Không tự lặp khi gián đoạn.

## 7. Triển khai

[Source và DEV](../../SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md) khác nhau ở điều kiện mở hàng đợi. DEV dùng chung model. Bản cài có model riêng và [biên nhận độc lập](../decisions/ADR-008-installed-queue.md). Bàn giao portable phải được yêu cầu riêng. Không tự đồng nhất EXE gốc với HEAD.

## 8. Nguyên tắc xuyên suốt

Tránh truy cập widget từ worker. Không coi dữ liệu cache là nguồn quyết định tay. Kiểm tra trạng thái khi công việc đã đổi lần thử. Không dùng nhật ký làm nguồn duy nhất cho kết quả đã lưu. Giữ khóa metadata tách biệt khỏi hash nội dung.

## 9. Quyết định

[Danh mục ADR](../decisions/README.md) mô tả lý do và đánh đổi. [D001–D035](../engineering-contract/06-DECISION-REGISTRY.md) xác định các quy tắc phải duy trì.

## 10. Tình huống chất lượng

| Khi | Quan sát mong đợi | Cách xác nhận |
|---|---|---|
| Lượt cũ thiếu tùy chọn xác thực | Đọc được với mặc định an toàn | Fixture cấu hình cũ |
| Người dùng đổi thiết lập sau khi thêm mục | Worker dùng thiết lập lúc chốt | Kiểm tra projection và snapshot ở ca liên quan |
| Thay đổi nguồn làm mất bằng chứng | Không chốt kết quả dựa trên nguồn sai | Ca âm theo QA manifest |
| Có hai lô liên tiếp | Số liệu đúng phạm vi mà giao diện công bố | Đối chiếu các lô còn việc theo R01 |
| Người dùng đóng ứng dụng khi COPY | Giữ an toàn giao dịch và khả năng phục hồi | Chủ dự án xác nhận với dữ liệu được phép |

## 11. Nợ kỹ thuật

[Sổ tổng hợp duy nhất](../RISKS.md) chứa vấn đề, bằng chứng, ưu tiên và quyết định còn chờ. Những tình huống trên là tiêu chí, không phải biên nhận kiểm thử.

## 12. Thuật ngữ

**Ảnh logic** là đơn vị duyệt có thể gồm nhiều tệp. **Gu** là bộ lựa chọn và chính sách. **Snapshot** là trạng thái đã chốt. **Lượt** lưu kết quả của một lần xử lý. **Lô** gồm các công việc theo thứ tự. **Checkpoint** là mốc tiếp tục xử lý hoặc mốc công việc kỹ thuật theo ngữ cảnh. **Outbox** giữ sự kiện chờ giao diện tiếp nhận.
