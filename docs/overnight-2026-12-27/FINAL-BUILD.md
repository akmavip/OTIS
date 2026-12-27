# OTIS CULLING · Windows x64 · 27/12/2026

[Hợp đồng đóng gói](../engineering-contract/03-BUILD-HANDOFF.md) · [Checkpoint](EVIDENCE-LOG.md) · [Hai sửa Gu sau PO](PHASE-4-SETTINGS.md)

**Chép nguyên thư mục `OTIS_CULLING_20261227_5ab126928703_HANDOFF` nằm cạnh repo** sang máy đích. Mở `candidate/OTIS_CULLING.exe`. Giữ `candidate/models` và `candidate/build-report.json` cùng vị trí. Không cần bộ cài OTIS, cài Python hay tải model riêng. EXE dạng PyInstaller one-file chứa Python và thư viện, phần model ngoài vẫn bắt buộc. Dùng CPU, chưa ký số. Không mang theo ảnh, Gu cá nhân, cache hay lịch sử của máy chủ.

| Thành phần | Vị trí tính từ thư mục chứa repo | Dung lượng |
|---|---|---:|
| Bộ portable, 19 tệp | `OTIS_CULLING_20261227_5ab126928703_HANDOFF/` | 365.957.645 byte · 349,00 MiB |
| EXE portable | `OTIS_CULLING_20261227_5ab126928703_HANDOFF/candidate/OTIS_CULLING.exe` | 163.732.096 byte · 156,15 MiB |
| Model và thông tin kèm theo, 12 tệp | `OTIS_CULLING_20261227_5ab126928703_HANDOFF/candidate/models/` | 202.213.452 byte · 192,85 MiB |
| EXE DEV dùng model chung | `OTIS_CULLING/dist/dev-candidate-5ab126928703-18472-12330/OTIS_CULLING.exe` | 163.732.096 byte · 156,15 MiB |

## SHA-256 đã kiểm tra

| Tệp | SHA-256 |
|---|---|
| Hai EXE mới giống từng byte | `a900371bd43e1186877474bd5b894928c40c0646594af2f674ae3e1f856f5cf9` |
| build-report.json của bước build DEV, giữ nguyên để xác minh nguồn | `1a9a0a11f749b6a7e8c1110f06ba27f296e78b883947d3a42ed336631c225487` |
| MANIFEST.json của bộ di chuyển | `[private-digest]` |
| SHA256SUMS.txt, khớp 18/18 tệp còn lại | `[private-digest]` |
| EXE gốc tại repo trước và sau | `156c4890a9b63fbfb0fb5477d80033dc1d97ca6a1985ab56c34a6a3bb3df9326` |

## Bằng chứng

- PLAN_CONTRACT_ACK=v1.1 · D001–D016. Chủ qua Muse yêu cầu đóng bản cho máy khác và smoke cách ly, ngoại lệ D004/D005/D011 chỉ cho lượt nhỏ này. G0–G4 DEV_CANDIDATE tại `5ab126928703eb4797c7c275f9689142077a2ed2`, nhánh overnight sạch trùng upstream, gồm c133c19 và d48c41e. G1 ghi trước build trong build/overnight-20261227/g4-final-5ab126928703/checkpoint.txt. Không sửa nguồn trong khi build, không cài dependency. Dùng kết quả 11 kiểm tra non-Qt ở Phase 4.
- `build.cmd --check` exit 0. `tools.qa_v5.run_child` gọi đường dẫn đầy đủ tới build.cmd qua cmd.exe /d /c, timeout 1.200 giây. 08:07:56–08:10:37 +07, PID 13624, 161,016 giây, exit 0, không còn tiến trình con. Receipt trong g4-final-5ab126928703/receipt.json. PACKAGE_CONTENTS_VERIFIED, phiên bản 1.0.0, PE AMD64 GUI, Python 3.12.10, PyInstaller 6.22.3, ONNX Runtime 1.24.4. 37 phiên bản khớp tệp khóa build.
- Kiểm CArchiveReader, PE và mã nhúng. 1.281 mục archive, 1.013 mục PYZ, xác nhận 18 DLL/PYD trọng yếu gồm Python, Qt, plugin Windows/offscreen, SQLite, OpenCV, NumPy, Pillow, ONNX Runtime, MediaPipe và VC runtime. Packager xác nhận rawpy, LibRaw, 5 tài sản Face Landmarker kèm giấy phép và nguồn gốc, SFace và 12 hash model ngoài trùng A1. Icon và SQL khớp byte. Có saved_profile_title, upgrade_delivery và caller của tiêu đề. DEV không có models cạnh EXE, dùng ../../models.
- Cảnh báo build về mediapipe.tasks.python.genai.converter thiếu công cụ chuyển đổi LLM tùy chọn. Log lúc chạy có cảnh báo thuộc tính ONNX tf_half_pixel_for_nn cũ. Không ghi nhận traceback khi chạy EXE. Script chuẩn bị smoke từng gặp KeyError do sai kiểu chữ SYSTEMROOT trước khi tạo fixture hay khởi chạy EXE. Đã sửa riêng script cục bộ, chỉ chạy một lượt smoke.

## Smoke và giới hạn

- `OTIS_CULLING.exe --automation build/overnight-20261227/release-5ab126928703/case.json` trên bản DEV, Qt offscreen, AppData/TEMP/DB riêng, PATH chỉ có hai thư mục Windows, loại biến Python và override model. Kịch bản 240 giây, supervisor 300 giây. 08:10:53–08:11:17 +07, PID 19408, 23,593 giây, exit 0, clean_close, không còn PID con. 11/11 bước. Thận trọng, Boost, fresh 6 JPG hình học giả, mở lại, đổi Ít duyệt rồi trở về Thận trọng. 1 Đạt, 5 Dự phòng, 0 Duyệt, 0 Bỏ. Cờ chờ lần lượt tắt, tắt, bật, tắt. Hash 6 fixture không đổi.
- Catalog `[private-id]`, trace `[private-id]`, generation 1. 255 dòng hợp lệ, 0 lỗi và omitted rỗng, hai pass đủ 6 ID OK, CPU 6, 6 snapshot. RUN_COMMITTED khớp commit, EXE và catalog. DONE_SHOWN sau 16,906 giây. Biên nhận `build/v11.1-runs/release-5ab126928703/report-final.json` SHA-256 `cd3c7167409023b7e449b4c4231407c343919f64472961a373c5131021303228`.
- G6 HANDOFF_PORTABLE theo yêu cầu máy khác. Tạo một thư mục mới bên ngoài repo, chỉ sao EXE, biên nhận và 12 tệp theo danh sách đã khóa. Thêm README, REPORT, MANUAL_REVIEW, MANIFEST và SHA256SUMS. Kiểm lại tất cả hash và không có liên kết chuyển hướng. Nạp hàm model_directory từ PYZ với sys.frozen và đường dẫn EXE mới, không override, kết quả chính xác candidate/models. Runner yêu cầu checkout nên smoke ở DEV, bản portable kiểm tĩnh và đồng nhất byte. Chưa chạy trên máy đích. Chưa đo tốc độ hoặc chất lượng album thật trên bản này. Không suy rộng từ 6 ảnh giả hay gán số PO cho EXE mới.
- BUILD_PASS DEV · HANDOFF_PORTABLE_VERIFIED_STATIC · SMOKE_PASS · GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED. Trên máy đích, chủ kiểm mở app, logo, Gu, JPG và RAW mẫu theo MANUAL_REVIEW.md. Không merge hoặc phát hành công khai.
