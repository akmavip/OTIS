# Lịch sử thay đổi

[Trạng thái](CURRENT_STATE.md) · [Sổ rủi ro](docs/RISKS.md)

## Sau bản cài 1.0.0 · Chưa phát hành

- Sửa lỗi `timing` khiến quá trình lọc có thể dừng ở 99% khi cần so sánh khuôn mặt chưa có trong cache.

## 1.0.0 · Bản cài đầu tiên · 28/12/2026

- Bản Windows x64 kèm runtime CPU, model và xác minh hàng đợi độc lập với repo.
- Thẻ hoàn thành tự ẩn, nút chờ mở kết quả và thông báo hoạt động độc lập với bảng thu gọn.
- Cảnh báo riêng khi không lưu được bản sao JSON sau khi lưu quyết định. Tách lưu cấu hình khỏi Qt và dùng chung phép chuyển đổi cho worker và lịch sử.
- Kiểm tra tài liệu trong index, đường dẫn checkout và các điểm vào chính. Giữ nguyên chính sách lọc và dữ liệu phiên hỗ trợ.

### Contract v2.1 và P1

- Agent phải lần đúng luồng, nêu giới hạn dữ liệu, kiểm chứng kết quả tại nơi dùng và ghi điểm tiếp tục.
- Bảo vệ cấu hình không đọc được khi nhập lần đầu và khi lưu. Giới hạn tiến trình và lỗi theo lô còn việc. Chặn COPY nếu lịch sử trộn phiên bản cho kết quả trái với giao diện.
- Bổ sung tài liệu về hạn lịch sử hơn 30 ngày kể từ khi tạo. Giữ nguyên cơ chế dọn.

### Quy chuẩn phát triển v2.0

- Giữ D001–D018, bổ sung D019–D032 về Python, kiến trúc, tài liệu, kiểm tra, tương thích và điều kiện hoàn thành.
- Tổ chức hướng dẫn theo mục đích đọc, bổ sung hồ sơ kiến trúc, ADR, quy trình cộng tác và báo cáo sự cố.
- Bổ sung cấu hình Ruff, Pyright, EditorConfig và hook tùy chọn, kiểm tra import và dữ liệu thiết lập tổng hợp.
- Phạm vi phát triển và tài liệu. Không đổi phiên bản ứng dụng, thuật toán, EXE hoặc thư viện runtime.

## Mốc lịch sử

- `3ae7f49` · Chuẩn hóa tài liệu và hợp đồng v1.2 sau thay đổi lịch sử Git.
- `55a8469` · Bảng tiến trình hàng đợi dạng nổi.
- `1894299` · Tích hợp hàng đợi nhiều thư mục và Xác thực ảnh.

Các mốc trên phản ánh lịch sử source. Xác minh gói và nghiệm thu riêng theo [SPEC 05](SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md).
