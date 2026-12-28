# Trạng thái tích hợp · 28/12/2026

[Brief](PROJECT_BRIEF.md) · [Hợp đồng](docs/engineering-contract/00-START-HERE.md) · [Danh mục tài liệu](docs/README.md)

## Sửa lỗi chốt nhóm SFace trên main

Lượt kiểm tra DEV từ `026756e` dừng khi cần tính bằng chứng khuôn mặt chưa có trong cache. [Bản sửa và ca hồi quy](docs/superpowers/plans/2026-12-28-otis-sface-timing/00-README.md) giữ nguyên chính sách chọn ảnh. 7 ca non-Qt đạt. Bản cài từ `9b1d1f2` cũng chứa lỗi này. Chỉ nghiệm thu bản sửa với DEV có biên nhận khớp commit mới. Kiểm tra lượt hoàn tất, lưu và mở lại lịch sử. Chưa nghiệm thu ảnh thật hoặc hiệu năng sau sửa.

## Bản cài đầu tiên 1.0.0 · main

Chủ dự án duyệt tích hợp trên main và đóng gói Windows x64. Xem [thay đổi](CHANGELOG.md), [P2/P3](docs/RISKS.md), [đóng gói](SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md) và [nghiệm thu](SPEC/06_LO_TRINH_PHIEN_BAN_TIEP_THEO.md). Mã nguồn và trạng thái gói chạy được xác định riêng qua source_git_commit trong biên nhận của bản cài. Không suy ra trạng thái build từ HEAD. EXE gốc vẫn thuộc bản trước.

**G4 đã đóng gói từ commit `9b1d1f249522dfd05ddd9149e8dae5e4167f7f03`**. Bộ cài `OTIS_CULLING_Setup_v1.0.0.exe` cho Windows x64 chạy CPU, 325.659.684 byte, chưa ký số. SHA-256 `1b85e5f096715bb5d5ea7c51223b361123467985aa4675481efd2c65a16fa1a7`. Đã đối chiếu 37 phiên bản phụ thuộc, 5 tài sản nhúng, 12 tệp trong models, 61 tệp đầu vào trình biên dịch và 66 mã của bộ bàn giao. Giữ gói và biên nhận ngoài Git.

**Tiếp tục tại G5**. Chủ dự án dùng MANUAL_REVIEW.md cạnh bộ cài, bắt đầu từ cài đặt trên Windows sạch có Media Foundation. Đối chiếu đúng mã trên, ghi từng lượt và thời điểm, kiểm tra cấu hình, Gu, duyệt, lịch sử, hàng đợi, hủy và phục hồi, Xác thực ảnh và COPY. Khi có kết quả, chỉ phân tích log liên quan rồi cập nhật [sổ rủi ro](docs/RISKS.md). Chưa nghiệm thu trên máy đích. Không build lại vì commit chỉ đổi tài liệu.

G3 đạt 37 ca trọng điểm ngoài Qt, đã kiểm hợp đồng cấu hình, hàng đợi, biên nhận DEV và bản cài, COPY giả, lưu và mở lại, undo/redo, kiến trúc và kiểm tra công cụ. GUI_PENDING_OWNER, EFFECTIVENESS_NOT_TESTED, PERFORMANCE_NOT_TESTED. Không chạy GUI hoặc album thật. Không lặp lại dọn dữ liệu của đợt này khi tiếp tục.

Đo lại theo [phương pháp cũ](docs/architecture/AI-REVIEW.md) cho 237 tệp Python, 57.875 dòng, 314 lớp và 2.899 hàm. 210/1.492 khai báo công khai có kiểu đầy đủ, 56 có cả kiểu và docstring. Còn 66 hàm dài trên 80 dòng và 96 hàm có độ phức tạp trên 15. Giữ R05 và R08 để theo dõi.

## Mốc trước đó · Contract v2.1 và bốn mục P1

[Checkpoint](docs/superpowers/plans/2026-12-28-otis-contract-v21-p1/PROGRESS.md) trên nền 3ae7f49. D033–D035 áp dụng [quy chuẩn AI](docs/architecture/AI-DEVELOPMENT.md). Đã bảo vệ ghi cấu hình, chặn COPY khi kết quả lịch sử mâu thuẫn, giới hạn tiến trình theo lô còn việc và bổ sung tài liệu hạn lưu. Xem [R12, R13, R15, R01](docs/RISKS.md) và [nghiệm thu](SPEC/06_LO_TRINH_PHIEN_BAN_TIEP_THEO.md). 18 ca non-Qt đạt. Chưa build, chưa kiểm GUI, ảnh thật hoặc hiệu năng. EXE cũ không chứa thay đổi này.

## Mốc trước đó · Đợt chuẩn hóa v2.0

Đợt [đánh giá bảo trì bằng AI](docs/architecture/AI-REVIEW.md) bổ sung [hướng dẫn thực hành](docs/architecture/AI-DEVELOPMENT.md) theo contract hiện hành. Xem [sổ vấn đề](docs/RISKS.md) cho R12 về ghi cài đặt, R13 về thời hạn lịch sử, R15 về dữ liệu trộn phiên bản và R01 về bộ đếm. Đây là kết quả rà soát, chưa thay đổi sản phẩm hoặc cấp quyền sửa. [Checkpoint](docs/superpowers/plans/2026-12-28-otis-ai-review/PROGRESS.md).

Contract, tài liệu và công cụ phát triển trên nền `3ae7f49`. Phiên bản 2.0 chỉ áp dụng cho quy chuẩn kỹ thuật. Không nâng phiên bản ứng dụng hay build lại EXE. Xem [checkpoint](docs/superpowers/plans/2026-12-28-otis-contract-v2/PROGRESS.md), [kiểm tra](CONTRIBUTING.md) và [sổ vấn đề duy nhất](docs/RISKS.md). R01 và R02 cần chủ dự án cân nhắc trước khi sửa giao diện hàng đợi.

## Mốc để đối chiếu

- Mã ứng dụng được rà tại **`55a8469`**. Đây là mốc source sau khi làm sạch lịch sử. Commit tài liệu và công cụ kiểm tra Git ở sau mốc này. Dùng `git rev-parse HEAD` để lấy phiên bản đang mở.
- Nhánh tích hợp mặc định là `main`. Lần đồng bộ v1.2 tại `3ae7f49` áp dụng cùng lịch sử cho `main`, `v9/update` và `overnight/2026-12-27-quality-perf`. Ba nhánh có thể phát triển độc lập về sau. Không tự chuyển nhánh hoặc đồng bộ các nhánh khác.
- Kiểm tra checkout chính với `git rev-parse --show-toplevel`, `git status -sb` và `git log -1 --oneline`. Muốn biết trạng thái máy chủ, dùng `git ls-remote --heads origin main v9/update overnight/2026-12-27-quality-perf`. Không suy ra trạng thái remote từ tên thư mục.
- Việc viết lại lịch sử thay đổi mã commit và chữ ký. Các mã, đường dẫn, nhãn chờ và số liệu trong hồ sơ cũ chỉ có giá trị lịch sử. Không khôi phục định danh đã ẩn. Không sửa biên nhận cũ để khớp mã mới.

## Đã có trong source

| Mốc Git | Nội dung | Giới hạn bằng chứng |
|---|---|---|
| `fcc9c3a` | Dùng chung model trong DEV, kiểm tra layout | Phải kiểm lại khi build |
| `5ee44e8`, `c1d43e6` | Các mốc P7 và P9 sau đổi lịch sử | Thư mục kiểm thử cũ không còn là đầu vào sẵn có |
| `1894299`, `80afc4b` | Tích hợp hàng đợi, ghi nhận QC P9 G5 và kiểm tra sau tích hợp | Hồ sơ lịch sử, không phải lần chạy mới |
| `455c66e`, `d4bc6e9`, `55a8469` | Thu gọn hàng đợi, bỏ tiêu đề ở thanh gọn, thiết kế lại bảng tiến trình | GUI mới chờ chủ dự án nghiệm thu |

## Cần lưu ý trước khi tiếp tục

**Không có lệnh chạy lại P7/P9.** Hồ sơ [multi-folder-queue](docs/multi-folder-queue/PROGRESS.md) đã kết thúc phần tích hợp. Đợt [chuẩn hóa tài liệu v1.2](docs/superpowers/plans/2026-12-28-otis-docs-sync/PROGRESS.md) dùng NO_BUILD. P2 và P3 được xử lý theo phạm vi bản cài đầu tiên.

- **Gói chạy** · EXE gốc có lịch sử riêng tại `d7f0916`. DEV cũ trước đổi lịch sử đã được dọn theo yêu cầu riêng. Không sửa biên nhận cũ hoặc thay EXE gốc. Khi có yêu cầu build, tạo candidate mới từ commit sạch.
- **GUI_PENDING_OWNER** · Kiểm tra luồng đơn, chọn nhiều thư mục, thu gọn/mở bảng tiến trình, thông báo, mở đúng lịch sử và vị trí Xác thực ảnh. [Danh sách nghiệm thu](SPEC/06_LO_TRINH_PHIEN_BAN_TIEP_THEO.md).
- **EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED** trong đợt tài liệu. Không có lần chạy ảnh thật hoặc benchmark mới.
- **Riêng tư** · Bảng từng ảnh và mã nhận diện đã được loại khỏi lịch sử được xử lý. Không bảo đảm bản sao cũ, cache máy chủ hoặc nội dung binary ngoài phạm vi quét. Một số công cụ QA cũ cần đầu vào riêng. Không đưa dữ liệu đó trở lại Git.

Khi thay đổi hành vi, cập nhật trang này cùng SPEC liên quan và checkpoint. Không chép nguyên log hoặc lưu đường dẫn máy cá nhân.
