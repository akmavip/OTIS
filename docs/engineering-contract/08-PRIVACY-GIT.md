# 08 · Quyền riêng tư và đồng bộ Git

[Hợp đồng v2.1](00-START-HERE.md) · [D017 và D018](06-DECISION-REGISTRY.md) · áp dụng từ 28/12/2026, gồm cả khi tiếp tục kế hoạch cũ.

## D017 · Bằng chứng dùng ở đâu?

| Chỉ giữ cục bộ ngoài Git | Có thể ghi vào Git sau khi rà |
|---|---|
| Ảnh, RAW, XMP, ảnh cắt, thumbnail, khuôn mặt, vector và ảnh màn hình có nội dung thật | Fixture tự tạo, không nhận diện người thật, có mô tả nguồn gốc |
| Tên và đường dẫn ảnh, tên khách, mã lượt/phiên/tài sản thật, định danh ổ, fingerprint nguồn, hash album | Nhãn giả độc lập không suy ra tên gốc, tình huống tối thiểu tái hiện bằng dữ liệu giả |
| DB, cache, log thô, bảng từng ảnh, báo cáo, nhật ký chuyển tệp, liên kết phiên riêng, thông tin liên hệ | Mô tả lỗi đã ẩn danh, kết quả tổng hợp được phép, phương pháp, giới hạn, commit source và hash gói công khai phù hợp |

Không đọc hoặc đưa token, cookie, khóa riêng và thông tin xác thực vào báo cáo. Dùng thư mục dữ liệu riêng do chủ dự án chỉ định. Giữ liên kết giữa nhãn giả và lượt thật ở đó. Không băm tên ảnh để làm nhãn trong repo. Kể cả khi log được tạo dưới thư mục build bị bỏ qua, không stage, đóng gói hay chép log vào tài liệu. Không tự xóa dữ liệu cũ.

## Trước mỗi commit đã được phép

1. Xác nhận nhánh, HEAD, upstream, trạng thái và tệp thuộc phạm vi. Stage từng đường dẫn đã duyệt. Không dùng stage toàn bộ hoặc ép thêm tệp bị bỏ qua.
2. Chạy từ gốc checkout bằng môi trường Python hiện có.

```powershell
git diff --cached --name-only --no-renames --diff-filter=d
git diff --cached --check
python -B tools/check_staged_privacy.py
```

3. Đọc phần thay đổi đã stage trong môi trường riêng. Bộ kiểm tra đọc toàn bộ phiên bản trong index của từng tệp thêm hoặc sửa, kể cả dòng cũ. Số thứ tự tệp trong cảnh báo khớp danh sách của lệnh đầu tiên. Nó không hiểu đầy đủ ngữ cảnh, không quét lịch sử, ảnh nhúng hay nội dung thật đằng sau con trỏ LFS. Không có hook tự cài. Mã thoát khác 0 yêu cầu xử lý rồi kiểm tra lại. Tệp nhị phân, LFS, CSV, tệp đặc biệt và tệp vượt 4 MiB cần xem xét riêng. Khi mẫu giả bị chặn, ưu tiên thay bằng dữ liệu trung tính. Không bỏ qua cảnh báo chỉ vì cần commit nhanh.
4. Kiểm tra tên nhánh, tên tệp, nội dung commit, tác giả và committer. Dùng danh tính dự án được duyệt cho agent, chẳng hạn `OTIS Contributor` và `contributor@example.invalid` theo lần ẩn danh lịch sử. Không đổi cấu hình cá nhân toàn máy. Không đưa URL riêng, thông tin liên hệ hoặc phiên trò chuyện vào trailer.
5. Nếu phát hiện thông tin đã push, dừng phát tán, báo loại dữ liệu và phạm vi mà không lặp giá trị. Sửa commit mới không xóa lịch sử trước đó. Viết lại lịch sử, thay reflog, liên hệ bên ngoài hay force-push đều cần quyền riêng. Khi thông tin xác thực bị lộ, chủ sở hữu cần thu hồi hoặc xoay khóa qua kênh quản trị phù hợp.

D030 bổ sung kiểm tra chất lượng. Khi dùng hook tùy chọn, vẫn kiểm tra thủ công nội dung, tác giả và thông điệp. Không tự cài hook. Xem [CONTRIBUTING](../../CONTRIBUTING.md).

## D018 · Khi thay đổi source

- Mục tiêu hoặc đối tượng sử dụng đổi → cập nhật [brief](../../PROJECT_BRIEF.md) và README.
- Hành vi, giao diện, dữ liệu, model, build hoặc kiểm thử đổi → sửa [SPEC tương ứng](../README.md) và kiểm tra nguồn liên kết. Giữ biên nhận cũ đúng thời điểm.
- Đổi trạng thái tích hợp, blocker hoặc phạm vi nghiệm thu → cập nhật [trạng thái](../../CURRENT_STATE.md) và checkpoint duy nhất của kế hoạch. Nếu tài liệu không bị tác động, ghi lý do trong checkpoint.
- Thay quy tắc làm việc → đối chiếu AGENTS, 00, 04, 06, 07 và tài liệu liên quan. Không tự mở rộng thẩm quyền.

Trước push, đối chiếu nhánh đích trực tiếp với remote. Chỉ cập nhật nhánh được duyệt bằng push bình thường khi đã kiểm tra tổ tiên. Không tự gộp thay đổi song song, đẩy nhánh lịch sử hoặc ghi đè nhánh đã dịch chuyển. Sau push, đối chiếu SHA và trạng thái checkout. Không dùng quyền của đợt đồng bộ cũ cho lần sau.
