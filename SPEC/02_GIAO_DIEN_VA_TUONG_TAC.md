# 02 · Giao diện và tương tác

**Cập nhật 31/12** — Trong Lịch sử, Ctrl/Shift chọn nhiều phiên. Xóa xác nhận số phiên, bỏ qua dòng chỉ xem và giữ nguyên ảnh gốc. Nếu một phiên bị khóa thì không xóa cả đợt. Lưu gu đặt mặc định. Dùng Lọc lại để cập nhật phiên hiện tại hoặc Thử rồi Áp dụng. Với ngân sách theo số ảnh, thông báo lọc lại hiển thị số Đạt, mục tiêu và Dự phòng. Lưới nguồn chỉ chờ khi đổi vùng xem. Lịch sử đọc tối đa hai ảnh đang hiện cùng lúc.

**QC03/13 · Studio** — Lọc một album dùng Phân tích. Hộp Lọc nhiều thư mục yêu cầu chọn ít nhất hai thư mục trước khi gửi. Giữ phục hồi lô cũ và trường hợp còn một việc sau kiểm tra xung đột. Footer giữ bố cục, thanh 120 × 6px nằm bên phải trước thống kê, đếm việc kết thúc trên tổng số thẻ còn hiển thị của các lô đang mở, gồm lỗi và hủy. Click hoặc Enter/Space hiện bảng nổi rộng 380px, cao tối đa 40% cửa sổ, cuộn khi cần. Esc, thu gọn hoặc click ngoài đóng bảng. Hủy tác vụ đang chạy vẫn cần xác nhận. Hết việc thì ẩn, giữ lịch sử và chuông.

Khi bận, yêu cầu mở album mới nhất từ chuông nằm bên trái footer. Hủy chỉ bỏ yêu cầu chờ. Khi rảnh phải bấm Mở, sau đó nạp theo v9. Không tự xóa thông báo. Thanh tiến trình đơn ẩn khi hoàn tất hoặc mở thành công phiên lưu. Tiếp tục dành cho tạm dừng thực hoặc mốc khôi phục đọc được của đúng lượt và nguồn. Trước khi tiếp tục, ứng dụng kiểm lại mốc và vẫn xác minh nguồn theo quy trình cũ.

**QC06–07 · Studio, workflow 3 trở lên** — Khi phiên đã sẵn sàng, tải thumbnail lịch sử và preview trực tiếp không khóa Lọc lại hoặc Chuyển ảnh Đạt. Vẫn chờ xác minh khung hình đầu tiên khi mở lịch sử. Lọc lại nhận một yêu cầu, tạm ngừng cấp thêm hai loại preview, cho hủy trong khi chờ và kiểm tra lại phiên. Thiếu số đo mới đề nghị phân tích đầy đủ, mặc định từ chối. Lọc lại thành công giữ tab và vị trí, ưu tiên ID hiện tại rồi tên gần nhất nếu ảnh rời tab. Lọc lại giữ quy tắc sắp xếp tên của QC12.

Khi chọn Đạt, kế hoạch COPY kiểm lại tập ID theo tag loại trừ, ảnh nguồn đã đổi và danh sách phiên lưu trữ ngay cả khi chưa bỏ tích tag nào. Kiểm tra trước và sau xác nhận. Nếu tập Đạt thay đổi, phải mở lại kế hoạch. Giữ nguyên các khóa giao dịch và các điều kiện xác minh nguồn của v9.

**Đích đã duyệt** — [QC01–QC13](../docs/superpowers/plans/2026-12-29-otis-studio-qc1/02-OWNER.md) ưu tiên cho sidebar, tiến trình, Gu, nút thao tác, thẻ ảnh, menu và thứ tự tên. Giữ bố cục footer. Chỉ chủ dự án có quyền yêu cầu đổi. Xem [checkpoint](../docs/superpowers/plans/2026-12-29-otis-studio-qc1/PROGRESS.md).

**QC01 · Studio, workflow 3 trở lên** — Kéo mép phải của thanh bên để chọn từ 180px đến 40% cửa sổ. Thả chuột lưu chiều rộng theo pixel logic vào gallery/sidebar-width trong general-settings.ini, độc lập với trạng thái thu/mở. Thu hẹp cửa sổ chỉ giới hạn tạm. Nhấp đúp mép phải đặt lại tự động như khi khóa bị thiếu hoặc bằng 0 (164, 206, 222, 242px theo các mốc 940, 1180, 1390px). Cây thư mục cuộn ngang khi thiếu chỗ, rê chuột xem tên đầy đủ. Enter và nhấp đúp trên thư mục vẫn chọn nguồn.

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

Theo QC05, ba nút nằm trên một hàng. **Khôi phục mặc định** ở bên trái, **Thử trên phiên này** và **Lưu gu** ở bên phải.

- **Khôi phục mặc định** đưa thông số gốc OTIS vào bản nháp theo phiên bản gu. Dùng × hoặc Esc để đóng. Nếu còn chỉnh sửa chưa lưu, ứng dụng hỏi trước khi bỏ nháp. Các lệnh đã lưu hoặc áp dụng trước đó vẫn có hiệu lực.
- **Thử trên phiên này** cho xem tác động dự kiến. Chọn **Hủy** để giữ nguyên kết quả. **Áp dụng cho phiên này** kiểm tra lại rồi chỉ đổi kết quả của phiên đó. Nếu phiên hoặc gu đã thay đổi, hãy thử lại.
- **Lưu gu** màu vàng lưu cấu hình và đặt gu cùng chế độ làm mặc định cho lần lọc sau. Khi thành công, hộp thoại đóng và hiện thông báo. Hủy đặt tên hoặc ghi thất bại thì giữ bản nháp. Kết quả đang xem giữ nguyên cho tới khi chủ động áp dụng hoặc lọc lại.

Ở nhánh cũ không có Gu, [Cài đặt lọc](../src/otis_culling/app.py) vẫn mở biểu mẫu riêng. **Về mặc định** cạnh đường dẫn chỉ bỏ đích đã chọn. **Khôi phục tất cả** đặt lại bản nháp của biểu mẫu. Chọn **Xong** để xác nhận hoặc **Hủy** để bỏ thay đổi.

[Trình chỉnh sửa Gu](../src/otis_culling/desktop/profile_editor.py) · [Kiểm tra dữ liệu ảnh](../src/otis_culling/desktop/evidence_validation_dialog.py).

## Duyệt kết quả trong OTIS Studio

Hộp thoại do OTIS dựng dùng khung Studio viền 1 px, bo 12 px, lề 20 px và màu focus theo theme. Tiêu đề chính đậm 700. Phần nội dung dài có thể cuộn riêng, giữ hàng nút bên dưới. Chi tiết ảnh và Lịch sử giữ cơ chế lớp phủ và trả focus. Hộp thoại COPY có một tiêu đề theo bước. Khung chờ kiểm tra ảnh có viền và không cho đóng khi đang chạy. Xác nhận mặc định là Không, kiểm tra lại quyết định sau khi người dùng đồng ý. Hộp chọn tệp và xác nhận chuẩn của hệ thống giữ hành vi cũ.

Vùng tiến trình không hiện tooltip về nhóm tạm thời khi cập nhật kết quả chấm ảnh.

Trong **Cài đặt chung**, bật **Tự động ưu tiên GPU** để dùng DirectML khi có thể. Tắt để chỉ dùng CPU. Lựa chọn áp dụng cho lần lọc mới và thư mục thêm sau khi lưu. Lần đầu mở bản có công tắc này, ứng dụng bật ưu tiên GPU cả với cấu hình cũ. Các lần sau giữ lựa chọn đã lưu.

Ở trang tiến trình đơn và dòng thư mục đang lọc, mục **Phân vùng mặt** cho biết thiết bị đã xử lý trong lượt. Khi thu gọn hàng đợi, di chuột lên thanh để xem. Tên GPU chỉ hiện sau khi mô hình trả kết quả. Nhật ký lọc ảnh ghi số lượt trên mỗi thiết bị, số lượt CPU dự phòng và đỉnh VRAM lấy mẫu được.

Header Studio giữ logo cũ và thứ tự nút. Chuông hiện tối đa **99+**, tên trợ năng và tooltip cho biết số chưa đọc thực tế. Trong bảng thông báo, vạch vàng bên trái đánh dấu mục chưa đọc, viền vàng bao quanh mục đang chọn và viền xanh đánh dấu focus bàn phím ở chế độ màu thường.

Ở workflow 3, dùng nút cạnh tên OTIS Studio để **Thu thanh bên** hoặc **Mở thanh bên**. Lần đầu thanh bên hiện sẵn. Studio nhớ lựa chọn trong general-settings.ini ở khóa `gallery/sidebar-collapsed`, độc lập với cỡ ảnh `gallery/width-GRID`. Thu thanh bên chỉ ẩn vùng nguồn và lịch sử, giữ nguyên phiên đang xem.

Ở workflow 3 trên nhánh Studio, chọn **Tất cả**, **Đạt**, **Cần duyệt**, **Bỏ** hoặc **Dự phòng** khi có. Sau khi lưu thành công lượt phân tích mới, Studio ưu tiên tab Đạt, sau đó Cần duyệt rồi Bỏ theo nhóm có ảnh. Nếu cả ba trống, giữ tab hiện tại. Cập nhật bộ đếm không ép đổi tab khi đang xem Tất cả. Vùng thao tác hàng loạt giữ chỗ trong gallery có dữ liệu và chỉ hiện nút khi có lựa chọn. Chọn Lưới, Danh sách hoặc Xem lớn. **Hiện kết quả lọc** bật hoặc ẩn nhãn và dấu hiệu trên ảnh. Chế độ hiển thị không sửa quyết định.

**QC12 · Thứ tự ảnh trong Studio** — Mỗi lần mở album, từ xem trước đến kết quả và khi mở lại lịch sử, mọi tab đều dùng tên tăng tự nhiên. So phần tên trước đuôi tệp, không phân biệt hoa thường, xét tiền tố trước và so các cụm số theo giá trị. Ví dụ, DSC2 đứng trước DSC10. Khi trùng tên, xét đường dẫn tương đối gồm đuôi tệp, sau đó đến ID. Lưới, Danh sách, Xem lớn và nút trước/sau trong chi tiết dùng cùng thứ tự. Không có tùy chọn sắp xếp.

Ảnh cùng nhóm có thể nằm cách nhau trong album. Xem nhóm, so sánh, ghép và cách xác định ảnh đại diện vẫn theo v9. Khoảng chọn gồm ảnh ẩn dùng hai đầu mút theo thứ tự tên. Ở tab Cần duyệt, sau khi lưu quyết định, Xem lớn và chi tiết tiếp tục tìm ảnh chưa duyệt phía sau theo thứ tự này, không quay vòng.

Khi chi tiết nhận thêm ảnh cùng cảnh trong lúc phân tích, nhãn **+N ảnh cùng cảnh** nằm riêng bên phải hàng tùy chọn. N là số ảnh vừa bổ sung. Giữ ảnh đang xem theo ID, cập nhật trạng thái hai nút theo vị trí mới và giữ nguyên tên nút **Ảnh trước**, **Ảnh sau**. Đổi ảnh hoặc nhóm thì ẩn nhãn.

Ở chế độ **Lưới**, ảnh được căn giữa theo tỷ lệ, chiều rộng ô thay đổi trong hàng. Tên không đuôi nằm bên trái dải riêng cao 28 px. Bốn icon kết quả bên phải và trên nút lọc dùng cùng cỡ 20 px. Ảnh được chọn có viền vàng 2 px và tên vàng đậm. Khi rê chuột lên thẻ, góc trái trên hiện nút tròn 24 px. Bấm nút để đảo chọn. Nút có nền xanh và tích trắng khi ảnh được chọn. Chọn ảnh độc lập với quyết định Giữ/Bỏ.

Các tag bo góc trong lưới ưu tiên quyết định tay rồi đến nguyên nhân và quan hệ theo [QC09–11](../docs/superpowers/plans/2026-12-29-otis-studio-qc1/02-OWNER.md). Tối đa ba hàng trong 35% chiều cao ảnh. Rê chuột lên chữ rút gọn để xem đầy đủ hoặc lên **+N** để xem phần còn ẩn. Bấm **+N** mở chi tiết ảnh và giữ vùng chọn. Tắt **Hiện kết quả lọc** ẩn icon trên ảnh, tag, quan hệ và khung đánh dấu. Tên ảnh, viền chọn, nút chọn khi rê chuột và thao tác bàn phím vẫn dùng được.

- **Thêm bộ lọc** cho tìm theo tên, nhóm, lý do chính hoặc dấu hiệu. **Xem** chỉ thu hẹp danh sách. Trong Đạt, bỏ tích sẽ ẩn ảnh khớp và loại chúng khỏi tập COPY. Nếu chọn nhiều ảnh, kiểm tra phạm vi trước khi đổi dấu tích. Có thể chọn cả khoảng gồm ảnh Đạt đang ẩn hoặc tất cả ảnh Đạt. Dấu gạch ngang cho biết chỉ một phần ảnh khớp còn được chọn trong bộ lọc này. **Đặt lại** gỡ bộ lọc và các loại trừ tạm thời.
- Kéo từ nền hoặc thân ảnh để chọn vùng. Dùng Ctrl để chọn thêm từng ảnh, Shift để chọn khoảng. Rê chuột lên thẻ rồi bấm đúng nút Giữ hoặc Bỏ. Phần thân ảnh trống dưới nút chọn bên trái chỉ dùng để chọn hoặc kéo chọn. Nhấn chuột phải, Menu hoặc Shift+F10 để mở thao tác theo ảnh hoặc vùng chọn.
- **Tắt biến thể khác** xuất hiện khi chọn từ hai ảnh đang hiển thị trong **Tất cả** hoặc **Đạt** rồi mở menu trên vùng chọn. Chỉ những ảnh Đạt khớp bộ lọc Biến thể khác của v9 trong vùng chọn mới bị ẩn và loại khỏi COPY. Giữ nguyên quyết định tay, ảnh ngoài vùng chọn và các loại trừ trước đó. Có thể hoàn tác hoặc làm lại cả lượt.
- Khi phiên chưa sẵn sàng hoặc không có biến thể Đạt hợp lệ, lệnh bị khóa. Rê chuột để xem lý do. Nếu đổi tab hoặc vùng chọn trước khi bấm, lệnh cũ không áp dụng. Các ô bỏ tích trong **Thêm bộ lọc** vẫn chỉ chỉnh được ở **Đạt**.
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
