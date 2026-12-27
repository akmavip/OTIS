# 576 RAW trên bản Setup ngày 27/12 · đối chiếu bản 09/12

**Kết quả sau 542,578 giây (9 phút 02,578 giây)**. 172 Đạt, 240 Dự phòng, 68 Duyệt, 96 Bỏ. Đạt và Dự phòng cộng lại 412/576 (71,53%). Duyệt 11,81% vượt mức mong muốn 5–10%. Nhóm ảnh bàn A551–A576 có 17 Đạt và 9 Duyệt. Vẫn thiếu 7 ảnh Đạt để chạm 24/26. Không tự đổi trần hoặc nâng ảnh lỗi.

## Mốc đối chiếu và giới hạn

PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · [Kế hoạch](PLAN-V2.md) · [Setup](SETUP.md). G0/G1 tại 3c35458, cây sạch nhánh overnight. Chủ yêu cầu chạy trọn album, chụp bằng chứng. Ngoại lệ D004/D005/D011 chỉ dùng Qt offscreen cách ly. Chỉ ghi vào build và tài liệu này cùng EVIDENCE-LOG. Không chạm phiên, dữ liệu người dùng, cài đặt thật hoặc cài lại. PID OTIS cũ 22040 nhàn rỗi, CPU 0% và không tăng I/O trong 6 giây trước lượt. Khoảng 8,09 GiB RAM khả dụng.

- EXE đã cài trên máy trùng SHA-256 với EXE trong ZIP phát hành ngày 09/12, `c582984e5089284ecbfb3d93e219b3507f8d049145c77e99b0f4627587096b8b`. Cả 194 mô-đun OTIS có mã trong PYZ khớp mã biên dịch từ Git 13a5530. 5c5d8a3 sau đó chỉ thêm mẫu Inno Setup. 12 tệp model và dữ liệu đi kèm trùng hash giữa ZIP và bộ hiện tại.
- EXE mới 100cede có 204 mô-đun OTIS có mã, khớp 204/204. Mỗi bản còn một mục namespace không chứa mã. 69 tệp trong src thay đổi từ 13a5530. Runner dùng EXE DEV có cùng SHA-256 với EXE giải nén từ Setup, `6ab89111d77635c3e11f64e6594a5b56efc7e7d1151732be3c332cf9ff323f0d`. Chạy thật một lượt mới trên 576 ARW. Không chạy lại EXE 09/12, không suy ra tốc độ tăng so với 09/12.
- **A1 và PO đều là ngày 27/12**. A1 là mốc trước các sửa trong đêm, PO là lượt xác nhận trước khi đóng gói. So với PO không có sai khác trên 21 trường của từng ảnh, gồm nhóm, lý do, neo, vai trò bàn, quan hệ loạt và can thiệp thủ công. So A1 có 62 ảnh đổi nhóm, khớp [bảng đối chiếu đã lọc]([private-table-removed]).

## Thay đổi có tác động đến người dùng

| Mảng | Khác ngày 09/12 | Kiểm tra lần này |
|---|---|---|
| Mắt và độ nét | Chuyển trường hợp khó phân biệt nheo mắt, cúi đầu hoặc lệch vùng nét sang Duyệt khi đủ điều kiện, kể cả lỗi kết hợp | 56 Bỏ của A1 sang Duyệt. A293 và A471 có mắt khép, A306 có cả mắt và mờ. A160 và A163 vẫn Bỏ do mờ. A263 vẫn đánh dấu nhầm vùng mặt trên ảnh hoa, nay vào Duyệt |
| Khoảnh khắc, bàn | Giữ khác biệt tay và tư thế, cân lại suất của loạt chưa có đại diện, chỉ bù ảnh bàn khi có bằng chứng | A084 và A518 từ Dự phòng lên Đạt, mỗi loạt A083–105 và A516–523 từ 0 lên 1 Đạt. A572 từ Duyệt lên Đạt. A140, A238, A430 sang Dự phòng để giữ 172 suất. A565 và A569 vẫn Duyệt |
| Số lượng và Gu | Bổ sung khoảng tỷ lệ, dùng lại số đo khi xem trước, lưu cấu hình riêng của từng Gu, giữ thiết lập cũ | Gu OTIS Ít duyệt 25–30% cho 144–172 suất. Chuyển Thận trọng báo chờ, quay lại Ít duyệt hết báo. 11 ca lưu và khôi phục Gu đạt |
| Lưới và lịch sử | Đếm Dự phòng riêng với Bỏ, thao tác nhóm theo vùng chọn, hoàn tác mặt nạ lọc | Mở lại đúng phiên. So ID hiển thị của cả bốn nhóm trước và sau. Bật tắt hai bộ lọc giao nhau về mắt và hướng mặt, đặt lại, 6 điểm kiểm tra đạt. Mở chi tiết 4 ảnh OK |
| RAW và Boost | Khung phân tích RAW phiên bản 4, gom ghi, điều chỉnh tải, dùng lại kết quả, tối ưu DINO và SFace | 576 ảnh phân tích mới, 576 xác minh, 0 lỗi. Kế hoạch thực tế có cả 8 và 6 luồng xử lý. Không dùng lượt này làm A/B tốc độ |
| Nhật ký và lưu trữ | Nhật ký tiếng Việt, đồng bộ ghi, quản lý cache, tự xóa lịch sử lọc trên 30 ngày khi thoát bình thường | Đã tạo báo cáo tiếng Việt từ trace. Kiểm tra 7 ca lưu trữ trên dữ liệu thử gồm khóa tệp, hết hạn, bảo toàn dữ liệu học, rollback. Cần lưu ý chính sách 30 ngày trước khi dùng bản mới |
| Xuất ảnh | Xem trước nền, tên phạm vi có cả Bỏ và Dự phòng | 4 kiểm tra lập kế hoạch trên tệp giả, chưa chép hoặc di chuyển ảnh thật |

Dự phòng gồm 195 do giới hạn số lượng, 27 cùng khoảnh khắc và 18 cùng tư thế. Duyệt gồm 34 do mắt, 25 do mờ, 7 do ảnh bàn, 2 do rìa nhóm.

## Xem trước trên bản sao trong bộ nhớ của phiên mới

Dựng lại trạng thái trước bước giới hạn số lượng từ 411 marker. Từ chối sai thế hệ, đúng thế hệ dùng lại được. Không ghi đè kết quả phiên. Đây là kiểm tra riêng bước Fit, không đo toàn bộ thao tác lọc lại TEST1.

| Mục tiêu | Cho phép cả loạt vào Dự phòng | Đạt | Dự phòng | Duyệt | Bỏ |
|---|---|---:|---:|---:|---:|
| 25% (144) | Tắt | 212 | 199 | 69 | 96 |
| 160 | Tắt | 212 | 199 | 69 | 96 |
| 25% (144) | Bật | 144 | 267 | 69 | 96 |
| 160 | Bật | 160 | 251 | 69 | 96 |
| Quay về 25–30% | Mặc định | 172 | 240 | 68 | 96 |

Khi tắt, bước Fit giữ ảnh cuối của từng loạt, vượt lần lượt 68 và 52. Khi bật, đạt đúng mục tiêu bằng cách chuyển cả ảnh cuối của 68 hoặc 52 loạt sang Dự phòng. Cả bốn cách đều giữ đúng 96 ID Bỏ. Có một ảnh bàn A572 quay lại Duyệt vì điều kiện bù suất chỉ áp dụng trong chế độ khoảng. Khôi phục khoảng cho sai khác 0/576.

## Biên nhận

- `build/v11.1-runs/overnight-576-setup-raw-100cede/report-final.json` SHA-256 `14aa27b85cdc299b291014770a2f27fba3f20574a18161755dcb9dab7c2f6fa9`. Catalog [private-id], trace [private-id], 35.672 dòng JSON hợp lệ, 576 quyết định, 576 snapshot. 33/33 bước, đóng sạch, PID 4228 exit 0 trong 569,047 giây gồm cả mở lại và chụp. Danh sách tên, kích thước và mtime 576 ảnh giữ nguyên.
- `build/overnight-20261227/supervisor-setup-raw-100cede/` có checkpoint, payloads.json, 576.csv, Nhat-ky-576.log, fit2/stdout.log và focused3.xml. Hai lần thu thập pytest thiếu đường dẫn fixture, tìm đúng tests/integration rồi chạy 92/92 đạt trong 7,58 giây. Sửa kiểm tra Fit ban đầu vì giả định mọi thay đổi đều qua Dự phòng bỏ sót A572. Không sửa mã sản phẩm để vượt test.
- 9 ảnh chụp chính từ EXE. 13 ảnh bổ sung trong screens từ hộp thoại Qt mã nguồn tương ứng, dùng dữ liệu thử riêng cho cài đặt và snapshot của chính lượt này cho ảnh chi tiết. Không đẩy ảnh, tên tệp RAW, log cá nhân hoặc DB vào Git.
- TARGETED_CHECKS_PASS · RAW_576_PASS · GUI_PENDING_OWNER. Chưa chứng minh toàn bộ chức năng cũ, chất lượng thẩm mỹ, nâng cấp trên máy khác, lọc lại phiên thật hoặc tốc độ so với 09/12. Muse phụ trách Drive. Chủ yêu cầu gửi link trực tiếp ngay khi tải thành công và xác minh đúng tệp.
