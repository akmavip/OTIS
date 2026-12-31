# 04 · Model, Gu và thuật toán

**Cập nhật 31/12** — Ít duyệt với bộ chọn V10 áp dụng hạn mức sau khi xét ngữ cảnh và trước ngân sách giữ ảnh. Giới hạn tự động là 5–10% số ảnh hợp lệ, mặc định 8%, làm tròn lên, tối đa 80. Không lấy thêm ảnh để đủ tỷ lệ. Nghi ngờ nhẹ vượt hạn mức chuyển về Đạt kèm lý do và có thể vào Dự phòng. Nguồn ghép, quyết định tay và lỗi đã xác nhận cần bảo vệ vẫn có ưu tiên. Mở lịch sử không tự tính lại.

Khi Thử hoặc Lọc lại cần đối chiếu một ảnh chưa có trong kho V10, chỉ dùng bản phân tích chuẩn từ khung 1600 px đúng khóa sau khi kiểm tra nguồn và phép đo. Không lấy ảnh hiển thị để thay thế. Lỗi toàn vẹn hoặc thiếu bằng chứng bắt buộc vẫn chặn công bố.

[Brief](../PROJECT_BRIEF.md) · [Trạng thái](../CURRENT_STATE.md) · [Mục lục](../docs/README.md) · [Bản lịch sử](history/04_MODELS_VA_THUAT_TOAN.md)

## Đọc một quyết định

Muốn giải thích vì sao một ảnh được chọn, bắt đầu tại [core.py](../src/otis_culling/core.py). Hàm `disposition` sử dụng `policy_disposition` khi có kết quả chính sách. Với dữ liệu cũ, nó có đường suy ra từ kết quả và trạng thái kỹ thuật. Không lấy riêng điểm mờ hoặc cờ ảnh trùng làm kết luận cuối.

1. Xác định đúng lượt và bản Gu đã chốt. [ProfileStore](../src/otis_culling/otis_profiles.py) quản lý lựa chọn, mặc định và snapshot. Các mã chế độ gồm `automatic`, `less_review`, `cautious`, `standard`. Kiểm tra phiên bản và lựa chọn thực tế trước khi suy ra chế độ hiển thị. Một thay đổi Gu mới không tự nâng cấp mọi phiên cũ.
2. Kiểm tra nguồn, tình trạng đọc ảnh, kết quả phép đo và lý do trong [decision_policy.py](../src/otis_culling/culling/decision_policy.py). Tách phép đo không khả dụng khỏi bằng chứng khẳng định ảnh lỗi. Ví dụ, chính sách có thể chuyển một trường hợp mắt hay độ nét chưa chắc chắn sang Xem lại tùy ngữ cảnh.
3. Xem quan hệ nhóm và ảnh đại diện trong [DuplicateService](../src/otis_culling/culling/groups.py), [scenes.py](../src/otis_culling/culling/scenes.py) và [delivery_context.py](../src/otis_culling/culling/delivery_context.py). Phân biệt trùng đã xác nhận, khoảnh khắc gần nhau và ảnh tương tự cần duyệt. Hai cặp gần nhau không tự động chứng minh cả ba ảnh trùng.
4. Đọc chính sách số lượng, lý do dự phòng, ảnh bảo vệ, lựa chọn tay và trạng thái sau hòa giải. `finalize_results` trong [folder_run.py](../src/otis_culling/workflows/folder_run.py) xử lý lại quan hệ sau lựa chọn tay trước khi lưu. Đối chiếu danh sách, chi tiết, lịch sử và kế hoạch COPY bằng cùng phạm vi.

## Số lượng và ảnh dự phòng

[Thiết lập](../src/otis_culling/domain/settings.py) kiểm tra cấu trúc theo phiên bản. [apply_keep_budget](../src/otis_culling/culling/keep_budget.py) có nhánh riêng cho chính sách cũ, v5 và nhóm v6–v9. V9 dùng mặc định `fit_mode="range"` khi tạo tùy chọn theo bộ mặc định V9. Không áp dụng quy tắc của một phiên bản cho mọi Gu.

Ở luồng có giới hạn số lượng, một ảnh có thể thành Dự phòng do dư cùng chuỗi, không nhất thiết vì chất lượng kém. Quy tắc khoảng có thể bổ sung một ảnh dư đủ điều kiện. Chế độ thận trọng có thể chuyển một số lý do sang Xem lại. Phải giữ lựa chọn tay và bảo vệ cặp ghép. Không dùng tỷ lệ Đạt làm thước đo duy nhất về độ chính xác.

## Tài nguyên và xuất xứ

| Thành phần | Nguồn kiểm tra |
|---|---|
| DINO, CLIP, YuNet, Blink, PCA | [pilot_assets.py](../src/otis_culling/models/pilot_assets.py) ghi tên tệp và hash chuẩn |
| Landmark và phân vùng | [variant_landmarks.py](../src/otis_culling/models/variant_landmarks.py), [face_parsing.py](../src/otis_culling/models/face_parsing.py) |
| Nhận diện phục vụ so sánh | [face_identity.py](../src/otis_culling/models/face_identity.py), [manifest.py](../src/otis_culling/models/manifest.py), [giấy phép SFace](../models/SFACE-LICENSE.txt) |
| Model đi kèm gói và model dùng chung | [package_windows.py](../tools/package_windows.py), [quy tắc tìm model](../src/otis_culling/models/installed.py) |

Danh sách tài nguyên của gói không chứng minh mọi model đã chạy trong một lượt. Để đánh giá hiệu năng, cần thông tin backend, cache, lỗi và thời gian của lượt tương ứng. Thay đổi model, tiền xử lý, tiêu chí ghép, ngưỡng hoặc mặc định phải có phạm vi được duyệt, quyết định tương thích cache và kiểm tra hồi quy. Không đưa vector nhận dạng, ảnh cắt hoặc mã nguồn ảnh thật vào Git.

## Tối ưu giữ nguyên kết quả · 31/12/2026

Bản đồ phân vùng khuôn mặt vẫn cần đủ sáu lớp và hữu hạn trên toàn khung. Từng điểm trong vùng đo được chuẩn hóa trên đúng sáu lớp. Đọc JPEG nhúng giữ nguyên hướng và dữ liệu đầu vào mô hình. Khi xử lý nhiều thumbnail trong bộ nhớ, nhận kết quả theo thứ tự ban đầu, giữ việc tra kho và đọc nguồn dự phòng trên luồng điều phối. Khi giảm về hạn mức, thứ hạng và số cảnh báo cố định trong lượt, số ảnh còn giữ của từng tư thế và chuỗi được cập nhật sau mỗi lần loại. [Đối chiếu](../docs/superpowers/plans/2026-12-31-otis-performance-phase2.md#results-for-unchanged-output--31122026).

### Dùng lại vùng ảnh RAW trong cùng lượt

Trong đường phân tích song song V10 ở chế độ `RAW_ONLY`, khi có ít nhất 3 GiB RAM khả dụng, worker có thể gửi kèm vùng RGB nén không mất dữ liệu từ ảnh xem trước đã kiểm tra. Chỉ giữ vùng cần cho SFace, tối đa 384 KiB pixel trước nén mỗi ảnh, loại vùng bao trọn khung. Ngân sách lưu tạm ước tính 96 MiB cho cả lượt. Không đưa các vùng này vào checkpoint, lịch sử, giao diện hay log. Giải phóng khi kết thúc hoặc hủy lượt.

SFace vẫn kiểm tra nguồn trước và sau khi đo. Chỉ dùng lại khi ID, khóa nguồn và tọa độ vùng khớp. Khi thiếu vùng hoặc không giải nén được, mở lại ảnh theo đường cũ. Giữ nguyên kích thước khung tham chiếu, ngưỡng, kiểm tra hình học và đường đọc dữ liệu cảm biến. Chỉ mục SQLite trên bảng tạm phục vụ xếp thứ tự truy cập và tính dung lượng, không thay đổi cách công bố dữ liệu.

### Phân vùng khuôn mặt trên GPU

Trong luồng phân tích song song, các worker dùng chung một phiên DirectML cho vùng mặt, tối đa tám yêu cầu chờ. Khi mở lần đầu, phiên bản có công tắc GPU chuyển tùy chọn chung cũ sang bật một lần. Lịch sử và các việc đã xếp hàng giữ cấu hình ban đầu. Khi người dùng tắt GPU, lượt mới dùng CPU và bỏ qua hiệu chuẩn GPU. Nếu phiên GPU không khởi động được, các worker dùng CPU. Khi suy luận GPU thất bại, worker thử lại cùng đầu vào bằng CPU và các yêu cầu sau chuyển sang CPU.

`PARSER_SUMMARY` đếm các lượt suy luận thành công trên vùng mặt. Số lượt CPU dự phòng nằm trong tổng CPU. Một ảnh có thể có nhiều lượt hoặc không cần đo. Hiệu chuẩn, mặt nạ toàn khung và các model khác nằm ngoài bộ đếm. VRAM là mức sử dụng bộ nhớ cục bộ của tiến trình DirectML do DXGI báo, lấy mẫu tối đa một lần mỗi giây khi xử lý. Thiếu số đo được ghi là `null`. Kết quả đối chiếu trên 576 RAW chỉ áp dụng cho cấu hình và máy đã đo.

### So khớp nền khi chốt kết quả V10

Khi lọc RAW song song ở chế độ tự động, bộ chọn có thể đo đặc trưng ORB và hình học trên tối đa bốn luồng CPU. Mỗi đợt xét tối đa 12 cặp theo thứ tự truy tìm ban đầu. Chỉ chuẩn bị cặp đủ điều kiện sau khi tính cả số lượt tối đa có thể cần cho các ảnh phụ thuộc. Điều kiện chạy gồm ít nhất 4 nhân vật lý, 3 GiB RAM khả dụng và hạn mức bộ nhớ đệm ORB từ 64 MiB. Khi không đủ tài nguyên, bộ chọn tiếp tục tuần tự. Đường lọc lại chỉ dùng cache giữ cơ chế riêng.

Luồng điều phối vẫn quản lý thứ tự xét cặp, bộ nhớ đệm, xác minh nguồn, truy cập SQLite và quyết định. Khi không thể gửi thêm công việc, bộ chọn dùng phần đã gửi và đo tuần tự phần còn thiếu. Khi hủy, bộ chọn bỏ các phép đo còn chờ và báo dừng cho các phép đo hình học đang chạy. Tệp checkpoint vẫn dùng cấu trúc JSON cũ, chỉ sao chép các phần cần chỉnh trước khi ghi.

### Đo chủ thể và kiểm tra cuối

Khi áp dụng hạn mức v9 cho lượt phân tích RAW mới, máy có ít nhất 12 nhân vật lý, 24 luồng logic và 4 GiB RAM khả dụng có thể dùng chung một phiên DINO trên CPU cho tối đa tám tác vụ trong cửa sổ đo trước. Mỗi lần suy luận vẫn nhận một ảnh. Giữ cách tính vùng cắt, chuẩn hóa vector, thứ tự so sánh và ngưỡng chọn ảnh. Cấu hình số luồng thủ công, máy không đạt điều kiện và lọc lại từ cache giữ cách chạy cũ.

Nếu phiên dùng chung không mở được, bộ đo quay về bốn luồng với phiên riêng như trước. Nếu hệ điều hành từ chối tạo thêm luồng, bộ đo dùng các kết quả đã gửi theo thứ tự và tính phần còn lại trên luồng điều phối.

Ở chế độ tắt Xác thực ảnh, nếu thông tin toàn bộ họ tệp vừa kiểm tra khi mở khớp với lượt chấm, bước kiểm tra cuối dùng lại kết quả đó ngay trong phạm vi giữ tệp. Trước khi nhả tệp vẫn đối chiếu lại thông tin nguồn. Chế độ này không phát hiện được mọi thay đổi nội dung khi thông tin tệp được giữ nguyên.
