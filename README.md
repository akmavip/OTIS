# OTIS CULLING

Ứng dụng Windows giúp studio chọn ảnh từ bộ JPG và RAW trên máy. Bạn chọn nguồn, áp dụng Gu, duyệt lại ảnh theo ba nhóm **Đạt**, **Loại**, **Xem lại**, rồi xác nhận sao chép ảnh Đạt. Đánh dấu Loại vẫn giữ tệp gốc.

[Giới thiệu dự án](PROJECT_BRIEF.md) · [Trạng thái và việc còn mở](CURRENT_STATE.md) · [Bản đồ tài liệu](docs/README.md) · [Hướng dẫn cho agent](AGENTS.md)

## Dùng đúng phiên bản

| Nhu cầu | Điểm bắt đầu |
|---|---|
| Làm việc với mã mới nhất đã tích hợp | Kiểm tra nhánh và commit theo [trạng thái](CURRENT_STATE.md). Git cần Git LFS cho các tệp lớn. |
| Chạy từ source | Dùng `run_source.cmd` trong checkout đã có môi trường phát triển. Hàng đợi cần biên nhận của EXE nên sẽ bị khóa khi chạy từ Python. |
| Thử lọc nhiều thư mục | Mở EXE DEV đã xác minh bên trong `dist`, giữ nguyên `build-report.json` cạnh EXE và thư mục `models/` dùng chung ở gốc repo. |
| Dùng EXE tại gốc | Đây là bản đã lưu từ trước. Cập nhật mã bằng Git không biên dịch lại EXE này. Không dùng bản này làm bằng chứng cho tính năng mới. |

## Lượt lọc đầu tiên

1. Chọn **JPG + RAW**, **Chỉ RAW** hoặc hai thư mục JPG và RAW riêng trong luồng đơn. Chọn Gu và kiểm tra **Xác thực ảnh** trong cài đặt chung. Nên giữ bật khi cần kiểm tra nội dung.
2. Bấm **Phân tích**. Nếu muốn xử lý lần lượt nhiều bộ độc lập, dùng **Lọc nhiều thư mục…** trên bản DEV đủ điều kiện. [Cách chọn và theo dõi từng thư mục](SPEC/02_GIAO_DIEN_VA_TUONG_TAC.md).
3. Xem kết quả, sửa quyết định nếu cần. Mở lại một lượt đã lưu qua lịch sử. Lọc lại phụ thuộc dữ liệu đã lưu và nguồn còn hợp lệ.
4. Chọn **Chuyển ảnh Đạt**, kiểm tra đích và xác nhận COPY. Nếu có xung đột, xem thông báo trước khi tiếp tục. Giữ ảnh gốc nguyên vẹn.

## Môi trường phát triển

Trong checkout chính đã có sẵn, kiểm tra trước khi làm việc bằng PowerShell.

```powershell
git rev-parse --show-toplevel
git status --short --branch
git lfs version
git lfs ls-files
```

Nếu thiếu tệp LFS, người quản lý checkout có thể dùng `git lfs pull` với quyền truy cập repo. SFace cần tệp cục bộ có nguồn gốc hợp lệ riêng. Không suy ra đã có đủ model từ việc tải xong LFS. Xem [chuẩn bị môi trường và build](SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md). Sau thay đổi lịch sử, tránh đẩy lại các nhánh cũ từ máy khác.

## Quy tắc cộng tác

Agent bắt đầu bằng [AGENTS.md](AGENTS.md). Các tài liệu trong `docs/engineering-contract/` là tài liệu tham khảo của dự án. Dữ liệu phiên mặc định nằm tại `%LOCALAPPDATA%/OTIS_CULLING`. Ảnh, danh sách từng ảnh, nhật ký và thông tin nhận diện chỉ lưu cục bộ ngoài Git. Có thể tham khảo [tài liệu privacy](docs/engineering-contract/08-PRIVACY-GIT.md) khi chia sẻ kết quả.

