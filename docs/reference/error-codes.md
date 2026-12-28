# Tra cứu một số mã nội bộ

| Mã | Tình huống | Cách xử lý |
|---|---|---|
| INVALID_SETTING | Giá trị cấu hình không hợp lệ | Kiểm tra loại và miền giá trị qua giao diện |
| QUEUE_FOLDER_RESERVED | Không nhận được thư mục khả dụng | Kiểm tra thư mục trùng hoặc đang dùng |
| QUEUE_STALE_ACTION | Trạng thái thẻ đổi trong lúc thao tác | Xem lại thẻ trước khi thử lại |
| QUEUE_INCOMPATIBLE_SNAPSHOT | Snapshot không còn phù hợp với kiểm tra hiện tại | Không ép tiếp tục hoặc sửa DB |
| RAW_DECODE_FAILED | Không tạo được bản xem trước theo yêu cầu | Kiểm tra khả năng đọc và cấu hình giải mã |

Các mã là đầu mối để tra cứu, giao diện có thể hiển thị câu tiếng Việt. Xem [kho hàng đợi](../../src/otis_culling/storage/folder_queue.py), [snapshot](../../src/otis_culling/workflows/folder_queue.py) và [decoder](../../src/otis_culling/sources/raw_decoder.py).
