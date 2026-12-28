# Sao chép ảnh Đạt

Kiểm tra đúng lượt và các quyết định thủ công. Xử lý cảnh báo nguồn trước. Chọn đích riêng ngoài nguồn, ngoài kho Git và ngoài dữ liệu ứng dụng.

1. Mở **Chuyển ảnh Đạt**, kiểm tra danh sách Đạt sau loại trừ, đích và kế hoạch khi trùng tên.
2. Đối chiếu tệp đi kèm. Với hai gốc, xem riêng hai nhánh JPG và RAW. Số tệp đích có thể lớn hơn số ảnh logic.
3. Xác nhận COPY. Chờ thông báo hoàn tất và đối chiếu đích trước khi giao. Không tự di chuyển hoặc xóa ảnh gốc.
4. Nếu gián đoạn, giữ đích và nhật ký. Kiểm tra tình trạng giao dịch trước khi thử lại. Chức năng phục hồi MOVE dành cho giao dịch cũ.

Nếu muốn sao chép có SHA từ lượt chỉ lưu metadata, bật Xác thực ảnh và phân tích lại trước. Xem [vì sao](../explanation/verification.md).

Nếu thấy cảnh báo quyết định lịch sử không khớp với kết quả duyệt, OTIS dừng trước COPY. Kiểm tra đúng lượt và quyết định tay. Nếu cần, phân tích mới, đối chiếu lại lựa chọn rồi lập kế hoạch mới. Không sửa dữ liệu lịch sử bằng tay.
