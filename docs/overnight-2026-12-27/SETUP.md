# Bộ cài OTIS CULLING cho Windows x64 · 27/12/2026

**Muse chỉ cần chuyển một file lên Drive** trong thư mục cùng cấp với repo. Đối chiếu dung lượng và SHA-256 sau khi tải lên rồi mới thay bản cũ.

- `%USERPROFILE%\Desktop\mcp-workspace\OTIS_CULLING_20261227_100cedea3900_Setup\OTIS_CULLING_Setup_v1.0.0_20261227_100cedea3900.exe`
- **325.443.363 byte** · SHA-256 `1986911a1728b745caafeb25e272ca5732e884e6e2e32d1b4b227defbf9f9ca6`
- Mở Setup trên Windows 10/11 x64, cài theo người dùng. Bộ cài có sẵn Python, thư viện và model. Sau khi cài, giữ thư mục `models` cạnh `OTIS_CULLING.exe`. Không cần tải thêm model hoặc chép cả repo. Chưa ký số.
- Giữ AppId và AppVersion 1.0.0 của mẫu cài đặt. Ngày cùng 12 ký tự đầu của commit trên tên Setup phân biệt bản mới. Nếu máy đích đã có OTIS 1.0.0, cài mặc định có thể cập nhật tại chỗ. Chưa thử nâng cấp trên máy đích.

## Phạm vi và nguồn

PLAN_CONTRACT_ACK=v1.1 · D001–D016 · HANDOFF_PORTABLE theo yêu cầu xuất Setup qua Muse, dùng EXE mới từ G4 DEV_CANDIDATE. Ngoại lệ D004/D005/D011 giới hạn ở smoke cách ly. Nhánh `overnight/2026-12-27-quality-perf` sạch, trùng upstream `100cedea390046ad71dc66813216e6470e288645` khi build. So với [portable trước](FINAL-BUILD.md) chỉ thay tài liệu. Gồm hai sửa Gu và [11 kiểm tra Phase 4](PHASE-4-SETTINGS.md). Chỉ ghi đầu ra mới, biên nhận, tài liệu. Không thay mã nguồn, cài thêm thư viện, merge hay thao tác Drive.

## Bằng chứng chạy

`tools.qa_v5.run_child` giới hạn thời gian, AppData và thư mục tạm riêng. Các đường dẫn biên nhận dưới đây tính từ `build/overnight-20261227/`, mỗi bước có `receipt.json` và log riêng. G0/G1 trong `g4-final-100cedea3900/checkpoint.txt`.

| Bước | Thư mục | PID | Giây | Giới hạn |
|---|---|---:|---:|---:|
| build.cmd | g4-final-100cedea3900 | 10688 | 181,454 | 1.200 s |
| Inno Setup 6.7.3 | iscc-100cedea3900 | 24516 | 62,781 | 600 s |
| EXE Qt offscreen | setup-smoke-100cedea3900 | 17468 | 38,844 | 300 s |
| Setup thật, đích trống | setup-install-100cedea3900 | 16248 | 90,453 | 300 s |

Cả bốn bước exit 0, không còn tiến trình con. `build.cmd --check` thành công. Thư mục DEV `dist/dev-candidate-100cedea3900-20046-15718` dùng model chung, không có thư mục model riêng.

### Tệp chạy và model

- PACKAGE_CONTENTS_VERIFIED · PE AMD64 GUI · Python 3.12.10 · PyInstaller 6.22.3 · ONNX Runtime 1.24.4. Đối chiếu 37 phiên bản, 1.281 mục archive, 1.013 mục PYZ và 18 DLL/PYD chính gồm Qt Windows/offscreen, SQLite, OpenCV, MediaPipe, ONNX, LibRaw, VC runtime. Icon, SQL, 5 tài sản nhúng và hàm xử lý Gu đã kiểm tra.
- EXE 163.732.096 byte, SHA-256 `6ab89111d77635c3e11f64e6594a5b56efc7e7d1151732be3c332cf9ff323f0d`. Biên nhận DEV `build-report.json` giữ nguyên, SHA-256 `b2867c7e4264a0519c11083906751752c0d0ec065cdba0784ba2f82c92eecedc`. Trường đường dẫn model trong biên nhận mô tả môi trường build.
- Kiểm SHA-256 12/12 tệp ngoài theo `runtime_model_sha256` từ lúc đóng gói tới sau giải nén. Tổng 202.213.452 byte, gồm cả manifest, giấy phép và nguồn gốc SFace. Nạp hàm `model_directory` từ PYZ của EXE giải nén với đường dẫn mới và cờ frozen, không override. Hàm trả về đúng `candidate/models` của thư mục thử ngoài repo.

### Thử bộ cài

- Dùng [mẫu trong repo](../../installer/OTIS_CULLING.iss) với bản biên dịch tạm `iscc-100cedea3900/Setup.iss`, SHA-256 `ce741089d069b5ddaa9399d2ff5f1d13e1f091cc347eea2f8ce8c616b2520dd8`. Trỏ icon tới tệp gốc, thêm biên nhận, liệt kê 12 tệp đã khóa thay wildcard, đặt tên đầu ra bằng /F. Giữ chế độ cài mặc định, hai ngôn ngữ và đường dẫn cài theo người dùng.
- Thêm tùy chọn giải nén trong bản Setup này. Khi truyền `/PORTABLEDIR`, bắt buộc trùng `/DIR` và thư mục chưa tồn tại. Tắt trình gỡ, khóa đăng ký gỡ, shortcut và chạy ứng dụng sau cài ở chế độ này. Dùng [Uninstallable](https://jrsoftware.org/ishelp/topic_setup_uninstallable.htm) và [CreateUninstallRegKey](https://jrsoftware.org/ishelp/topic_setup_createuninstallregkey.htm). Mở Setup bình thường không kích hoạt tùy chọn này.
- Chạy chính EXE Setup có SHA ở đầu trang với `/SP- /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /NOCLOSEAPPLICATIONS /NORESTARTAPPLICATIONS /NOICONS /LANG=vi`, cả hai tham số đích trỏ tới `OTIS_CULLING_20261227_100cedea3900_SetupQA/candidate` cạnh repo. Log `setup-install-100cedea3900/install.log` SHA-256 `00d998a0cc7931a1bfbe6e1e5995065478a6a8e9eab1ff3252e25accc1d47995`. Từ 08:20:41 đến 08:22:10 +07, đủ 14/14 tệp, đúng đích, đúng hash, không có tệp thừa, không yêu cầu khởi động lại.
- Đối chiếu trước và sau cho thấy khóa gỡ OTIS trong HKCU, EXE đã cài, tệp gỡ và trạng thái hai đường dẫn shortcut không đổi. EXE gốc trong repo và Setup 09/12 cục bộ giữ nguyên SHA-256 lần lượt `156c4890a9b63fbfb0fb5477d80033dc1d97ca6a1985ab56c34a6a3bb3df9326` và `[private-digest]`.

### Thử ứng dụng và giới hạn

- Runner yêu cầu checkout nên chạy EXE DEV có cùng SHA-256 với EXE giải nén. PATH chỉ gồm thư mục Windows và System32. Mở Qt offscreen, chạy mới 6 JPG hình học giả bằng Gu Thận trọng, mở lại, đổi Ít duyệt rồi trở về Thận trọng. 11/11 bước đạt, đóng sạch. Bốn snapshot cùng catalog, 1 Đạt, 5 Dự phòng, 0 Duyệt, 0 Bỏ. Cờ chờ tắt, tắt, bật, tắt. Hash 6 ảnh không đổi.
- Trace `[private-id]`, catalog `[private-id]`, generation 1, 255 dòng hợp lệ, 0 lỗi, hai lượt đều 6/6 OK, CPU 6, DONE_SHOWN 26,641 giây khi đang nén Setup. RUN_COMMITTED khớp commit, catalog và EXE. `build/v11.1-runs/setup-smoke-100cedea3900/report-final.json` SHA-256 `ae26ed124b38cea7fe3b35a93d681309d413144f8ee6c2a54c7d4775f055ea58`.
- Cảnh báo PyInstaller về phần chuyển đổi LLM tùy chọn của MediaPipe thiếu JAX/Torch/SentencePiece và cảnh báo ONNX về thuộc tính cũ `tf_half_pixel_for_nn`. Inno Setup 6.7.3 hiện “Non-commercial use only” trong stdout, cần lưu ý nếu phân phối thương mại. Setup và ứng dụng chưa ký Authenticode.
- BUILD_PASS · SETUP_EXTRACTION_PASS · SMOKE_PASS · GUI_PENDING_OWNER · REAL_RUN_EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED. Chưa thử luồng wizard, nâng cấp, gỡ cài đặt hoặc chạy trực tiếp trên máy đích. Chủ nghiệm thu GUI và thử JPG/RAW thật ở máy đích. Không kết luận tốc độ từ ca thử nhỏ. Muse phụ trách Drive.
