# OTIS Studio · Quyết định do chủ dự án khóa ngày 29/12/2026

## Ngoại lệ đã khóa ngày 29/12/2026 · Q69 của QC lần 1

Đọc [QC01–QC13](../2026-12-29-otis-studio-qc1/02-OWNER.md) cùng ST01–ST08. Áp dụng cùng quyền bảo vệ. Chủ dự án duyệt các thay đổi dưới đây cho Studio và bản kế thừa. Giữ lịch sử bên dưới và mọi điều kiện ngoài ngoại lệ.

- ST01–02 · Chiều rộng tự động → thêm kéo và ghi nhớ. Vùng queue trong layout → popup được che ảnh tạm thời. Mở khi rảnh trong queue → yêu cầu riêng ở footer, chỉ cho hủy trước khi nạp (Q68A). Giữ phục hồi và ưu tiên lọc.
- ST03–05 · Icon 14 → 20px, tích cố định → chỉ hover, nhãn trùng → tag nguyên nhân bo góc. Thứ tự liên quan → tăng tự nhiên ở lớp hiển thị. Cho tắt biến thể hợp lệ trong Tất cả. Tải thuần hiển thị không khóa hai nút QC06–07. Giữ ID, kiểm tra COPY và quyết định tay.
- ST07 · Bỏ Xem ảnh ví dụ và Đóng ở footer. Hai cách lưu → Lưu gu đặt mặc định, tách khỏi Áp dụng. ST06 và ST08 giữ nguyên.

Chủ dự án yêu cầu giữ checklist từ 19 commit `a8e29a3..3353743` cho Studio và mọi phiên bản kế thừa. Mốc mã là `3353743`. Việc khóa hôm nay không xác nhận từng chi tiết đã được duyệt trước đây hoặc GUI đã đạt nghiệm thu.

## Quyền thay đổi

Chỉ yêu cầu rõ ràng của chủ dự án mới cho phép đổi, bỏ hoặc nới lỏng từng quyết định và cả quy tắc bảo vệ này. AI, người rà soát, mẫu thiết kế, kế hoạch cũ, kết quả test hoặc yêu cầu chung như “làm đẹp” không cấp quyền đó. Không sửa tài liệu để hợp thức hóa thay đổi trái phép.

Trước khi sửa, ghi ID liên quan vào kế hoạch và rà cả tác động gián tiếp qua style, tài nguyên, thành phần chung, tích hợp và quay lui. Khi có xung đột hoặc chưa rõ, giữ nguyên phần liên quan và hỏi chủ dự án. Khi được yêu cầu đổi, ghi ngày, yêu cầu, ID, giá trị cũ và mới, phạm vi, cách giữ tương thích tại đây. Giữ lịch sử, cập nhật SPEC, checkpoint và kiểm tra tương ứng. Không tự áp Studio cho phiên bản cũ.

## Cập nhật do chủ dự án duyệt ngày 29/12/2026

[Q1–Q39](../2026-12-29-studio-v9-review/01-DESIGN.md) có ưu tiên cho Studio kế thừa. Giữ nội dung cũ bên dưới làm mốc 3353743. Chỉ thay phần đã duyệt. Khi quay lui phải bảo toàn các quyết định mới.

- ST01, ST03–04 · Thay dải nằm trên ảnh bằng dải 28px dưới ảnh, khe 8px. Giữ Inter 13px, tên không đuôi, viền vàng 2px và tích, bỏ đường đáy. Đổi bốn icon Lucide kết quả sang SVG custom vòng tròn và màu Q3–4. Không phủ tối ảnh Bỏ trong lưới. Q37A giữ chiều rộng theo tỷ lệ, thay đề xuất ô đều. Không đổi ID, decoder hoặc dữ liệu gốc.
- ST01–02, ST05 · Đích các nhóm sau gồm sidebar có thể thu và nhớ lựa chọn, queue có vùng riêng giữ ảnh neo, ưu tiên Đạt → Cần duyệt → Bỏ chỉ sau lượt phân tích mới. Giữ Tất cả và hành vi chọn ẩn v9. Xem checkpoint để phân biệt đã duyệt và đã triển khai.

### ST01 · Nhận diện và bố cục · f4b67fa, 19b072e

- Giữ logo Studio, nền tối trung tính, vàng champagne, Inter trên gallery và phong cách thống nhất cho cửa sổ, menu, nút, công tắc.
- Nguồn ảnh bên trái, thao tác phía trên, ưu tiên vùng ảnh trung tâm, thanh dưới cố định, thông báo gọn theo nội dung. Xem lớn do người dùng mở riêng. Không hiện kết quả khi V3 đang phân tích.
- Bảo toàn mọi thao tác, thuật toán, model, ngưỡng, thông số, chế độ, điều kiện khóa, dữ liệu và lựa chọn tay khi chỉnh GUI.

### ST02 · Hàng đợi · a7e75e0, 2efd614, 95d1f43, dbe4da9

- Khi có việc mặc định chỉ hiện thanh tiến trình cùng nền footer, không viền. Phần trăm nguyên, tooltip đếm số việc kết thúc trên tổng số gồm cả lỗi và hủy. Xóa thư mục cập nhật số lượng ngay.
- Bấm thanh hoặc dùng Enter/Space mở bảng nổi gọn phía trên. Bấm lại hoặc Thu gọn để đóng mà không hủy. Tách nút hủy từng việc. Giữ yêu cầu không che lưới, không gây nhảy bố cục.
- Dừng luồng đơn trực tiếp. Hủy việc đang chạy trong hàng đợi cần xác nhận. Lỗi một thư mục không chặn việc kế. Giữ tiến độ, thông báo, lịch sử từng thư mục, phục hồi gián đoạn và Mở khi rảnh.

### ST03 · Card compact · 5566f28, abe623b, a405c7e, 19b072e

Giữ bố cục card và nút gọn theo mốc mã. Dải đen bán trong suốt trong đáy ảnh. Tên căn trái Inter 13px, ẩn đuôi, cắt cuối bằng dấu … khi thiếu chỗ. Icon kết quả căn phải ở mọi tab kể cả Tất cả. Chỉ rút gọn hiển thị compact, giữ định danh riêng cho RAW và JPG cùng tên.

### ST04 · Chọn ảnh và kết quả · 8d5cc59, 3353743

- Compact giữ cả viền vàng 2px #EFD3A1 và đường vàng mảnh dưới ảnh. Tên ảnh chọn vàng, đậm hơn, nút chọn tròn có dấu tích. Focus bàn phím riêng. Giữ biến thể tương phản cao.
- Giữ bốn SVG Lucide, hình dạng Dự phòng và giấy phép. Màu mặc định Giữ #8CD9B2, Cần duyệt #EAC589, Bỏ #F09D9D, Dự phòng #A8C7FF. Chọn ảnh không làm mất icon hoặc đổi kết quả.

### ST05 · Duyệt và COPY · 9ebb04f, c4e68c2, a4c7860

- Giữ tab Tất cả và thao tác hàng loạt trong compact, menu chuột phải Studio, điều khiển Xem lớn, so sánh và duyệt nhóm. Bảo toàn Giữ/Bỏ, hoàn tác và làm lại. Kéo chọn không kích hoạt quyết định. Phím tắt không chiếm phím nhập. Tắt biến thể chỉ trong vùng chọn.
- Phân biệt tập hiển thị, quyết định đã lưu và tập đủ điều kiện COPY theo ID. Xem chỉ đổi hiển thị. Bỏ tích ẩn ảnh khớp và loại khỏi COPY theo phạm vi chọn, khoảng hoặc toàn bộ. Giữ giải thích tác động và bảo vệ quyết định tay.

### ST06 · Cài đặt chung · f4b67fa

Xác thực ảnh dưới Boost tốc độ lọc ảnh, có cảnh báo khi tắt. Chọn thư mục và Về mặc định cạnh đường dẫn xuất. Nhật ký và Quản lý bộ nhớ là hai lệnh riêng. Giữ giao diện Studio của Quản lý bộ nhớ. Hủy, Esc hoặc × bỏ bản nháp.

### ST07 · Cài đặt lọc và Gu · ebb8876

Workflow 3 dùng hai tab chung bản nháp, cuộn riêng, chọn Gu và chế độ ở trên. Giữ quy tắc hiện, ẩn, khóa trường và khóa Gu cũ. Giữ Xem ảnh ví dụ, Thử trên phiên đang xem, Hủy không đổi kết quả, kiểm tra lại trước khi Áp dụng. Phân biệt các cách lưu với áp dụng cho phiên.

### ST08 · Bảo toàn kỹ thuật · 2f8a007, ec0d89a, 343034f

Giữ xử lý an toàn khi catalog lỗi lúc phục hồi hoặc làm mới Gu, kiểm tra fallback RAW quá lớn và chú thích so sánh, nhận diện ổn định model khuôn mặt đã ghim qua lần khởi động lại hàng đợi.

## Nghiệm thu còn mở · GUI_PENDING_OWNER

Chủ dự án kiểm tra nhận diện, font, mật độ card, tên trùng RAW/JPG, hai dấu chọn vàng, bốn icon, footer và khả năng bảng nổi che lưới. Kiểm tra chọn nhiều, Tất cả, thao tác hàng loạt, COPY theo ID, cài đặt, Gu, lịch sử và phục hồi hàng đợi. Kiểm tra DPI 100%, 125%, 150% và độ mượt khi rê, cuộn. Báo sai lệch, giữ quyết định đến khi chủ dự án chỉ đạo.
