# Bước 1 · Hợp đồng thiết kế Studio

## Vòng 1 · chủ dự án duyệt cả 7 ngày 29/12/2026

Ưu tiên hơn đề xuất cũ bên dưới. ST01–ST08 là mốc sản phẩm. Chỉ triển khai từng thay đổi sau khi chủ dự án duyệt demo nhóm tương ứng.

1. Chuẩn thị giác là preview-custom.html của otis-ui-redesign. Loại nền sáng, xanh navy và animation web của MASTER.md, tokens.json, tokens.css và preview.html.
2. Giữ logo Studio hiện tại trong đợt rà. Tách thiết kế logo mới thành việc riêng.
3. Demo dùng trọn bảng custom. Canvas #1E1E1E, surface #252525, raised #303030, chữ #F0F0F0, phụ #9CA0A8, phân cách #444444, vàng #D6B477, accent #3D8DCC, chữ filter #E5E6EA, nền tiến trình #343840, dải tên rgba(12,14,18,0.9), nút bỏ #5B2B35 với chữ #FFD4D4.
4. Từ Lucide hiện hành sang bốn SVG custom cho mọi vị trí kết quả trong demo. Vòng tròn chứa tích #82C7A2, chấm than #D4B36F, dấu nhân #D98282, bookmark #86AEDA. Giữ Lucide cho chức năng khác. Không dùng ký tự thay SVG.
5. Hover nút 100–150ms, popup và dialog tối đa 150ms. Chọn, Giữ, Bỏ và Undo tức thì. Không animation cuộn gallery, zoom hover hoặc hiệu ứng trang trí khi tải ảnh.
6. Bước 4 so A tên trong ảnh và B dải riêng dưới ảnh. Cùng ảnh, chiều rộng card, bảng màu và SVG mới. Chưa chọn A hoặc B.
7. Áp dụng định hướng toàn ứng dụng gồm cài đặt, Gu, lịch sử, so sánh, ghép, xem lớn, queue, toast và dialog phụ. Duyệt từng nhóm riêng. Không nới quyền sửa logic.

## Vòng 2 · chủ dự án duyệt Q8–Q15 ngày 29/12/2026

8. Inter, dự phòng Segoe UI, giữ dấu Việt. Cỡ px logic / weight lần lượt tiêu đề dialog 20/600, tiêu đề nhóm 16/600, nội dung 14/400, nút và tab/filter 13/500, tên ảnh 13/400 hoặc 13/600 khi chọn, tooltip và chữ phụ 12/400. Kiểm 100%, 125%, 150%.
9. Compact, ưu tiên ảnh. Khe nhỏ 2, icon 4, nút 8, nhóm nhỏ 12, khu vực 16, đệm dialog 20, nhóm lớn 24. Nút thường cao 32, chính 36. Không thêm dashboard hay khoảng trống trang trí.
10. Card, nút, filter, input, toast bo 8, tooltip và nút nổi bo 6, dialog bo 12. Viền 1, riêng card chọn 2 và nút nổi tùy trạng thái. Progress tròn hai đầu, footer vuông, cả hai không viền. Chỉ dùng bóng cho dialog, popup, menu và lớp nổi cần phân tách.
11. Mặc định viền xám nhẹ, hover sáng hơn và lộ thao tác. Focus bàn phím xanh độc lập với viền chọn vàng. Disabled giảm nổi bật và bỏ hover. Loading giữ kích thước, error có icon và mô tả, empty có hướng dẫn. Không dịch, đổi kích thước hoặc độ sáng ảnh.
12. Demo chọn vẽ viền vàng 2 vào trong, bỏ đường đáy, chữ đậm, giữ nút tích và icon kết quả. Đối chứng Studio giữ cả hai dấu. A/B chỉ khác vị trí dải tên.
13. Footer cố định liền nền không khung. Mặc định chỉ thanh champagne cao 6 khi có việc. Hover xem chi tiết, click mở và click lại thu danh sách. Không che ảnh hoặc nhảy bố cục. Giữ hành vi queue v9.
14. Không phủ màu, đổi sáng, zoom hover, blur, dịch ảnh, cắt mất nội dung so với v9 hoặc đổi pipeline thumbnail. Tránh che mặt nếu có thể.
15. Popup cho menu và lọc nhanh. Dialog theo nội dung cho xác nhận, thông báo, thiết lập đơn giản. Dialog resize cho Gu, bộ nhớ, lịch sử. Workspace lớn cho xem lớn, so sánh, nhóm, ghép. Không ép dialog nhỏ toàn màn hình, không xuyên click, trả focus, giữ chọn và cuộn. Giữ Esc, Enter và modality v9. Khác biệt hành vi cần duyệt riêng.

### Thông số thử nghiệm bổ sung, không ghi đè Q8–Q15

- Inter, dự phòng Segoe UI. Tên 13px ở cả A/B để cô lập vị trí. Icon 14, hàng tên 36, đệm ngang 10. Không cố định chiều rộng card theo mẫu.
- Khoảng cách 2/4/8/12/16/24/32, ngoại lệ theo mẫu. Card và filter bo 8, nút nổi 6, dialog bo 12, đệm 20, bóng đen 28% lệch xuống 8, blur 24. Đơn vị logic Qt. Không áp bóng lên ảnh.
- Chọn bằng viền vàng 2px vẽ vào trong, không thêm đường đáy trong mẫu thử. Focus xanh riêng trên nền tối ổn định. Không phủ màu, không đổi hình học. So với Studio giữ cả hai dấu chọn.
- Footer giữ ST02, cùng nền, không khung, mặc định chỉ thanh cao 6. Vị trí và hành vi queue kiểm theo v9.
- Mục tiêu chữ 4.5:1, dấu hiệu thiết yếu 3:1. Trên nền phẳng #303030, #444444 đạt 1.36:1 nên chỉ phân cách trang trí. #3D8DCC đạt 3.70:1 nên dùng cho nét focus, tránh chữ nhỏ. Chưa kiểm render thật.

## Đã chốt ngày 29/12/2026

Giữ nguyên cả bất tiện của v9 để đối chiếu trước, cải thiện sau. Ghi nguyên thao tác, số lần bấm, vị trí, trạng thái, phạm vi và kết quả v9. Không sửa v9 hoặc tự hoàn tác Studio để tạo đối chứng. Nếu Studio đã cải thiện một bất tiện, ghi riêng hai hành vi và chờ quyết định sau đối chiếu. Không dùng lý do dễ dùng hoặc đẹp hơn để bỏ qua sai khác. Ưu tiên bảo toàn v9 khi lập đối chứng, sau đó đánh giá khả năng dùng, cuối cùng hình thức. Nếu ST01–ST08 xung đột, giữ hai mốc và trình chủ dự án.

## Đã khóa theo [ST01–ST08](../2026-12-29-otis-v9-ui-studio/03-OWNER-DECISIONS.md)

Inter cho gallery, tên compact 13px thường, chọn đậm hơn. Giữ nền tối, champagne, SVG Lucide. Giữ #8CD9B2, Cần duyệt #EAC589, Bỏ #F09D9D, Dự phòng #A8C7FF. Chọn compact viền 2px #EFD3A1 và đường vàng dưới, focus riêng. Không dùng token panel để đổi hình card đã khóa. Không đổi high contrast hoặc màu ảnh.

## Lịch sử · đề xuất trước vòng 1, không dùng làm chuẩn

Kế thừa [hệ thiết kế cũ](../2026-12-29-otis-v9-ui-studio/02-DESIGN-SYSTEM.md) ở chỗ tương thích. Chưa xác nhận mọi widget hiện dùng các giá trị này. Chỉ đo sai khác sau khi có demo và rà source.

|Thuộc tính|Giá trị đề xuất|
|---|---|
|Chữ ngoài gallery|Inter, dự phòng Segoe UI khi thiếu glyph. Phụ 9.5pt, nhãn 10pt, nội dung 10.5pt, nhóm 12pt demi, tiêu đề 16pt demi. Đo dấu tiếng Việt và chuỗi dài.|
|Nền|Canvas #101113, sidebar #17181B, panel #202126, ô nhập #27292F.|
|Chữ|Chính #F4F3F1, phụ #D9DCE2, gợi ý #AEB3BE, disabled #9FA5AF.|
|Nút chính|Thường #EAC589, hover #F5D6A6, nhấn #D7AE73, chữ #251C10. Disabled không hover.|
|Spacing|4/8/12/16/24/32 đơn vị logic Qt. Hàng 8, nhóm 16, lề dialog 24.|
|Radius|Chip 6, input và nút 10, panel 18. Card theo ST03.|
|Border|Trang trí 1px #33353B, phân vùng #454850, điều khiển #858B98. Focus 2px #9ACBFF trên nền tối, nét trong tối trên nút vàng. Footer queue không viền.|
|Shadow|Không thêm bóng tùy chỉnh. Giữ bóng hệ thống của cửa sổ nổi.|
|Animation|Không thêm chuyển động trang trí, chuyển trạng thái tức thì. Giữ chỉ báo tiến trình v9, không thay nhịp worker.|

Kiểm tra tương phản trên render thật, mục tiêu 4.5:1 cho chữ thường và 3:1 cho dấu hiệu điều khiển thiết yếu. Không tự đổi màu đã khóa nếu thiếu tương phản. UI UX Pro Max gợi ý chuyển động, chỉ tiếp thu kiểm tra bàn phím, focus, tương phản và giảm chuyển động. Không áp theme tự động.

## Điều kiện chuyển bước

Đã khóa Q1–Q15 và cập nhật [checkpoint](README.md). Duyệt token không thay cho duyệt bố cục bước 4.

## Rà phương án B · 29/12/2026 · ghi nhận trước vòng 1

Rà toàn bộ ST01–ST08, giữ nguyên đến khi chủ dự án duyệt từng thay đổi qua demo. Đối chiếu bộ otis-ui-redesign do chủ dự án cung cấp. Không nhập logo mẫu. MASTER.md, tokens.json, tokens.css và preview.html dùng nền sáng #F8FAFC. Đề xuất chỉ dùng preview-custom.html làm chuẩn thị giác tối. Không nạp trực tiếp token sáng hoặc dùng quy tắc trang web để ghi đè ST.

|Phạm vi|Mẫu tối và vấn đề cần duyệt|
|---|---|
|ST01|Inter, nền #1E1E1E, mặt #252525, nổi #303030, chữ #F0F0F0, phụ #9CA0A8, phân cách #444444, vàng #D6B477. Giữ logo Studio hiện tại trong đối chứng.|
|ST03–04|Card radius 8, viền 1, chọn 2, tên 12px, dải tên 36 bên dưới ảnh, icon 14. Đối chiếu với tên 13px trong ảnh và đường vàng dưới đã khóa. Không thay đổi kích thước khi chọn. Mẫu 220×145 là ví dụ vùng ảnh.|
|ST04–05|SVG vòng tròn chứa tích #82C7A2, chấm than #D4B36F, dấu nhân #D98282, bookmark #86AEDA. Đề xuất cùng hình ở bộ lọc và card thay ký tự rời. Không đổi ý nghĩa kết quả hoặc phạm vi COPY.|
|ST02|Đề xuất lấy vạch tiến trình cao 6 và màu vàng, giữ footer liền nền không viền. Mẫu có viền trên, nền riêng và số đếm thường trực.|
|ST06–07|Dialog radius 12, padding 20, bóng đen 28% lệch xuống 8, blur 24. Đề xuất theo nội dung, giới hạn theo màn hình, giữ đường cuộn và thao tác bàn phím.|
|ST08|Không có căn cứ thay kỹ thuật từ mẫu tĩnh.|

Bổ sung khi chốt demo các cặp trạng thái chọn + focus, chọn + Duyệt, hover + disabled, loading + hủy và lỗi + thử lại nếu v9 hỗ trợ. Phân biệt bằng hình và vị trí. Viền phân cách không làm dấu focus duy nhất. Không áp chuyển động khi cuộn gallery. Đo kích thước theo đơn vị logic Qt tại ba DPI. Đánh giá tên dài, dấu Việt, ảnh sáng/tối, không nhảy lưới hoặc xuyên click. Các đề xuất này chưa được duyệt.

## Vòng 3 · Q16–Q19 được duyệt

Chọn B, tên nằm dưới ảnh trong dải riêng. So 28 và 36px trước khi khóa chiều cao. Chọn bằng viền vàng 2px vào trong, tên vàng đậm, dấu tích và icon kết quả, bỏ đường vàng phụ. Demo desktop 1920×1080 gồm ảnh ngang/dọc, sidebar, toolbar, filter, footer và queue. Đây là đích thiết kế cho ST03–04, giữ nguyên đối chứng 3353743 và chưa sửa sản phẩm.

## Vòng 4 · Q20–Q24 được duyệt

Dải tên 28px, khe lưới 8px. Card đồng nhất, căn giữa, giữ tỷ lệ và nền tối phần dư với điều kiện bảo toàn v9. Thu sidebar chỉ thử trong demo, chưa duyệt chức năng sản phẩm. Dùng ảnh cưới minh họa tổng hợp. Bản desktop 12px trước đây chỉ là đối chứng.

## Vòng 5 · Q25–Q28 được duyệt

- Cho phép thu/mở sidebar, mặc định mở lần đầu. Ghi nhớ trạng thái sidebar và kích thước thumbnail theo tùy chọn giao diện, tách khỏi catalog và kết quả lọc. Đây là ngoại lệ có chủ đích đối với việc giữ nguyên hành vi v9. Áp dụng cho ST01 và ST03, không thay logic chọn, phím, lọc hay lưu quyết định. Bước 5 phải xác định điểm đọc/ghi tùy chọn, mặc định khi chưa có giá trị và giới hạn kích thước cũ.
- Giữ nền tối hai bên ảnh dọc, căn giữa, không kéo giãn, không blur. Giữ định hướng đã chốt khi so tên, menu, phạm vi và trạng thái với workflow 3 của v9.
- Demo lưu hai tùy chọn bằng localStorage riêng nếu trình xem cho phép. Đây không phải cơ chế lưu của Qt. Không dùng trạng thái demo làm bằng chứng sản phẩm.

## Vòng 6 · Q29–Q33 đã duyệt

- Q29 giữ tab Tất cả của Studio, Giữ/Bỏ hàng loạt qua menu trong tab này.
- Q30B khi lọc xong ưu tiên Đạt → Cần duyệt → Bỏ theo v9. Không tự mở Tất cả trong luồng thông thường. Nếu chỉ có Dự phòng hoặc rỗng, giữ hành vi v9 để xác minh bước 5.
- Q31 vượt ngưỡng kéo thì hủy thao tác nút dù quay về vị trí ban đầu.
- Q32 dành sẵn chiều cao hàng thao tác, chỉ hiện Giữ lại, Bỏ, Bỏ chọn khi có lựa chọn. Lưới không chuyển vị trí.
- Q33C chưa chốt cách xử lý lựa chọn ẩn. Đối chiếu B12 ở bước 5 trước mọi cải thiện. Không suy ra quy tắc sản phẩm từ mô hình HTML.
Vòng 7 · Q34–36. Chủ dự án duyệt bố cục gallery và phong cách dialog để đối chiếu. Bảo toàn nội dung, trường, nút và hành vi v9. Dùng KEEP, RESTORE, REDESIGN, PROTECT, OWNER_DECISION. Không suy ra GUI đã nghiệm thu.

## Vòng 8 · Q37A, Q38, Q39

Giữ Justified Gallery, chiều rộng theo tỷ lệ và chiều cao chung từng hàng. Thay điều kiện ô đều của Q22, còn giữ căn giữa, nền tối, không crop. Chỉ ưu tiên Đạt → Cần duyệt → Bỏ khi hoàn tất phân tích mới, không ép lại tab do tương tác. Queue mở trong vùng riêng trên footer, không đè ảnh, giữ ảnh neo. HTML cũ minh họa màu và caption, không còn là chuẩn chia cột.
