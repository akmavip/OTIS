# OTIS_CULLING

Ứng dụng Windows lọc ảnh cho studio và nhiếp ảnh gia: phân tích bộ ảnh JPG/RAW, loại ảnh lỗi (mờ, nhắm mắt, cúi đầu, tối, không đọc được…), gom các tấm cùng cảnh hoặc cùng khoảnh khắc, chọn tấm đại diện, cho người dùng duyệt lại với bằng chứng và COPY các ảnh đạt sang thư mục giao khách. Mọi xử lý chạy cục bộ trên máy, không gửi ảnh lên mạng. Trạng thái “Bỏ” chỉ là quyết định duyệt; ứng dụng không xóa hay sửa ảnh gốc.

## Dùng ngay

1. Cài [Git for Windows](https://git-scm.com/download/win) (đã kèm Git LFS).
2. Clone repository:

   ```bat
   git clone [private-link]
   ```

3. Mở `OTIS_CULLING.exe` trong thư mục vừa clone.

Không cần cài Python hay đặt cấu hình gì. Có thể copy cả thư mục sang máy khác hoặc ổ khác; chỉ cần giữ `OTIS_CULLING.exe` và thư mục `models` nằm cạnh nhau.

Nếu `OTIS_CULLING.exe` chỉ nặng vài trăm byte, Git LFS chưa tải tệp thật: chạy `git lfs install` rồi `git lfs pull`.

## Clone / pull sao cho đủ file (Git LFS)

Các file nặng của repo này — `OTIS_CULLING.exe`, toàn bộ `models/*.onnx`, `*.task`, `*.npz` — được lưu bằng Git LFS: git chỉ giữ một file con trỏ vài trăm byte, file thật nằm ở kho LFS của GitHub và được tải xuống tự động khi clone/pull **nếu máy đã bật Git LFS**. Thiếu bước này thì code vẫn đủ nhưng exe và models chỉ là con trỏ, app không chạy được.

Lần đầu clone, làm đúng thứ tự:

```bat
git lfs install
git clone [private-link]
cd OTIS
git lfs pull
```

- `git lfs install` chỉ cần chạy một lần trên mỗi máy (Git for Windows đã kèm sẵn Git LFS).
- `git lfs pull` chạy thêm cho chắc: nếu clone đã tải đủ file thật thì lệnh này không tải lại gì.

Đã clone từ trước mà file chưa đủ, hoặc sau này cập nhật bản mới:

```bat
cd OTIS
git pull
git lfs pull
```

Kiểm tra đã đủ file thật chưa:

```bat
git lfs ls-files
```

Đồng thời nhìn dung lượng: `OTIS_CULLING.exe` phải nặng khoảng 156 MB và `models/clip_vision_uint8.onnx` khoảng 85 MB. File nào chỉ nặng vài trăm byte là file đó vẫn là con trỏ — chạy lại `git lfs pull`.

Lưu ý: **không dùng nút Download ZIP trên GitHub** để lấy repo này. File ZIP chỉ chứa con trỏ LFS, không chứa exe và models thật; muốn đủ file phải clone bằng git như trên.

Dữ liệu của ứng dụng (lịch sử, cài đặt, cache) nằm ở `%LOCALAPPDATA%\OTIS_CULLING`. Xóa thư mục này để làm sạch ứng dụng.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `OTIS_CULLING.exe` | Ứng dụng đã đóng gói |
| `models/` | Model chạy cạnh EXE (tư thế, tay, vùng tóc, DINO, CLIP, YuNet, Blink, PCA) |
| `assets/models/` | Face Landmarker, được nhúng vào EXE khi build |
| `src/otis_culling/` | Mã nguồn Python (PySide6) |
| `tests/` | Bộ kiểm thử pytest |
| `tools/` | Công cụ build, smoke test, so sánh và benchmark |
| `SPEC/` | Bộ đặc tả đầy đủ để phát triển tiếp |
| `build.cmd` | Build lại `OTIS_CULLING.exe` bằng một lệnh |
| `run_source.cmd` | Chạy từ mã nguồn |

## Build lại EXE

Cần Windows x64, Python 3.12.10 (bản cài của python.org) và Git. Mở thư mục repository rồi chạy:

```bat
build.cmd
```

Lệnh này tạo môi trường `.venv-build`, cài đúng phiên bản thư viện đã khóa, đóng gói, kiểm tra nội dung EXE và chép `OTIS_CULLING.exe` mới ra thư mục gốc. Chi tiết ở [SPEC 05](SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md).

## Bộ đặc tả

| Tài liệu | Nội dung |
|---|---|
| [01 — Sản phẩm và chức năng](SPEC/01_SAN_PHAM_VA_CHUC_NANG.md) | Mục đích, người dùng, từng luồng chọn nguồn, phân tích, duyệt, đại diện, lịch sử, cài đặt, COPY; chức năng chưa nối hoặc bị khóa. Đọc đầu tiên. |
| [02 — Giao diện và tương tác](SPEC/02_GIAO_DIEN_VA_TUONG_TAC.md) | Bố cục Qt, widget, màu, trạng thái, phím tắt, bộ lọc, các chế độ xem, hộp thoại; ảnh minh họa trong `SPEC/assets`. |
| [03 — Kiến trúc, source và dữ liệu](SPEC/03_KIEN_TRUC_SOURCE_VA_DU_LIEU.md) | Bản đồ module, DTO, scanner, pipeline và luồng, checkpoint/cache, SQLite, lịch sử, COPY, học gu. |
| [04 — Models và thuật toán](SPEC/04_MODELS_VA_THUAT_TOAN.md) | Danh mục model và SHA-256, cách nạp, tiền xử lý, ngưỡng, đo chất lượng/mắt/tư thế, gom cảnh, xếp hạng, chính sách quyết định. |
| [05 — Build, kiểm thử và tái tạo](SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md) | Cấu trúc repository, build, chạy source, kiểm thử, kết quả đối chiếu và danh sách thay đổi so với baseline. |
| [06 — Lộ trình phiên bản tiếp theo](SPEC/06_LO_TRINH_PHIEN_BAN_TIEP_THEO.md) | Yêu cầu đã chốt cho bản sau (bộ cài, chất lượng tự động, GPU); **chưa triển khai**. |

## Lời nhắn cho người hoặc AI phát triển tiếp

Đọc README này và SPEC 01–05 trước khi sửa. Ứng dụng chạy workflow 3 (`app.main()` tạo `MainWindow(workflow_version=3)`). Khi tài liệu và mã khác nhau, mã và test là chuẩn. Giữ nguyên model theo đúng byte và tiền xử lý; mọi thay đổi hành vi cần test mới, build lại bằng `build.cmd` và ghi lại kết quả kiểm tra. Quy tắc đầy đủ ở [SPEC 05 mục 9](SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md#9-quy-tắc-cho-người-hoặc-ai-phát-triển-tiếp).
