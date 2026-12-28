# 05 · Chạy source, build và kiểm tra

[Brief](../PROJECT_BRIEF.md) · [Trạng thái](../CURRENT_STATE.md) · [Mục lục](../docs/README.md) · [Bản lịch sử](history/05_BUILD_KIEM_THU_VA_TAI_TAO.md)

## Chuẩn bị trên Windows x64

Dùng Git for Windows và Git LFS cho checkout được phép. Kiểm tra [pyproject.toml](../pyproject.toml) cho phụ thuộc phát triển và [requirements-windows-build.txt](../requirements-windows-build.txt) cho bộ phiên bản đóng gói. Môi trường build dùng CPython 3.12.10 AMD64. Chỉ cài một wheel OpenCV theo tệp khóa.

Nếu chủ dự án cần khởi tạo môi trường mới, các lệnh PowerShell dưới đây dành cho một thư mục `.venv-build` chưa tồn tại, sau khi xác nhận `py -3.12` chọn đúng bản vá và kiến trúc. Agent chỉ cài đặt khi được yêu cầu riêng.

```powershell
py -3.12 -c "import platform; print(platform.python_version(), platform.machine())"
py -3.12 -m venv .venv-build
.\.venv-build\Scripts\python.exe -m pip install -r requirements-windows-build.txt
```

Kiểm tra tệp LFS, `assets/models/` và `models/`. SFace cần tệp cục bộ `face_recognition_sface_2021dec.onnx`, manifest, thông tin nguồn gốc và giấy phép phù hợp. Git bỏ qua riêng tệp trọng số này. Không lấy tệp từ một album, bản build khác hoặc nguồn chưa xác minh để vượt kiểm tra.

## Chọn lệnh theo mục đích

| Lệnh chạy tại gốc repo | Kết quả và giới hạn |
|---|---|
| `run_source.cmd` | Chủ dự án mở UI từ source qua môi trường build và `launch.py`. Không tạo gói và không đủ điều kiện mở hàng đợi. |
| `build.cmd --check` | Kiểm tra Git, interpreter, khả năng tìm PyInstaller và đường dẫn dự kiến. Không kiểm đầy đủ model hoặc tạo EXE. |
| `build.cmd` | Khi được duyệt, tạo DEV mới trong `dist/dev-candidate-<commit12>-<suffix>/`. Không thay EXE gốc. |
| `build.cmd --gpu-runtime` | Đường build tùy chọn cần bộ DirectML đã chuẩn bị. Không tự kích hoạt hoặc cài phụ thuộc. |

[Wrapper](../build.cmd) có thể dùng interpreter portable đã ghim với site-packages hiện có khi cần. [Packager](../tools/package_windows.py) kiểm tra đầu vào đã commit, phiên bản, tài nguyên, backend, nội dung gói và layout. Chỉ nhận kết quả khi EXE, hash và `build-report.json` khớp. `PACKAGE_CONTENTS_VERIFIED` không phải nghiệm thu GUI.

## Khi menu nhiều thư mục bị khóa

1. Xác định đúng EXE đóng gói và report cùng thư mục dưới `dist`. Trường `source_git_commit` chỉ phản ánh mốc dùng khi build. Không thay SHA bằng HEAD hiện tại.
2. [verify_queue_build](../src/otis_culling/workflows/queue_receipt.py) kiểm tra phiên bản, hash EXE, spec, tệp khóa và layout. DEV dùng model chung và cấm models cạnh EXE. Bản cài yêu cầu đủ 12 tệp tại models cạnh EXE và đối chiếu từng hash. Report không ký chỉ chứng minh tính nhất quán trong phạm vi kiểm tra.
3. Kiểm tra khả năng giám sát tiến trình và kiểm tra runtime/model trước khi thêm hoặc nối việc. Không mở khóa bằng cách bỏ qua xác minh. Không mặc định EXE gốc hoặc gói portable có quyền mở menu này.

## Chọn kiểm tra phù hợp

Khi sửa logic hàng đợi, cân nhắc các ca cụ thể trong [unit](../tests/unit/test_folder_queue.py), [catalog](../tests/integration/test_folder_queue_catalog.py) và [xác thực](../tests/unit/test_image_verification.py). Chọn node bị tác động trong QA manifest, không chạy toàn bộ theo danh sách này. GUI, album và hiệu năng do chủ dự án nghiệm thu. Xem [quy chuẩn build](../docs/engineering-contract/03-BUILD-HANDOFF.md) và [hướng dẫn bằng chứng](../docs/engineering-contract/02-LEAN-QA-LOGS.md).

Bàn giao portable chỉ thực hiện khi có yêu cầu cụ thể. Không coi việc chép EXE DEV ra ngoài checkout là một bản bàn giao.

## Bộ cài độc lập 1.0.0

Chỉ khi chủ dự án yêu cầu, dùng [build_setup.py](../tools/build_setup.py) với Python của môi trường build, hai đối số lần lượt là thư mục DEV vừa xác minh và đường dẫn ISCC.exe của Inno Setup 6 có tiếng Việt. Ví dụ lệnh với các biến PowerShell đã xác định.

~~~powershell
.\.venv-build\Scripts\python.exe -B tools\build_setup.py $DevDir $Iscc
~~~

Công cụ tạo thư mục mới cạnh repo, biên nhận HANDOFF_PORTABLE riêng, kèm EXE, model, giấy phép sẵn có, spec và lock. Không ghi đè report DEV. [Mẫu Inno](../installer/Release.iss) nén dữ liệu đó thành một Setup. Máy đích Windows x64 chạy Setup, không cần checkout hoặc cài Python. Cài theo tài khoản. Nếu có dữ liệu cũ, mặc định giữ dữ liệu, tùy chọn cài sạch sao lưu thư mục cũ. Không ép xóa dữ liệu máy đích. Kiểm tra GUI, mở menu hàng đợi và lọc thử trên máy đích trước khi nghiệm thu. Xem [ADR-008](../docs/decisions/ADR-008-installed-queue.md).
