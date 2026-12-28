# Xử lý tình huống thường gặp

| Hiện tượng | Kiểm tra đầu tiên | Cách tiếp tục an toàn |
|---|---|---|
| Lệnh nhiều thư mục bị khóa | EXE, report, model cạnh bản cài hoặc model chung của DEV và quyền kiểm tra tiến trình | Theo [SPEC 05](../../SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md). Không sửa report |
| Không nhận ảnh | Loại nguồn và định dạng được hỗ trợ | Chọn lại chế độ. Xem [định dạng](../reference/formats.md) |
| Không tiếp tục được hàng đợi | Thiếu mốc nguồn hoặc đổi runtime | Chọn Để sau và xem từng mục |
| Lọc lại bị từ chối | Nguồn, Gu, bằng chứng và chế độ xác thực | Giữ lượt cũ, chọn Phân tích mới nếu cần |
| Không thấy lượt cũ | Kiểm tra ngày tạo. Lượt workflow 3 quá 30 ngày có thể bị xóa khi thoát, kể cả khi vừa chỉnh | [Xem hạn lưu](../../SPEC/03_KIEN_TRUC_SOURCE_VA_DU_LIEU.md#thời-hạn-lịch-sử). Không dùng thông báo thay snapshot |
| Không lưu được cài đặt | Cấu hình cũ không đọc được hoặc khác phiên bản | Giữ nguyên dữ liệu, kiểm tra quyền đọc và bản ứng dụng tương thích. Không xóa JSON hoặc DB để đặt lại |
| COPY bị chặn | Nguồn thay đổi, phạm vi Đạt hoặc đích thay đổi | Kiểm tra lại và mở kế hoạch mới khi an toàn |

Nếu vẫn gặp lỗi, giữ riêng báo cáo của đúng lượt. Chỉ chia sẻ mô tả đã ẩn danh theo [SECURITY](../../SECURITY.md).
