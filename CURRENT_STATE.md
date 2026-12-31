# Trạng thái tích hợp · 29/12/2026

**01/01/2027 · Chốt kết quả RAW** · [Kết quả đo](docs/superpowers/plans/2026-12-31-otis-performance-phase2.md#final-verification-and-dino-results) thay cho trạng thái chờ kiểm tra bên dưới đối với luồng đơn 576 RAW. Thời gian sau khi chấm giảm từ 57,982 giây ở EXE 6503002 xuống 50,868 rồi 40,107 giây qua hai đợt tối ưu. GUI từ mã nguồn hoàn tất trong 314,969 giây, giữ nguyên 576 quyết định và thứ tự ảnh. EXE mới, máy chính và 3.000–5.000 ảnh vẫn NOT_TESTED.

**01/01/2027 · Theo dõi GPU** · [Cài đặt chung và tiến trình](SPEC/02_GIAO_DIEN_VA_TUONG_TAC.md) cho phép chọn ưu tiên GPU hoặc chỉ dùng CPU. Thay thế mặc định cũ bằng chuyển đổi một lần khi mở kho cài đặt. [Phạm vi đo](SPEC/04_MODELS_VA_THUAT_TOAN.md#phân-vùng-khuôn-mặt-trên-gpu) chỉ gồm phân vùng mặt.

**01/01/2027 · v9/update** · Cấu hình mới ưu tiên DirectML cho phân vùng mặt trong luồng song song. Xem [tiến độ đóng gói](docs/superpowers/plans/2026-12-30-otis-smooth-ui-review-copy/PROGRESS.md) và [kết quả đối chiếu](docs/superpowers/plans/2026-12-31-otis-performance-phase2.md). Bản DEV dùng chung model trong checkout. Nghiệm thu GUI và chạy album trên EXE mới vẫn chờ kiểm tra.

**Cập nhật 31/12/2026 trên v9/update** · [Tiến độ](docs/superpowers/plans/2026-12-30-otis-smooth-ui-review-copy/PROGRESS.md). Đã bỏ tooltip nhóm tạm thời, thống nhất khung dialog Studio và sửa xác minh báo cáo DEV để menu Lọc nhiều thư mục nhận bản dựng mới. Nghiệm thu GUI và album thật vẫn chờ kiểm tra.

**QC lần 1 · 29/12/2026** — [Kế hoạch](docs/superpowers/plans/2026-12-29-otis-studio-qc1/00-README.md) và [quyết định khóa](docs/superpowers/plans/2026-12-29-otis-studio-qc1/02-OWNER.md). Chủ dự án đã duyệt demo, bước 5–7 và code bước 8–11. [Bước 12 rà hồi quy](docs/superpowers/plans/2026-12-29-otis-studio-qc1/12-REGRESSION.md) đã đối chiếu B01–24. Theo phê duyệt sau bước 12, đã bỏ vùng bấm Giữ/Bỏ phụ (R1) và tách nhãn ảnh cùng cảnh khỏi nút điều hướng (R2). R3 giữ nguyên chờ kiểm chứng phục hồi. Đã push commit `7eaf982cadb78b30b19354587693e7b1e02bdfcd` và tạo DEV candidate tại `dist/dev-candidate-7eaf982-studio/`. Build report đạt `PACKAGE_CONTENTS_VERIFIED`, GUI smoke chưa chạy. Xem [checkpoint](docs/superpowers/plans/2026-12-29-otis-studio-qc1/PROGRESS.md).

**OTIS Studio · [ST01–ST08](docs/superpowers/plans/2026-12-29-otis-v9-ui-studio/03-OWNER-DECISIONS.md)** có ưu tiên hơn đề xuất cũ. Chỉ đổi khi chủ dự án yêu cầu rõ ràng. Đã nghiệm thu DEV f0ebedc với ngoại lệ E01–E04.

[Brief](PROJECT_BRIEF.md) · [Hợp đồng](docs/engineering-contract/00-START-HERE.md) · [Danh mục tài liệu](docs/README.md)

## OTIS Studio · nhánh tính năng 29/12/2026

[Rà v9](docs/superpowers/plans/2026-12-29-studio-v9-review/README.md) · Chủ dự án đã thử source nhóm 1 gallery, đánh giá khá ổn và cho phép chuyển nhóm. Chưa có kết quả riêng từng ca GUI. Giữ hàng ảnh theo tỷ lệ, dải tên riêng 28 px, icon custom và viền chọn 2 px. Nhóm 2 đã áp Q38 khi phân tích mới thành công, dùng icon chung ở bộ lọc và giữ chỗ cho thanh thao tác. Chủ dự án đã thử source nhóm 2 và đồng ý chuyển nhóm. Nhóm 3 đã đưa danh sách queue vào vùng riêng trên footer theo Q39 và được chủ dự án đồng ý chuyển nhóm. Nhóm 4 đã thêm nút thu/mở sidebar, lưu tùy chọn riêng và chỉnh giao diện lịch sử. Nhóm 3–4 đã push fba4a2f. Nhóm 5 đã chỉnh khung dialog, chi tiết ảnh, Xem lớn và giao diện COPY. Chủ dự án đồng ý chuyển nhóm 6. Header, chuông và popup thông báo đã chỉnh theo Studio, giữ nguyên logo. Chủ dự án đánh giá bước 9 ổn. [Bước 10](docs/superpowers/plans/2026-12-29-studio-v9-review/10-REGRESSION.md) đã đối chiếu d8e1b51 với a8e29a3. 11 test phi Qt đạt. Thiếu receipt GUI từng ca. Đã build DEV f0ebedc. Chủ dự án đánh giá bước 11 ổn. [Bước 12](docs/superpowers/plans/2026-12-29-studio-v9-review/12-ACCEPTANCE.md) đã hoàn tất. Chủ dự án chấp nhận các ngoại lệ, giữ NOT_TESTED cho từng ca thiếu bằng chứng. Các phase dưới là lịch sử.

[Phase 2](docs/superpowers/plans/2026-12-29-otis-v9-ui-studio/00-README.md) đổi phần trình bày của shell, logo, Cài đặt chung, Quản lý bộ nhớ, tiến độ nguyên và thanh dưới. Chưa tích hợp vào nhánh mặc định. GUI_PENDING_OWNER. Chưa build DEV hoặc kiểm tra hàng đợi trên EXE. Giữ các mốc dưới đây theo thời điểm ghi nhận.

Phase 3 đồng bộ [Cài đặt lọc và Gu](SPEC/02_GIAO_DIEN_VA_TUONG_TAC.md) trên cùng nhánh tính năng. Đã kiểm giao diện Qt cô lập ở ba mức hiển thị, lưu và đọc lại Gu, hủy và áp dụng trên phiên tổng hợp. Phép tính lại dùng kết quả mô phỏng. Ca kiểm hết hạn cũ thiếu thuộc tính nguồn trong dữ liệu giả, đã kiểm riêng bằng PhotoAsset. GUI_PENDING_OWNER, chưa đo hiệu năng hay hiệu quả lọc thực tế.

Phase 4 trên nhánh tính năng đồng bộ vùng duyệt, bộ lọc và menu. Kiểm tra Qt cô lập trên dữ liệu tổng hợp ở ba mức hiển thị, đối chiếu ID quyết định, loại trừ, danh sách COPY và hoàn tác. GUI_PENDING_OWNER. Chưa kiểm trên màn hình thật, EXE, ảnh thật hoặc ma trận hàng đợi DEV. Phase 6 cần chạy lại các ca xác minh, ghi rõ ngoại lệ nếu dữ liệu giả của test_companions_and_expiry chưa được sửa theo phạm vi đã duyệt. Ca gốc Phase 3 vẫn thất bại.


## Mốc để đối chiếu

- Mã ứng dụng được rà tại **`55a8469`**. Đây là mốc source sau khi làm sạch lịch sử. Commit tài liệu và công cụ kiểm tra Git ở sau mốc này. Dùng `git rev-parse HEAD` để lấy phiên bản đang mở.
- Nhánh tích hợp mặc định là `main`. Lần đồng bộ này áp dụng cùng lịch sử cho `main`, `v9/update` và `overnight/2026-12-27-quality-perf`. Ba nhánh có thể phát triển độc lập về sau. Không tự chuyển nhánh hoặc đồng bộ các nhánh khác.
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

**Không có lệnh chạy lại P7/P9.** Hồ sơ [multi-folder-queue](docs/multi-folder-queue/PROGRESS.md) đã kết thúc phần tích hợp. Đợt [chuẩn hóa tài liệu](docs/superpowers/plans/2026-12-28-otis-docs-sync/PROGRESS.md) dùng NO_BUILD. Chưa có kế hoạch tính năng tiếp theo được kích hoạt qua trang này.

- **Gói chạy** · EXE gốc có lịch sử riêng tại `d7f0916`. Candidate DEV cũ được tạo trước khi đổi lịch sử. Không khẳng định gói đó được build từ SHA hiện hành. Không đổi tên, sửa report hoặc thay EXE. Khi có yêu cầu build, tạo candidate mới từ commit sạch.
- **GUI_PENDING_OWNER** · Kiểm tra luồng đơn, chọn nhiều thư mục, thu gọn/mở bảng tiến trình, thông báo, mở đúng lịch sử và vị trí Xác thực ảnh. [Danh sách nghiệm thu](SPEC/06_LO_TRINH_PHIEN_BAN_TIEP_THEO.md).
- **EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED** trong đợt tài liệu. Không có lần chạy ảnh thật hoặc benchmark mới.
- **Riêng tư** · Bảng từng ảnh và mã nhận diện đã được loại khỏi lịch sử được xử lý. Không bảo đảm bản sao cũ, cache máy chủ hoặc nội dung binary ngoài phạm vi quét. Một số công cụ QA cũ cần đầu vào riêng. Không đưa dữ liệu đó trở lại Git.

Khi thay đổi hành vi, cập nhật trang này cùng SPEC liên quan và checkpoint. Không chép nguyên log hoặc lưu đường dẫn máy cá nhân.
