# Quyền riêng tư và báo cáo sự cố

OTIS xử lý ảnh và dữ liệu nhận diện cục bộ. Chỉ người được phép mới được tiếp cận ảnh, ảnh cắt, vector, báo cáo có tên ảnh, DB, nhật ký, lịch sử và dữ liệu nhận diện nguồn. Xem [D017](docs/engineering-contract/08-PRIVACY-GIT.md).

## Khi nghi ngờ lộ dữ liệu hoặc có nguy cơ mất ảnh

1. Dừng thao tác có nguy cơ. Không ghi đè đích, chạy lại COPY, xóa log, thay lịch sử Git hoặc gửi ảnh đi để thử.
2. Báo riêng cho chủ dự án qua kênh đã thống nhất. Chỉ cung cấp phiên bản, loại sự cố, phạm vi, bước tái hiện với dữ liệu giả và kết quả mong đợi. Nếu chưa có kênh riêng, yêu cầu một kênh trước khi chia sẻ chi tiết.
3. Giữ bằng chứng gốc ở nơi riêng có kiểm soát truy cập. Nếu thông tin xác thực bị lộ, chủ sở hữu cần xử lý thu hồi hoặc thay thế qua kênh quản trị.
4. Ghi tóm tắt đã ẩn danh và quyết định cần thực hiện vào [sổ theo dõi](docs/RISKS.md). Không gửi thông tin nhạy cảm qua issue công khai. Ghi rõ phạm vi đã kiểm tra trước khi kết luận.

## Phạm vi bảo vệ

Hãy phân biệt dữ liệu bị Git bỏ qua, file đã được theo dõi, LFS và bản sao bên ngoài. Công cụ quét chỉ phát hiện một số mẫu. Việc thay lịch sử Git không tự thu hồi mọi bản sao. Kiểm tra nguồn gốc và giấy phép của từng model trước khi phân phối. Chưa có chính sách cam kết thời gian phản hồi hoặc hỗ trợ dài hạn cho từng phiên bản.

## Lịch sử và thời gian lưu

Trong workflow 3, lượt tạo cách đây hơn 30 ngày có thể bị xóa tự động khi thoát bình thường. Việc này không xóa ảnh nguồn và không bảo đảm xóa dữ liệu học, liên kết gốc, thông báo, khóa duyệt, cache hoặc bản sao riêng. Xem [quy tắc lưu](SPEC/03_KIEN_TRUC_SOURCE_VA_DU_LIEU.md#thời-hạn-lịch-sử). Tiếp tục bảo vệ các dữ liệu còn lại.
