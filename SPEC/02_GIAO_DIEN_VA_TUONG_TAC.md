# 02 · Giao diện và tương tác

**OTIS Studio · [ST01–ST08](../docs/superpowers/plans/2026-12-29-otis-v9-ui-studio/03-OWNER-DECISIONS.md)** có ưu tiên hơn đề xuất cũ. Chỉ đổi khi chủ dự án yêu cầu rõ ràng. GUI_PENDING_OWNER.

[Brief](../PROJECT_BRIEF.md) · [Trạng thái](../CURRENT_STATE.md) · [Mục lục](../docs/README.md) · [Bản lịch sử](history/02_GIAO_DIEN_VA_TUONG_TAC.md)

## Cửa sổ chính

[Shell](../src/otis_culling/desktop/otis_shell.py) bố trí thanh nguồn, chế độ, hành động, vùng kết quả và thanh trạng thái. [Menu](../src/otis_culling/desktop/otis_actions.py) nối các lệnh với workflow đang mở. Không suy hành vi workflow 3 từ cửa sổ cũ.

1. Chọn nguồn, chế độ và Gu. Với hai gốc, chọn đủ thư mục JPG và RAW trước khi bắt đầu.
2. Trong cài đặt chung, **Xác thực ảnh** nằm dưới **Boost tốc độ lọc ảnh**. Boost ảnh hưởng cách dùng tài nguyên. Xác thực ảnh thay đổi cách kiểm tra tệp. Người dùng cần lưu lựa chọn trước khi tạo công việc mới. Chọn thư mục và Về mặc định nằm cạnh đường dẫn xuất. Bấm Hủy, Esc hoặc × để bỏ bản nháp. Khi tắt Xác thực ảnh, đọc cảnh báo dưới công tắc. Nhật ký và Quản lý bộ nhớ là hai lệnh riêng.
3. Sau phân tích, dùng bộ lọc để xem các nhóm, mở ảnh để xem chi tiết hoặc đối chiếu, rồi chỉnh quyết định. Danh sách hiển thị và phạm vi xuất có thể khác nhau. Đọc bản xem trước COPY.
4. Mở lịch sử để xem đúng lượt. Nếu ảnh nguồn không còn khớp, xử lý cảnh báo trước khi dùng lại kết quả. Báo cáo nhật ký có thể chứa tên ảnh, chỉ giữ cục bộ.

## Cài đặt lọc và Gu

Với workflow 3, mở **Thiết lập gu** hoặc **Quyết định theo gu** trong menu Cài đặt lọc. Hai tab dùng chung bản nháp. Chọn Gu và chế độ ở trên cùng. Cuộn từng tab để xem các ngưỡng, giới hạn, ngân sách và quy tắc. Các trường hiện hoặc khóa theo phiên bản đã lưu, chế độ và lựa chọn liên quan. Xem **Chi tiết** để đọc cấu hình của phiên đang hiện.

- **Khôi phục mặc định** đưa giá trị mặc định vào bản nháp. **Đóng** bỏ phần chỉnh sửa chưa lưu. Các lệnh đã lưu hoặc áp dụng trước đó vẫn có hiệu lực.
- **Xem ảnh ví dụ** hiển thị số đo đã lưu và đường dẫn đầy đủ. **Thử trên phiên đang xem** cho xem tác động dự kiến. Chọn **Hủy** để giữ nguyên kết quả. **Áp dụng cho phiên này** cần qua bước kiểm tra lại. Nếu phiên hoặc Gu đã thay đổi, hãy thử lại.
- **Lưu gu** lưu cấu hình để chọn lại. **Lưu cho lần quét sau** còn đặt Gu và chế độ làm mặc định. Cả hai lệnh đều tách biệt với việc áp dụng cho phiên đang xem.

Ở nhánh cũ không có Gu, [Cài đặt lọc](../src/otis_culling/app.py) vẫn mở biểu mẫu riêng. **Về mặc định** cạnh đường dẫn chỉ bỏ đích đã chọn. **Khôi phục tất cả** đặt lại bản nháp của biểu mẫu. Chọn **Xong** để xác nhận hoặc **Hủy** để bỏ thay đổi.

[Trình chỉnh sửa Gu](../src/otis_culling/desktop/profile_editor.py) · [Kiểm tra dữ liệu ảnh](../src/otis_culling/desktop/evidence_validation_dialog.py).

## Duyệt kết quả trong OTIS Studio

Khung Cài đặt, Gu và các hộp thoại duyệt dùng viền điều khiển 1 px và màu focus theo theme. Chi tiết ảnh có khung bo 12 px, lề 20 px. Giữ điều hướng trái/phải và cơ chế trả focus về ảnh gốc nếu còn hiển thị. Hộp thoại COPY dùng chung kiểu bảng, danh sách và nút của Studio. Xác nhận mặc định là Không, kiểm tra lại quyết định sau khi người dùng đồng ý.

Header Studio giữ logo cũ và thứ tự nút. Chuông hiện tối đa **99+**, tên trợ năng và tooltip cho biết số chưa đọc thực tế. Trong bảng thông báo, vạch vàng bên trái đánh dấu mục chưa đọc, viền vàng bao quanh mục đang chọn và viền xanh đánh dấu focus bàn phím ở chế độ màu thường.

Ở workflow 3, dùng nút cạnh tên OTIS Studio để **Thu thanh bên** hoặc **Mở thanh bên**. Lần đầu thanh bên hiện sẵn. Studio nhớ lựa chọn trong general-settings.ini ở khóa `gallery/sidebar-collapsed`, độc lập với cỡ ảnh `gallery/width-GRID`. Thu thanh bên chỉ ẩn vùng nguồn và lịch sử, giữ nguyên phiên đang xem.

Ở workflow 3 trên nhánh Studio, chọn **Tất cả**, **Đạt**, **Cần duyệt**, **Bỏ** hoặc **Dự phòng** khi có. Sau khi lưu thành công lượt phân tích mới, Studio ưu tiên tab Đạt, sau đó Cần duyệt rồi Bỏ theo nhóm có ảnh. Nếu cả ba trống, giữ tab hiện tại. Cập nhật bộ đếm không ép đổi tab khi đang xem Tất cả. Vùng thao tác hàng loạt giữ chỗ trong gallery có dữ liệu và chỉ hiện nút khi có lựa chọn. Chọn Lưới, Danh sách hoặc Xem lớn. **Hiện kết quả lọc** bật hoặc ẩn nhãn và dấu hiệu trên ảnh. Chế độ hiển thị không sửa quyết định.

Ở chế độ **Lưới**, trên nhánh Studio, ảnh được căn giữa theo tỷ lệ, chiều rộng ô thay đổi trong hàng. Tên không đuôi nằm bên trái dải riêng cao 28 px, icon kết quả bên phải. Ảnh chọn có viền vàng 2 px, dấu tích và tên đậm. Dấu chọn này độc lập với quyết định Đạt hay Bỏ. Nhãn nhóm và trạng thái nằm trong vùng xem trước. Chọn nhiều ảnh bằng Ctrl + bấm vẫn giữ nguyên thao tác cũ.

- **Thêm bộ lọc** cho tìm theo tên, nhóm, lý do chính hoặc dấu hiệu. **Xem** chỉ thu hẹp danh sách. Trong Đạt, bỏ tích sẽ ẩn ảnh khớp và loại chúng khỏi tập COPY. Nếu chọn nhiều ảnh, kiểm tra phạm vi trước khi đổi dấu tích. Có thể chọn cả khoảng gồm ảnh Đạt đang ẩn hoặc tất cả ảnh Đạt. Dấu gạch ngang cho biết chỉ một phần ảnh khớp còn được chọn trong bộ lọc này. **Đặt lại** gỡ bộ lọc và các loại trừ tạm thời.
- Kéo từ nền hoặc thân ảnh để chọn vùng. Dùng Ctrl để chọn thêm từng ảnh, Shift để chọn khoảng. Rê chuột lên thẻ để Giữ hoặc Bỏ. Nhấn chuột phải, Menu hoặc Shift+F10 để mở thao tác theo ảnh hoặc vùng chọn. Lệnh **Tắt biến thể khác** chỉ tác động lên các ảnh đã chọn.
- Khi tiêu điểm ở vùng duyệt, Space giữ, Delete bỏ, Ctrl+Z hoàn tác và Ctrl+Y làm lại. Enter hoặc nhấp đúp trên thẻ để mở ảnh. Esc hoặc bấm nền trống để đóng. Ở Xem lớn, dùng mũi tên trái và phải để chuyển ảnh, Esc để trở về chế độ trước.

## Lọc nhiều thư mục

Lệnh **Lọc nhiều thư mục…** trên menu thiết lập khởi đầu ở trạng thái khóa. [Kiểm tra bản chạy](../src/otis_culling/workflows/queue_receipt.py) và khả năng kiểm tra tiến trình quyết định khi nào mở được lệnh. Trước khi thêm hoặc nối việc, OTIS còn kiểm tra runtime và model. Khi lệnh bị khóa, kiểm tra bản DEV theo [SPEC 05](05_BUILD_KIEM_THU_VA_TAI_TAO.md).

1. Trong hộp chọn, chọn một hoặc nhiều hàng thư mục bằng Ctrl hoặc Shift. Chọn loại ảnh cho nhóm đang thêm rồi bấm **Thêm thư mục đã chọn**.
2. Xem thứ tự, loại và Gu đã chốt. Đọc phần báo bỏ qua khi thư mục trùng, lồng nhau, chứa dữ liệu ứng dụng hoặc không xác minh được. **Bỏ khỏi danh sách** chỉ sửa danh sách trước khi gửi.
3. Bấm **Lọc**. Một thư mục chạy tại một thời điểm. Tác vụ chính có thể làm hàng đợi tạm nhường tài nguyên.
4. Thanh tiến độ nằm trong thanh trạng thái. Trên nhánh Studio, khi thu gọn chỉ hiện vạch tiến độ cao 6 px trong vùng queue. Bấm thanh hoặc dùng Tab rồi Enter/Space để xem danh sách trong vùng riêng ngay trên footer. Danh sách cuộn riêng. Khi mở hoặc thu, ứng dụng giữ vị trí cuộn gallery trong giới hạn còn cuộn được. Bấm lại hoặc chọn **Thu gọn** để đóng danh sách mà không hủy. Di chuột lên thanh để xem số mục kết thúc trên tổng số, gồm cả lỗi hoặc hủy. Vạch đầu thanh cho biết có việc hoặc thông báo khi số kết thúc còn bằng không.
5. Đọc tiến độ từng thư mục trong danh sách. Phần trăm hiển thị dùng số nguyên. Danh sách đang chạy chỉ dựng các hàng còn hoạt động. Xem kết quả đã lưu qua thông báo hoặc lịch sử. Khi có yêu cầu **Mở khi rảnh**, vẫn có thể mở danh sách dù hết hàng hoạt động.

| Trạng thái thẻ | Hành động |
|---|---|
| Đang chờ | Rút khỏi hàng đợi |
| Đang lọc, nhường thao tác chính, đã gián đoạn | Hủy lọc theo xác nhận |
| Đang hủy | Chờ kết thúc, tránh gửi yêu cầu lặp |
| Hoàn tất | Mở kết quả của đúng lượt hoặc đóng thẻ |
| Lỗi, đã hủy | Đọc lý do, đóng thẻ khi đã xử lý |

Khi cửa sổ bận, yêu cầu mở kết quả có thể chờ đến lúc rảnh. Đóng thẻ không đồng nghĩa xóa lịch sử. Khi mở lại ứng dụng, hộp phục hồi có thể cho **Tiếp tục**, **Để sau** hoặc **Hủy**. Nếu thiếu mốc đối chiếu hoặc runtime thay đổi, không ép tiếp tục. Hủy trong hộp này có thể bỏ toàn bộ phần chưa xong.

## Nguồn đối chiếu

[FolderPicker, QueuePanel và QueueSession](../src/otis_culling/desktop/folder_queue_panel.py) · [Phục hồi và điều phối](../src/otis_culling/desktop/folder_queue_controller.py) · [Cài đặt chung](../src/otis_culling/desktop/general_settings.py) · [Bộ lọc](../src/otis_culling/desktop/review_filters.py).

Các ảnh minh họa trong bản lịch sử dùng dữ liệu tổng hợp của giao diện cũ. Chủ dự án xác nhận bố cục, DPI, khả năng đọc và cảm giác thao tác trên EXE hiện hành.
