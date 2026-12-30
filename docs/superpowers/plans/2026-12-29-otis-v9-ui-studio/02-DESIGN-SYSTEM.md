# OTIS Studio · hệ thiết kế cho PySide6 Widgets

**OTIS Studio · [ST01–ST08](03-OWNER-DECISIONS.md)** có ưu tiên hơn đề xuất cũ. Chỉ đổi khi chủ dự án yêu cầu rõ ràng. GUI_PENDING_OWNER.
[Tài liệu quy trình tham khảo v1.2](../../../engineering-contract/00-START-HERE.md) · [Phạm vi](01-SOURCE-IMPACT-MAP.md) · [QA](QA-MANIFEST.md)

## Hướng thị giác

Giữ nền trung tính tối quanh ảnh, màu champagne chỉ đánh dấu thao tác chính hoặc mục đang chọn. Một vùng ảnh trung tâm, thanh nguồn trái, thanh thao tác trên, trạng thái gọn ở đáy. Thao tác mở gần điểm gọi bằng QMenu, popup hoặc QDialog có parent. Xem lớn vẫn là chế độ xem riêng do người dùng chọn. Kết quả không hiện trong lúc v3 đang phân tích.

Skill ui-ux-pro-max gợi ý App Shell, Soft UI Evolution và focus rõ. Giữ phân vùng và phân cấp, bỏ bảng chỉ số, nền hồng và chữ thiệp vì màn hình cần chỗ để duyệt ảnh và đọc dấu tiếng Việt. Chỉ dùng thành phần Qt hiện có, đối chiếu bản ghim 6.9.3. Đề xuất sau đây là đặc tả, chưa có mã sản phẩm.

### Token

|Vai trò|Giá trị dự kiến|Sử dụng|
|---|---|---|
|Canvas / side / lift / field|#101113 / #17181B / #202126 / #27292F|Nền lưới, thanh bên, dialog, ô nhập|
|Chữ chính / phụ / gợi ý|#F4F3F1 / #D9DCE2 / #AEB3BE|Tiêu đề, nội dung, giải thích|
|Viền nhẹ / phân vùng / viền điều khiển|#33353B / #454850 / #858B98|Hai màu đầu chỉ trang trí. Dùng màu cuối khi đường biên giúp nhận biết thao tác.|
|Primary bình thường / hover / pressed|#EAC589 / #F5D6A6 / #D7AE73|Chữ #251C10. Nền chọn nhẹ #393127 với chữ sáng.|
|Giữ / cần duyệt / bỏ / dự phòng|#8CD9B2 / #F2B777 / #F09D9D / #9ACBFF|Luôn có chữ hoặc biểu tượng phân biệt. Không phủ tông lên ảnh gốc.|
|Focus / disabled|#9ACBFF / #9FA5AF|Viền focus 2 đơn vị. Primary dùng nét tối bên trong nền vàng và vòng sáng bên ngoài. Disabled nền field, bỏ hover.|
|Khoảng cách / bo góc|4, 8, 12, 16, 24, 32 / 6, 10, 14, 18|Đơn vị logic Qt. Hàng cách 8, nhóm 16, lề dialog 24. Chip 6, ô và nút 10, card 14, panel 18.|

QFont theo point, ưu tiên Be Vietnam Pro nếu máy đã có và đủ glyph Việt, fallback Segoe UI như app hiện tại. Thân 10.5 pt, nhãn 10 pt, phụ 9.5 pt, nhóm 12 pt demi, tiêu đề 16 pt demi, số chính 20 pt. Dùng QFontMetrics đo chữ và số dài nhất, chiều cao tối thiểu theo lineSpacing cộng padding. Không tự cài, gói hoặc trích font demo. Title nhẹ, không dùng chữ viết tay cho nhãn. High contrast ưu tiên ThemeTokens.high_contrast và focus hệ thống. Tương phản dự kiến ≥4.5 cho chữ, ≥3 cho đường điều khiển, kiểm lại trên render thực.

### Logo cưới

- **A · Đôi nhẫn, chọn.** Hai vòng lệch ngang cùng đường kính, một nét trên một nét dưới ở giao điểm, điểm sáng bốn cánh trên tâm. Gợi đôi lứa và chữ O, nhận ra khi đơn sắc. Khung 72 × 64, tâm (25,35) và (47,35), bán kính 16, nét 3.3. Phiên bản nhỏ bỏ điểm sáng khi dưới 24, canh pixel thủ công và nét tối thiểu một pixel vật lý.
- B · Cổng cưới với dấu duyệt. Dễ nhầm biểu tượng xác thực và lẫn với trạng thái ảnh Đạt.
- C · Trái tim trong ống kính. Liên tưởng nghề ảnh nhưng giao điểm dày ở 16.
- Sau GO kiểm hình ở 16/20/24/32/34/48/64/128/256, cả nền tối và sáng. QIcon dùng đúng asset đường cũ cho header, app và Windows. Chưa thay icon sản phẩm.

## Thành phần và trạng thái

|Thành phần|Thiết kế Qt|Phản hồi, focus và chặn lỗi|
|---|---|---|
|Dialog|QDialog WindowModal, nền QFrame, title trong panel, thân QScrollArea, footer cùng màu. Tính kích thước theo availableGeometry màn hình parent và sizeHint. Gợi ý rộng 440 xác nhận, 600 chung, 760 lọc, 900 Gu, 940 so ảnh, chừa mép 24, cao tối đa khoảng 85% vùng làm việc.|Đặt focus an toàn, Tab/Shift+Tab, Esc/X gọi reject có guard, trả focus. Dùng khung tùy chỉnh khi giữ được di chuyển qua windowHandle().startSystemMove(), resize theo nhu cầu, Alt+F4 và tên cửa sổ. QSS chỉ tô nội dung, không tự đổi title bar hệ điều hành. Giữ file picker hệ thống.|
|Card ảnh|PhotoCardDelegate dùng QPainter, cùng card_action_rects và badge_layout với hit-test. Dải hành động góc dưới trên nền đục gọn, nút Giữ hoặc Bỏ theo trạng thái, chọn và mở ở hai góc, cụm và bằng chứng theo dữ liệu.|Chỉ hiện hành động khi hover hoặc focus, không dời ảnh. Chọn có dấu và viền. Press rồi thả cùng ID/rect mới dùng hành động theo luồng gốc. Ô chọn vẫn theo mousePress. Giữ thứ tự ưu tiên viền và cách làm mờ ảnh Bỏ hiện hành.|
|Nút|QPushButton theo otisRole primary, ghost, segment, reject. Cao tối thiểu 34, hành động chính 38, icon vùng bấm 32, nới khi font lớn. Chừa sẵn độ dày viền.|Hover sáng nền, pressed đậm, checked có dấu, disabled không phản hồi. Giữ default và autoDefault an toàn. Mọi nút icon có accessibleName và tooltip.|
|Bật/tắt|SwitchControl cho lựa chọn nhị phân, track 36 × 20, núm 16, kèm nhãn. Nếu widget được truy vấn theo kiểu hoặc cần ba trạng thái thì giữ QCheckBox.|Vẽ dấu tick, gạch ngang khi partial, trống khi off, focus rõ. QSS ::indicator:checked, :unchecked, :indeterminate và :disabled hoặc QPainter. Giữ clicked khác toggled, blockSignals khi render.|
|Nhập|QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QSlider với buddy, mô tả, đơn vị, viền ổn định. Tôn trọng range và step.|Không cướp wheel hoặc phím. Hiện lỗi ngay cạnh trường, đọc được khi mất focus. Đường dài có tooltip và cách xem đầy đủ.|
|Menu và popup|QMenu::item:selected, :disabled, separator, QWidgetAction cho picker. Popup lọc có tìm, phạm vi, số còn/tổng và reset.|Kẹp vào màn hình, giữ phím Menu, Shift+F10, điều hướng và Esc. Không biến menu thành trang.|
|Toast và chuông|Toast giữ callback, timer cũ. NotificationBell có badge, tooltip và danh sách thao tác.|Không tự lấy focus. Trạng thái cần xử lý còn trong panel hoặc chuông. Không phát thông báo lặp.|
|Đang tải|QProgressBar cao 6, nhãn pha và số cố định bề rộng. Không có tổng thì dùng busy và chữ đang làm. Chờ ảnh dùng placeholder đúng kích thước.|Khi giảm chuyển động dùng chỉ báo tĩnh và chữ. Tách paused, stopping, failed, done. Không thêm timer cho từng ảnh.|
|Lỗi và xác nhận|Nội dung ngắn, có lý do và đường khắc phục, chi tiết kỹ thuật mở thêm. Chỉ nhấn màu nguy hiểm tại thao tác có hậu quả.|Giữ mọi rào xác nhận dữ liệu, lưu, COPY và phục hồi. Lỗi nguồn, thiếu bằng chứng và xác thực tắt không được biến mất khi bỏ trang trí.|

### Hai dialog ưu tiên

**Cài đặt chung.** Tiêu đề và X cùng màu panel. Hàng Thư mục xuất có đường chỉ đọc, Chọn thư mục và Về mặc định liền cạnh, nếu hẹp chia hàng trong cùng nhóm. Dưới đó là Boost rồi Xác thực ảnh. Gợi ý ngắn “Bật để đối chiếu nội dung bằng SHA-256”. Khi tắt giữ cảnh báo thấy ngay “Có thể bỏ sót ảnh đã sửa hoặc bản sao lỗi cùng dung lượng”. Mô tả đầy đủ giải thích metadata và lượt đã chốt. Nhật ký và Bộ nhớ là hai lệnh riêng. Footer chỉ Hủy và Lưu. Đổi nhãn không làm đổi giá trị đã lưu.

**Gu.** Trên cùng bộ chọn, mode và quản lý tên. Hai tab giữ nguyên. Mỗi nhóm giữ QFormLayout và cặp label/field hiện tại. Nền QTabWidget::pane, QWidget thân, scroll.viewport(), QPlainTextEdit và footer đồng bộ để không lộ mảng trắng. Khối diff và tác động luôn truy cập được. Hàng công cụ đặt Khôi phục mặc định, Xem ảnh ví dụ, Thử trên phiên đang xem. Hàng lưu đặt Đóng, Lưu cho lần quét sau và Lưu gu. Khi hẹp xuống dòng theo sizeHint, không cắt chữ hoặc giấu một trong sáu nút. Dùng tham chiếu nút Thử rõ ràng, không dựa vào commands.itemAt(2). Không trộn hai cách lưu hoặc nối Thử với Áp dụng.

### Lọc nhiều thư mục · thanh dưới không viền

- Dùng QHBoxLayout của otisFooter, chung nền với trạng thái và thống kê. Bỏ khung nổi, tiêu đề lặp, bóng và nút mũi tên tách rời. Phần hàng đợi lúc gấp chỉ hiện một thanh QProgressBar mảnh, không viền, đường tiến độ tương phản. Cả vùng thanh là một đích bấm duy nhất, có Tab, Enter/Space, tên truy cập, tooltip kết thúc/tổng và chỉ báo focus khi dùng phím. Giữ khả năng mở/thu của mũi tên cũ trên cùng đích. Không chiếm phím duyệt khi focus ở nơi khác.
- Bấm thanh để mở danh sách ngay trên footer, vẫn giữ thanh bên dưới. Bấm lại hoặc nút Thu gọn để đóng danh sách và trả focus. Dùng vùng QScrollArea không khung có chiều cao giới hạn theo chỗ trống trong layout. Chừa đủ vùng lưới để thao tác, giữ ảnh neo và lựa chọn. Chỉ đổi phân bổ chỗ một lần khi người dùng mở hoặc thu. Không vẽ đè lên ảnh, thanh chọn hoặc nút chính.
- Từng hàng giữ thư mục, Gu, loại, pha, số đã xử lý/tổng, % nguyên khi biết, tốc độ, lỗi, Mở và × theo quyền hiện hành. Tên dài rút gọn kèm tooltip. Mở khi rảnh và thông báo lỗi vẫn tới được khi không có hàng đang chạy. Hết việc và không còn thông điệp hay yêu cầu mở thì ẩn phần queue, giữ thanh trạng thái.
- Phân biệt tỷ lệ số thư mục kết thúc với % ảnh trong từng thư mục. Giữ số thư mục kết thúc/tổng ở tooltip và tên truy cập. Nếu mới chạy thư mục đầu, phần thanh có tín hiệu đang xử lý dù số kết thúc bằng 0. Không suy ra % toàn lô từ % của một thư mục. Không tự mở danh sách theo tick.
- Cố định chiều cao footer khi cập nhật. Tái dùng hàng theo job_id, đo trước vùng số, chỉ cập nhật phần đổi. Không gọi adjustSize/move/raise_ theo progress, không chạy animation chiều cao liên tục. Nếu cần chuyển động, chỉ làm mờ nội dung sau khi phân bổ chỗ, có đường tắt giảm chuyển động.

### Chuyển động và tiến độ

- Phản hồi hover/pressed tức thì. Chỉ cân nhắc chuyển màu cục bộ 80 ms, chuyển núm 110 ms và mở/thu panel 140/100 ms OutCubic. Thanh hàng đợi tuân theo quy tắc riêng ở trên. Giữ reference QObject có parent, dừng animation trước khi đổi hướng, lấy giá trị hiện tại, không xếp hàng. Ưu tiên kết thúc ngay khi bận, ẩn hoặc đóng. Không trì hoãn tác vụ để chờ hiệu ứng.
- Đọc tùy chọn Windows cho client-area animation ở tầng UI, ví dụ SystemParametersInfoW với SPI_GETCLIENTAREAANIMATION qua cơ chế đọc tương tự windows_high_contrast. Không ghi setting OS. Nếu tắt, high contrast, không đọc được hoặc API chưa kiểm chứng thì bỏ hiệu ứng và đặt trạng thái cuối đồng bộ. Đối chiếu lại khi đổi tùy chọn. Không dùng hiệu ứng blur/shadow toàn cửa sổ hay đổi geometry của lưới theo frame.
- Chỉ format % tiến độ. Giữ cách cắt phần lẻ của LiveLanePanel cho giá trị đã giới hạn 0–100 và format tương tự tại percent_text. Không đổi phần mười nội bộ của progress_value và nhịp signal. Queue giữ số nguyên do model cung cấp. Nếu chưa có phần trăm thì không bịa số. Trạng thái thành công dựa vào tín hiệu lưu. Không làm tròn ngưỡng, góc, số đo ảnh, tốc độ hoặc tỷ lệ cấu hình.
- QSS dùng selector giới hạn theo objectName/property trên container phù hợp. Không áp toàn QApplication khi hover hoặc progress. Không tạo một QWidget/animation cho mỗi thumbnail. Đổi trạng thái tại vùng vẽ cũ/mới, không đổi layout, reset model hay decode lại.

