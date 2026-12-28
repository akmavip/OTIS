[Kế hoạch và QA](00-README.md) · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · HANDOFF_PORTABLE (Setup EXE)

G0–G1 đã đối chiếu f3f1f17, build.cmd, package_windows.verify_shared_model_layout và installed.model_directory dùng chung models. Giữ nguyên biên nhận và EXE 100cedea3900. Chỉ sửa bộ cài và tài liệu theo phạm vi.

G2 CODE_COMPLETE · Hai lựa chọn Việt/Anh. Mặc định Cập nhật. Xác nhận riêng cho Cài đặt sạch, hiện đường dẫn ở trang xác nhận, UpdateReadyMemo và khi sao lưu thành công. Theo [thứ tự sự kiện Inno Setup](https://jrsoftware.org/ishelp/topic_scriptevents.htm), kiểm trước khi cài, kiểm lại ngay trước [đổi tên thư mục](https://jrsoftware.org/ishelp/topic_isxfunc_renamefile.htm) tại ssPostInstall. Lỗi sao lưu sau khi đã cài chương trình thì thông báo riêng, không mời chạy OTIS, trả mã 20. Không xóa thư mục chương trình cũ hay tự động xóa bản sao lưu. Cài ngầm và giải nén không đặt lại dữ liệu.

G3 TARGETED_CHECKS_PASS · Biên nhận tại đây, nguồn f3f1f17 + thay đổi ISS SHA-256 [private-digest].

- ISCC 6 /O- /DSourceDir=<SetupQA 100cedea3900>/candidate /DOutputDir=<repo> installer/OTIS_CULLING.iss, exit 0, output disabled. Kiểm tĩnh Python -B qua stdin exit 0, đủ 12 thông báo mỗi ngôn ngữ, chỉ một lệnh đổi tên, kiểm mặc định, xác nhận, hủy chọn, cài ngầm, portable, cổng lỗi và không có lệnh xóa. git diff --check sạch.
- PowerShell kiểm WMI đọc Win32_Process qua SWbemLocator, truy vấn tên EXE và đối chứng PID hiện tại đúng 1, exit 0. Python -B gọi MoveFileW trong thư mục tạm riêng dưới build, exit 0. Trùng đích lỗi 183, tệp con mở lỗi 5, dữ liệu còn nguyên. Sao lưu, tạo thư mục trống riêng rồi phục hồi đủ byte 4 tệp giả gồm catalog SQLite, WAL giả, settings và cache. Mở lại được Gu thử. Đây là kiểm chứng thao tác Windows riêng, chưa chạy trình cài.

G4/G6 NOT_REQUESTED. G5 GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED. Khi có Setup mới, dùng tài khoản thử. Kiểm giữ Gu sau Cập nhật và khi hủy, quay lại đổi sang Cập nhật, đóng OTIS rồi chọn Cài đặt sạch, kiểm bản sao lưu và Gu mặc định ở lần mở đầu. Thử thư mục bị khóa và kiểm báo lỗi. Để phục hồi khi OTIS đã đóng, đổi tên thư mục dữ liệu mới sang tên trống khác rồi đổi tên bản sao lưu về OTIS_CULLING trong %LOCALAPPDATA%. Chưa có log máy đích.

## Xuất Setup theo yêu cầu tiếp theo

G0–G3 · f3f1f1775ace510075e8160fe854e2f06d5ed7ae trùng upstream, chỉ có ISS và hai tệp kế hoạch của thay đổi này. Đã đọc lại hợp đồng, đối chiếu build.cmd, package_windows, installed và ISS. SHA-256 ISS khớp G3. build.cmd --check tìm thấy Python và PyInstaller. G4/G6 chờ đóng băng đầu vào. GUI_PENDING_OWNER. Không thay dữ liệu, EXE cũ hay Drive.

Trước G4 · verify_build_inputs và verify_runtime_assets kiểm 37 gói, 5 tài sản nhúng và 12 tệp runtime. Đã chuẩn bị build/setup-data-20261227-2141/pack.py (đã kiểm AST và import), dùng .venv-build/Scripts/python.exe -B với hai tham số là SHA nguồn đầy đủ và lần lượt app, setup. Chủ đã cho phép commit cục bộ đúng mẫu ISS và hai tài liệu này để xuất Setup, không push. Biên nhận G4/G6 trong build/setup-data-20261227-2141 gồm app/receipt.json, iscc/receipt.json và verified.json khi xác minh xong. G5 GUI_PENDING_OWNER.
