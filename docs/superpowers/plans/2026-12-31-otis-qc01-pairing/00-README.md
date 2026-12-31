# QC-01 · Ghép JPG/RAW theo danh tính vật lý

## Mục tiêu

Ngăn ghép chéo JPG/RAW và ngăn cảnh báo thời gian sai khi JPEG chỉ còn thời gian chỉnh sửa. Thư mục nguồn và tên tệp được coi là ổn định theo quyết định của chủ dự án.

## Baseline và ca lỗi

- Baseline hiện tại ghép theo thư mục tương đối và stem, nhưng dùng mtime hoặc nhãn EXIF không phân biệt thời gian chụp gốc để báo `PAIR_TIME_CONFLICT`.
- Fixture QC-01 ghi nhận 3/3 cặp đúng bị cảnh báo sai khi JPEG chỉ còn `DateTime` (IFD0, tag 306), và 6/6 tổ hợp chéo có thể bị xem là ứng viên khi chỉ dựa vào tên.
- `inspect_raw_capture` có median 0,336 ms trên cache nóng. Đây là chi phí đọc header, chưa phải bằng chứng cần đọc RAW cho mọi cặp.

## Cách sửa

1. Giữ danh tính ghép là đường dẫn tương đối chuẩn hóa gồm thư mục và stem. Không suy luận từ basename đơn lẻ.
2. Không coi tag `DateTime` chỉnh sửa của JPEG là thời gian chụp gốc. JPEG chỉ được xem là có mốc tin cậy khi có `DateTimeOriginal` và offset hợp lệ.
3. Chỉ chặn ghép tự động khi cả hai phía có mốc chụp gốc UTC tin cậy và lệch quá 300 giây. Ca này ghi `PAIR_CONFIRMATION_REQUIRED` và tách family để người dùng xác nhận.
4. Khi thiếu bằng chứng thời gian, ghép theo danh tính đường dẫn ổn định, không dựng xung đột từ mtime.

## Tiêu chí nghiệm thu

- Cặp cùng thư mục tương đối và stem, JPEG chỉ có thời gian chỉnh sửa, không còn `PAIR_TIME_CONFLICT` và vẫn ghép đúng.
- Hai mốc `DateTimeOriginal` + offset UTC lệch quá 300 giây không được ghép tự động.
- Mốc UTC gần nhau được ghép bình thường.
- Tag `DateTime` không được nâng `timestamp_confidence` lên `EXIF`.
- Không đọc header RAW ở bước scan thường chỉ để giải quyết mtime yếu. Đọc header sâu chỉ là bước xác minh riêng khi có bằng chứng đáng tin hoặc ca mơ hồ.

