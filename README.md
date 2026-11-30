# OTIS_CULLING

**SHARED_EXECUTION_CONTRACT_v1.1:** Mọi AI phải đọc [AGENTS.md](AGENTS.md), bộ quy chuẩn [00-START-HERE.md](docs/engineering-contract/00-START-HERE.md), 06-DECISION-REGISTRY và 07-REVIEW-GATES trước khi lập hoặc thực thi plan. DEV dùng chung models; chỉ HANDOFF khi owner yêu cầu.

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

Dữ liệu của ứng dụng (lịch sử, cài đặt, cache) nằm ở `%LOCALAPPDATA%\OTIS_CULLING`. Giữ nguyên dữ liệu cũ; khi cần phân tích mới, sử dụng chế độ fresh/cách ly đã xác minh theo quy chuẩn, không tự xóa AppData.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `OTIS_CULLING.exe` | Ứng dụng đã đóng gói |
| `models/` | Model dùng chung cho source và DEV candidate; EXE phát hành ở gốc cũng dùng thư mục này |
| `assets/models/` | Face Landmarker, được nhúng vào EXE khi build |
| `src/otis_culling/` | Mã nguồn Python (PySide6) |
| `tests/` | Bộ kiểm thử pytest |
| `tools/` | Công cụ build, smoke test, so sánh và benchmark |
| `SPEC/` | Bộ đặc tả đầy đủ để phát triển tiếp |
| `build.cmd` | Build DEV vào candidate mới trong dist, dùng model chung |
| `run_source.cmd` | Chạy từ mã nguồn |

## Build EXE phát triển

Cần Windows x64, Python 3.12.10, Git và môi trường build đã được cấu hình đúng các phiên bản khóa. Hướng dẫn thiết lập lần đầu có trong [SPEC 05](SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md).

~~~bat
build.cmd --check
build.cmd
~~~

`--check` chỉ kiểm tra Python hiện có, khả năng tìm PyInstaller và đường dẫn dự kiến; không tạo EXE. Lệnh build tạo một DEV candidate mới tại `dist/dev-candidate-<commit12>-<suffix>/`, dùng chung `models/` tại gốc repo, không cài lại dependency, không xóa candidate cũ và không ghi đè EXE gốc. Packager yêu cầu tracked inputs đã commit; báo cáo nằm cạnh EXE mới. Không tự chạy full suite/GUI/benchmark. Handoff portable hoặc phát hành EXE gốc cần yêu cầu riêng.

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

Đọc AGENTS.md và bộ quy chuẩn engineering-contract v1.1 trước khi lập plan, thực hiện, build hoặc điều tra logs. SPEC 01–05 là tài liệu tham chiếu kỹ thuật; các chỉ dẫn thực thi cũ không được dùng để vượt quy chuẩn đã duyệt. Workflow 3 hiện hành giữ nguyên. Không tự thay model/ngưỡng, xóa cache, chạy full suite, test Qt/GUI hoặc build khi không cần. Owner tự chạy app và nghiệm thu GUI; AI kiểm tra logic tối thiểu và logs thực tế. Xem [SPEC 05](SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md) và [quy chuẩn build/handoff](docs/engineering-contract/03-BUILD-HANDOFF.md).
