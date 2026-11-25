# 05 — Build, kiểm thử và tái tạo OTIS_CULLING

**Phạm vi:** OTIS_CULLING, bản phát hành đầu tiên. Số hiệu nội bộ `1.0.0` chỉ nằm trong `pyproject.toml`, `src/otis_culling/__init__.py` và thông tin phiên bản của tệp EXE (Windows bắt buộc dạng số); không xuất hiện trên giao diện, tên tệp hay tên thư mục.
**Mục đích:** để người hoặc AI tiếp theo dựng lại môi trường, build lại EXE, chạy kiểm thử và hiểu chính xác những gì đã đổi so với baseline trước khi đổi tên dự án.

## 1. Cấu trúc repository

Repository vừa là mã nguồn vừa là bản chạy: clone về là có `OTIS_CULLING.exe` cùng thư mục `models` nằm cạnh nhau.

| Đường dẫn | Nội dung |
|---|---|
| `OTIS_CULLING.exe` | Ứng dụng Windows x64 dạng một tệp (PyInstaller one-file). Lưu bằng Git LFS. |
| `models/` | Tám model chạy ngoài EXE: `pose_landmarker_lite.task`, `hand_landmarker.task`, `selfie_multiclass.onnx`, `dinov2_small_uint8.onnx`, `clip_vision_uint8.onnx`, `face_detection_yunet_2023mar.onnx`, `blinkcnn.onnx`, `pca_dinov2_32.npz`. Lưu bằng Git LFS. SHA-256 từng tệp ở tài liệu 04 mục 3.1. |
| `assets/models/` | Face Landmarker cùng manifest, giấy phép Apache-2.0, NOTICE và PROVENANCE. Năm tệp này được **nhúng vào EXE** khi build. |
| `src/otis_culling/` | Mã nguồn Python của ứng dụng (package `otis_culling`). |
| `tests/` | Bộ kiểm thử pytest (unit, integration, UI, packaging, contract, acceptance, e2e, performance). |
| `tools/` | Công cụ build (`package_windows.py`), smoke test bản đóng gói, so sánh album, benchmark, chụp ảnh giao diện cho SPEC. |
| `SPEC/` | Bộ đặc tả này và ảnh minh họa giao diện trong `SPEC/assets/`. |
| `OTIS_CULLING.spec` | Cấu hình PyInstaller. |
| `requirements-windows-build.txt` | Danh sách khóa phiên bản đầy đủ cho môi trường build Windows. |
| `build.cmd` | Build lại EXE bằng một lệnh. |
| `run_source.cmd` | Chạy ứng dụng trực tiếp từ mã nguồn (sau khi đã chạy `build.cmd` một lần). |
| `launch.py` | Điểm vào chung của bản chạy source và bản EXE. |
| `.gitattributes` | Khai báo Git LFS cho `*.exe`, `*.onnx`, `*.task`, `*.npz`. |

Không có trong repository: Ollama runtime và trọng số Qwen (không dùng trong giao diện, xem tài liệu 04 mục 11), ảnh của khách hàng, dữ liệu phiên làm việc, môi trường ảo Python, thư mục `dist/` và `build/`.

## 2. Dùng ứng dụng trên một máy mới

1. Cài **Git for Windows** (đã kèm Git LFS). Nếu dùng Git bản khác, chạy `git lfs install` một lần.
2. Clone repository. Git LFS tự tải EXE và model. Nếu `OTIS_CULLING.exe` chỉ nặng vài trăm byte, đó là con trỏ LFS chưa được tải: chạy `git lfs pull`.
3. Mở `OTIS_CULLING.exe`. Không cần cài Python, không cần launcher, không cần đặt biến môi trường.

Có thể copy hoặc di chuyển cả thư mục sang bất kỳ ổ, thư mục hay máy nào (kể cả đường dẫn có dấu tiếng Việt). Điều kiện duy nhất: `OTIS_CULLING.exe` và thư mục `models` phải nằm cạnh nhau. Nếu thiếu thư mục `models`, ứng dụng vẫn mở và phân tích được nhưng mất các phép đo tư thế, tay, vùng tóc, Blink, YuNet và gom cảnh bằng DINO; đây là chế độ suy giảm, không phải chế độ bình thường.

## 3. Dữ liệu cục bộ và cách làm sạch

Toàn bộ dữ liệu ứng dụng ghi vào **`%LOCALAPPDATA%\OTIS_CULLING`**: catalog SQLite (`sessions-v3.db`), cài đặt, lịch sử duyệt, checkpoint phân tích, nhật ký giao dịch COPY, `general-settings.ini` và cache thumbnail (`thumbnails\`). Chi tiết từng tệp ở tài liệu 03 mục 7.1.

- Ứng dụng không bao giờ ghi vào thư mục ảnh nguồn và không ghi vào thư mục chứa EXE.
- Muốn đưa ứng dụng về trạng thái như mới cài: đóng ứng dụng rồi xóa thư mục `%LOCALAPPDATA%\OTIS_CULLING`.
- Bản phát hành đầu tiên **không đọc** dữ liệu của các bản thử nghiệm trước khi đổi tên (các thư mục cũ dạng `SSAlbumMini`). Có thể xóa các thư mục cũ đó an toàn.
- Dữ liệu này có chứa ảnh thu nhỏ và crop mắt dạng JPEG; không coi là metadata thuần khi sao lưu hoặc gửi kèm báo cáo lỗi.

## 4. Cách ứng dụng tìm model

Quy tắc nằm trong [installed.py](../src/otis_culling/models/installed.py) và [pilot_assets.py](../src/otis_culling/models/pilot_assets.py):

| Trường hợp | Thư mục models |
|---|---|
| Chạy `OTIS_CULLING.exe` | `<thư mục chứa EXE>\models` |
| Chạy từ source (`launch.py`) | `<gốc repository>\models` |
| Có biến `OTIS_CULLING_MODELS` | Thư mục do biến chỉ định (chỉ dùng khi phát triển hoặc kiểm thử) |

Chế độ gom cảnh (`group_mode`) mặc định là `dino` khi `dinov2_small_uint8.onnx` có trong thư mục models, ngược lại là `off`; biến `OTIS_CULLING_GROUP_MODE` (`off`, `dino`, `dino-clip`) ghi đè. Nhờ đó EXE và bản chạy source cho cùng kết quả mà không cần cấu hình gì.

Mỗi model được nạp chỉ khi đúng SHA-256 đã pin trong mã; tệp sai byte bị bỏ qua và ghi diagnostic, không âm thầm dùng. Face Landmarker lấy từ bản nhúng trong EXE (hoặc `assets/models` khi chạy source).

Các biến môi trường còn lại chỉ dành cho phát triển: `OTIS_CULLING_FACE_LANDMARKER`, `OTIS_CULLING_BLINKCNN`, `OTIS_CULLING_ENABLE_FACE_RESEARCH`, `OTIS_CULLING_TEST_SECOND_VOLUME_TEMP` (tài liệu 03 và 04).

## 5. Build lại EXE bằng một lệnh

### 5.1 Điều kiện

- Windows 10/11 x64.
- **CPython đúng 3.12.10 x64** cài bằng trình cài đặt của python.org (có lệnh `py`). Bộ build từ chối phiên bản khác để giữ tái lập.
- Git for Windows trong `PATH` (bộ build đọc commit hiện tại và kiểm tra cây làm việc sạch).
- Kết nối mạng ở lần build đầu để `pip` tải đúng các gói trong `requirements-windows-build.txt`.

### 5.2 Thực hiện

Mở thư mục repository và chạy:

```bat
build.cmd
```

`build.cmd` làm ba việc:

1. Tạo môi trường ảo `.venv-build` (chỉ lần đầu) bằng `py -3.12`.
2. Cài đúng từng phiên bản trong `requirements-windows-build.txt` (PySide6 6.9.3, numpy 2.2.6, opencv-contrib-python 5.1.0.95, Pillow 12.3.0, mediapipe 0.10.35, onnxruntime 1.24.4, rawpy 0.28.0, PyInstaller 6.22.3 cùng toàn bộ dependency bắc cầu).
3. Chạy [tools/package_windows.py](../tools/package_windows.py) với `--dist-dir dist\release`, rồi chép `dist\release\OTIS_CULLING.exe` ra gốc repository, thay bản cũ.

`package_windows.py` kiểm trước khi build: đúng Windows AMD64 và CPython 3.12.10, từng gói đúng phiên bản khóa, `cv2` đến từ wheel opencv-contrib, Face Landmarker/manifest/giấy phép/PROVENANCE đúng hash, cây Git không có thay đổi chưa commit (trừ chính `OTIS_CULLING.exe`). Sau khi build, nó mở archive của EXE để xác nhận đủ năm tệp model nhúng đúng hash, đủ native library của rawpy, LibRaw, onnxruntime, mediapipe và module `otis_culling.models.isolated_face`, `otis_culling.models.embeddings`. Kết quả ghi vào `dist\release\build-report.json` với trạng thái `PACKAGE_CONTENTS_VERIFIED`, SHA-256 và kích thước EXE, commit nguồn, phiên bản các gói và trạng thái chữ ký Authenticode (hiện chưa ký).

Build dùng `PYTHONHASHSEED=0` và `SOURCE_DATE_EPOCH` lấy từ thời điểm commit, nên cùng commit, cùng toolchain thường cho cùng byte. Đổi phiên bản Python, gói, PyInstaller hay model có thể đổi hash EXE; khi đó đánh giá theo nội dung archive và hành vi, không theo hash.

### 5.3 Phát hành một bản EXE mới

1. Commit mọi thay đổi mã nguồn.
2. Chạy `build.cmd`.
3. Mở thử `OTIS_CULLING.exe` vừa tạo (mục 7.3).
4. `git add OTIS_CULLING.exe` rồi commit và push. Git LFS lưu tệp EXE.

## 6. Chạy từ mã nguồn

Sau khi đã chạy `build.cmd` ít nhất một lần (để có `.venv-build`):

```bat
run_source.cmd
```

Hoặc trong PowerShell:

```powershell
$env:PYTHONPATH = (Join-Path $PWD 'src')
.\.venv-build\Scripts\python.exe launch.py
```

`launch.py` gọi `multiprocessing.freeze_support()` rồi `otis_culling.app.main()`; hàm này tạo `MainWindow(workflow_version=3)`. Tự tạo `MainWindow()` không truyền workflow sẽ rơi vào workflow 2 cũ (tài liệu 01 mục 2.1). Muốn thử mà không đụng dữ liệu thật, đặt `LOCALAPPDATA` sang một thư mục tạm trong phiên PowerShell đó trước khi chạy.

## 7. Kiểm thử

### 7.1 Chạy bộ test

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
.\.venv-build\Scripts\python.exe -m pip install --no-deps -e .
.\.venv-build\Scripts\python.exe -m pytest -q
```

[tests/conftest.py](../tests/conftest.py) cho mỗi test một thư mục models rỗng, để test không vô tình dùng model thật của repository. Test cần model thật tự đặt `OTIS_CULLING_MODELS`. Test [test_repository_models_match_the_pinned_hashes](../tests/unit/test_installed_models.py) kiểm tám model trong `models/` đúng từng byte với hash đã pin.

### 7.2 Kết quả đã chạy cho bản phát hành đầu tiên

**So với baseline trên cùng môi trường Linux (Python 3.12, cùng phiên bản gói, Qt offscreen):**

| Bộ | Đạt | Không đạt | Bỏ qua |
|---|---:|---:|---:|
| Baseline trước khi đổi tên | 892 | 40 | 15 |
| OTIS_CULLING | 897 | 32 | 14 |

Ba mươi hai ca không đạt **trùng khớp từng ca** với baseline và đều là ca chỉ chạy được trên Windows: khóa tệp/handle NTFS và junction trong giao dịch COPY/MOVE, phục hồi MOVE thử nghiệm, font Segoe UI. Không có ca nào đạt ở baseline mà không đạt sau khi đổi tên. Bảy ca không đạt khác của baseline đã được gỡ khỏi repository vì phụ thuộc hồ sơ thiết kế cũ hoặc bộ ảnh nằm ngoài repository (kiểm kê action registry 70 mục, báo cáo coverage theo hồ sơ, một test blur dùng thư mục ảnh tuyệt đối). Ca còn lại (`test_v3_source_confirmation`) không ổn định về thời gian trong lần chạy baseline đầu và đạt khi chạy lại ở cả hai bản. Ca bỏ qua giảm một vì test launcher `.cmd` cũ không còn. Các test mới về vị trí model và tính di động đều đạt.

**Đối chiếu kết quả phân tích trên ảnh thật:** cùng 120 ảnh JPG của một buổi chụp, cùng toàn bộ model, chạy `tools/compare_v3_album.py` (workflow 3) trên baseline (đặt biến môi trường như launcher cũ) và trên OTIS_CULLING (không đặt biến nào). Kết quả **giống hệt**: 94 Đạt, 26 Lỗi, 0 Duyệt; cùng trạng thái mắt (50 OPEN, 49 UNKNOWN, 18 NO_FACE, 3 CLOSED), cùng số dấu hiệu và cùng quyết định, cảnh, đại diện của từng ảnh; ảnh nguồn không bị thay đổi byte nào.

Kết quả build và chạy thử trên Windows được ghi ở mục 7.4.

### 7.3 Kiểm tra nhanh một EXE mới

1. Copy cả thư mục repository sang một vị trí khác (ví dụ ổ khác, đường dẫn có dấu).
2. Mở thẳng `OTIS_CULLING.exe`: tiêu đề cửa sổ là `OTIS_CULLING`, header có logo và chữ OTIS_CULLING.
3. Chọn một thư mục ảnh nhỏ, bấm **Phân tích**, chờ xong. Mở **Kiểm tra lỗi**: không được có diagnostic `VARIANT_MODEL_UNAVAILABLE` hay báo thiếu model.
4. Kiểm `%LOCALAPPDATA%\OTIS_CULLING` đã được tạo; thư mục ảnh nguồn không có tệp mới.

Công cụ tự động sâu hơn: [tools/smoke_windows_package.ps1](../tools/smoke_windows_package.ps1) điều khiển EXE qua UI Automation với sáu ảnh RAW mẫu CC0 (danh tính ảnh mẫu trong [tools/reference/cc0_raw_reference.json](../tools/reference/cc0_raw_reference.json); bản thân các ảnh RAW không nằm trong repository).

### 7.4 Nhật ký kiểm tra trên Windows

Ghi lại mỗi lần build phát hành: ngày, commit, SHA-256 EXE, kết quả mục 7.3 và kết quả pytest trên Windows.

| Ngày | Commit nguồn | EXE | Kết quả |
|---|---|---|---|
| 26/11/2026 | `c01dbd0` | 163.174.125 byte, SHA-256 `1f616d6dc091f08e4d83105a5e07907a9dd2b398ee1def000fff32b9860a6e73`, chưa ký | `build.cmd` trên Windows 11 x64, CPython 3.12.10: `PACKAGE_CONTENTS_VERIFIED`. Copy EXE và thư mục `models` sang thư mục có dấu “Thử di động OTIS” rồi mở thẳng EXE: tiêu đề và header đúng `OTIS_CULLING`; phân tích 24 ảnh JPG thật cho 22 Đạt, 2 Lỗi, trạng thái mắt 18 NO_FACE, 4 UNKNOWN, 2 CLOSED, 6 mặt được YuNet định vị, không có diagnostic thiếu model; **trùng khớp từng con số** với bản chạy source trên Linux cho cùng 24 ảnh. Dữ liệu ghi vào `%LOCALAPPDATA%\OTIS_CULLING`. Bản build trước đó (`13e9b05`) cho ra toàn bộ NO_FACE ở thư mục có dấu, dẫn tới bản sửa nạp YuNet từ bộ nhớ (mục 8). Chưa chạy pytest trên Windows. |

## 8. Thay đổi có chủ ý so với baseline

Baseline là bản đã được chọn làm bản cuối trước khi đổi tên dự án (workflow 3). Mọi hành vi phân tích, chính sách, giao diện duyệt và COPY giữ nguyên. Các thay đổi:

| Hạng mục | Trước | Bây giờ |
|---|---|---|
| Tên dự án, tên cửa sổ, header, thông tin EXE | Nhiều tên khác nhau, có số phiên bản và chữ “Bản thử” | `OTIS_CULLING` ở mọi nơi; hằng `APP_NAME` |
| Package Python | `ssalbum_cull`, dự án `ssalbum-culling-mini` | `otis_culling`, dự án `otis-culling` |
| Tên EXE | Có số phiên bản | `OTIS_CULLING.exe` |
| Số phiên bản | `0.3.3rc4`, hiện trên tiêu đề | `1.0.0` nội bộ, không hiển thị |
| Vị trí model | Thư mục model riêng có số phiên bản; năm model tham chiếu nằm ở đường dẫn tuyệt đối ghi trong một tệp văn bản, phải chạy qua launcher `.cmd` | Một thư mục `models` phẳng cạnh EXE, tìm theo vị trí chương trình; mở thẳng EXE |
| Chế độ gom cảnh mặc định | `dino` chỉ khi chạy EXE qua launcher; source mặc định `off` | `dino` khi có model DINO, cho cả EXE và source |
| Thư mục dữ liệu | Thư mục mang tên cũ, có số phiên bản | `%LOCALAPPDATA%\OTIS_CULLING` |
| Biến môi trường | Tiền tố cũ, hai biến cho hai thư mục model | Tiền tố `OTIS_CULLING_`, một biến `OTIS_CULLING_MODELS` |
| Tệp tạm giao dịch COPY | Tiền tố cũ | `.otis-culling-tx-*.tmp` |
| Định danh preprocessing Blink | Tên cũ | `otis-culling-blink-rgb64-raw-v1` (chỉ là nhãn trong evidence/cache) |
| Thông báo khi bấm MOVE | Nhắc “bản thử nghiệm” | “Ứng dụng hiện chưa cho MOVE…”, nội dung khóa giữ nguyên |
| Nạp YuNet | OpenCV mở tệp theo đường dẫn; thất bại im lặng khi thư mục chứa ký tự Unicode (ví dụ “Thử di động”), khiến ảnh không có landmark mất bước định vị mặt | Nạp từ bytes trong bộ nhớ; kết quả giống hệt trên 60 ảnh đối chứng, có test [test_face_locator_unicode_path.py](../tests/unit/test_face_locator_unicode_path.py) |
| Qwen/Ollama | Đi kèm gói (khoảng 5,4 GB) | Không kèm; module vẫn trong source, chưa nối giao diện |
| Hồ sơ QA lịch sử, kế hoạch, bản vá cũ | Nằm trong `docs/` | Gỡ khỏi repository; nội dung cần thiết đã đưa vào bộ SPEC |

Tên tệp catalog bên trong thư mục dữ liệu (`sessions-v3.db`, `manual_overrides-v3.json`) và giá trị `workflow_version=3` là khái niệm kỹ thuật của luồng xử lý, không phải số phiên bản sản phẩm; giữ nguyên để không đổi hành vi.

## 9. Quy tắc cho người hoặc AI phát triển tiếp

1. Đọc README rồi SPEC 01 đến 05 trước khi sửa. SPEC 06 là lộ trình chưa triển khai.
2. Tạo nhánh riêng; giữ nhánh chính là baseline có thể build lại.
3. Không nâng phiên bản gói, đổi model hay đổi ngưỡng trong cùng một thay đổi “cho chạy được”. Đổi model phải đổi hash pin, ghi lý do và đo lại.
4. Khi tài liệu và mã khác nhau, mã và test là chuẩn; sửa tài liệu cho đúng.
5. Giữ các ranh giới dữ liệu: không ghi vào thư mục nguồn, COPY xác minh và không ghi đè, MOVE production bị khóa.
6. Phân biệt module có trong source với chức năng người dùng mở được (ví dụ VisionDialog/Qwen chưa nối menu).
7. Mỗi thay đổi hành vi cần test mới; trước khi phát hành chạy lại toàn bộ test, build bằng `build.cmd`, kiểm theo mục 7.3 và ghi nhật ký mục 7.4. Không chép kết quả xanh của commit cũ làm bằng chứng cho commit mới.
