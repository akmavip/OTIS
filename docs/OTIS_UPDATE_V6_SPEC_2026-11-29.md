# OTIS CULLING V6 — Đặc tả đã chốt, bản chờ duyệt plan

**Ngày:** 29/11/2026, UTC+7. **Trạng thái triển khai: CHƯA BẮT ĐẦU.**

Nguồn yêu cầu: prompt đính kèm “Pasted text.txt” và chính sách LEAN / TOKEN BUDGET & ANTI-HANG trong tin nhắn mới nhất. Phạm vi hiện hành gồm V6.01–V6.10, V6.12 và 7 lỗi V5; các mục còn hiệu lực giữ nguyên yêu cầu chức năng.

**Cập nhật Revision 4 theo chỉ đạo owner:** dùng Superpowers để review và chuẩn hóa plan; owner tự test GUI thủ công 100%. AI giữ targeted regression cho dữ liệu/logic, gồm 7 FAIL cũ. Các yêu cầu giao diện bên dưới vẫn là tiêu chí nghiệm thu, nhưng được đánh dấu UI_PENDING_OWNER cho tới khi owner xác nhận. Manifest06 là nguồn duy nhất cho test/deadline/retry; chỉ6 ca Qt dữ liệu headless Q1/Q2/Q3. Không chạy visual/native GUI hoặc full suite; bổ sung non-Qt chỉ qua gate06. Nội dung chức năng V6.01–V6.10 và V6.12 và B1–B4 được giữ nguyên.

Tin nhắn mới nhất có ưu tiên: lượt này chỉ lập plan để chủ dự án duyệt. Các yêu cầu triển khai/build/push trong prompt gốc chỉ thực hiện sau phê duyệt. Một agent chính, không mặc định multi-agent; hard timeout mọi test; hai TIMEOUT hoặc hai lượt thử lại không giải quyết issue cùng vấn đề thì BLOCKED theo ngân sách chung06; không album 844 cho UI; không build sau mỗi thay đổi nhỏ.

Bộ plan và Source Impact Map: [00-README.md](superpowers/plans/2026-11-29-otis-v6-exec/00-README.md). Review gates và ngân sách QA: [06-QA-VA-BAN-GIAO.md](superpowers/plans/2026-11-29-otis-v6-exec/06-QA-VA-BAN-GIAO.md).

## 1. Repo và mốc

- Repo duy nhất: %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING.
- Baseline đã đọc: d54b12126627f329a8e94d2aca94ff2b2d35b5af trên v5/update.
- Branch triển khai sau duyệt: v6/update, kế thừa mốc được xác minh; normal push origin/v6/update sau commit nhóm. Không force/main/reset đè công việc khác.
- Tham chiếu thực tế: thư mục OTIS_CULLING_V5_REV2_HANDOFF_20261128-d54b121-r2, bao gồm references/docs và JUnit.

## 2. Ranh giới

**Thay đổi phạm vi R4 theo owner:** bỏ V6.11 (đổi mặc định khoảng cách chụp liên tiếp). Giữ mặc định/fallback hiện có; người dùng chỉnh trong gu. Kiểm hiệu lực giá trị tùy chỉnh thuộc V6.10, không lập hạng mục hay bộ test riêng cho đổi mặc định.

Chỉ sửa đường thuộc V6.01–V6.10 và V6.12 và B1–B4. Phân biệt findings đọc source với kết quả thực nghiệm. Không nâng Qt/model, bật variant-v1 hoặc nhập lại các mục tiêu chất lượng/hiệu năng V5 ngoài phạm vi. File/symbol phát sinh phải cập nhật Impact Map và lý do trước sửa.

## 3. Danh sách yêu cầu V6

### V6.01 — Cây thư mục

- Cây thư mục bắt đầu từ This PC, hiển thị các ổ đĩa thực tế của máy như C/D/E.
- Không hardcode danh sách ổ đĩa.
- Bỏ tính năng ghim thư mục, nút ghim và tab Ghim/Chưa ghim.
- Single-click chỉ chọn thư mục.
- Double-click chỉ mở hoặc thu nhánh, không tự điền đường dẫn lọc ảnh.
- Enter hoặc nút Chọn thư mục mới đưa thư mục vào ô đường dẫn nguồn.
- Tải thư mục con theo nhu cầu, tránh quét toàn bộ ổ đĩa.
- Kiểm tra các đường xử lý chọn thư mục để bảo đảm hành vi nhất quán.

### V6.02 — Công tắc Hiện kết quả lọc

- Thay checkbox bằng công tắc gạt ON/OFF đẹp và đồng bộ giao diện.
- Mặc định OFF khi bắt đầu phiên kết quả mới hoặc mở lại lịch sử.
- Sửa độ tương phản của chữ và công tắc.
- Kiểm tra đầy đủ các trạng thái ON, OFF, hover, focus và disabled.
- OFF ẩn tag kết quả, viền màu, lớp làm tối và vùng đánh dấu lỗi.
- ON khôi phục đúng cách hiển thị kết quả.
- Giữ nguyên ảnh đang chọn, tab, bộ lọc và các thao tác.
- Bật/tắt chỉ thay đổi cách hiển thị, không chạy lại phân tích.
- Bảo đảm thao tác bàn phím đúng ngữ cảnh.

### V6.03 — Tag và bộ lọc

- Số đếm chính xác theo số ảnh riêng biệt trong từng tab.
- Sắp xếp giảm dần theo số lượng trong từng nhóm Lý do chính/Dấu hiệu.
- Nếu bằng số lượng, sắp xếp theo nhãn ổn định.
- Ẩn tag có số lượng bằng 0, ngoại trừ tag đang được chọn.
- Nếu tag đang chọn giảm về 0, giữ lựa chọn và hiển thị không còn ảnh phù hợp.
- Giữ lựa chọn theo mã tag, không phụ thuộc vị trí dòng.
- Giữ định danh model/item ổn định, tránh xóa rồi tạo lại các hàng mỗi khi cập nhật thứ tự.
- Số đếm không bị cộng trùng khi Giữ/Bỏ hoặc Undo/Redo.
- Tận dụng chỉ mục dữ liệu hiện có, tránh quét lại toàn bộ album để cập nhật tag.
- Kiểm tra số đếm và tính nhất quán giữa Trùng và Cùng khoảnh khắc.
- Giải quyết lỗi regression tag preload theo mục 4.

### V6.04 — Thanh tiến độ lọc ảnh

- Hiển thị phần trăm có một chữ số thập phân.
- Hiển thị số ảnh đã xử lý trên tổng số ảnh thực tế.
- Khắc phục tình trạng Chấm ảnh 0/0 dù ảnh đã được phân tích.
- Phân biệt rõ các giai đoạn khởi tạo, quét thư mục, phân tích, dựng nhóm và lưu kết quả.
- Tốc độ trung bình gần đây lấy từ tối đa 20 ảnh phân tích thành công gần nhất.
- Khi chưa đủ 20 ảnh, sử dụng số mẫu thực tế hiện có.
- Ảnh phân tích thành công là ảnh có kết quả xử lý hợp lệ, dù thuộc Đạt, Duyệt hay Lỗi.
- Loại lỗi kỹ thuật và lỗi nguồn khỏi mẫu tính tốc độ thành công.
- Một ảnh chỉ được đóng góp một lần, tránh đếm trùng khi retry.
- Hiển thị giây/ảnh hoặc ảnh/giây phù hợp với tốc độ thực tế.
- Ban đầu tốc độ và ETA hiển thị `--` khi chưa đủ dữ liệu.
- Tính ETA từ số ảnh còn lại và tốc độ xử lý thực tế.
- Xét ảnh dùng cache, thời gian tạm dừng và khả năng xử lý song song để tránh tính sai ETA.
- Cập nhật progress khoảng 2 giây, tốc độ/ETA/thống kê khoảng 5 giây khi có dữ liệu mới.
- Trạng thái hoàn tất, lỗi, hủy và tạm dừng cập nhật đúng thời điểm.
- Chỉ báo 100% khi xử lý và lưu kết quả thành công.

Chủ dự án đã quan sát tốc độ khoảng 4,8 giây/ảnh trên bộ ảnh khoảng 64 MB/ảnh, máy RAM 64 GB và VRAM 12 GB. Đây là số đo thực tế tham khảo, không phải giá trị mặc định.

Đọc lại cách tính phần trăm hiện tại và đề xuất tỷ trọng các giai đoạn phù hợp hơn với thời gian thực tế. Nếu chưa đủ bằng chứng để thay tỷ trọng, giữ công thức hợp lý hiện có và giải thích.

Tuyệt đối không hardcode tốc độ, ETA hoặc tạo tiến độ giả. Chỉ bổ sung đo đạc runtime cần thiết để phục vụ giao diện tiến độ và kiểm thử.

### V6.05 — Lịch sử lọc ảnh

- Chỉ giữ hai nút Mở màu lục và Xóa màu đỏ.
- Enter mở phiên đang chọn.
- Double-click vào dòng lịch sử sao chép đầy đủ đường dẫn thư mục.
- Hiển thị thông báo ngắn khi sao chép thành công.
- Click bên ngoài khung hoặc Escape để đóng khung lịch sử, tương tự cửa sổ xem ảnh lớn.
- Tránh click xuyên xuống các điều khiển phía sau.
- Nếu thư mục nguồn đã đổi tên, di chuyển hoặc không còn truy cập được, tích hợp chức năng chọn lại nguồn trong luồng Mở.
- Xác minh nguồn mới trước khi cập nhật phiên.
- Bảo toàn kết quả, quyết định thủ công và ID phiên khi nối lại nguồn thành công.
- Xóa chỉ xóa phiên lịch sử đã chọn, có xác nhận phù hợp, không xóa ảnh nguồn.

### V6.06 — Nhóm cần ghép

- Hiển thị danh sách toàn bộ nhóm/cặp cần ghép thay vì chỉ thấy một cặp.
- Bên trái là danh sách nhóm/cặp, bên phải là nội dung nhóm/cặp đang chọn.
- Mỗi dòng có thumbnail, tên ảnh và trạng thái.
- Bao gồm các cặp Giữ cả 2 (Nguồn ghép) chưa thiết lập vùng ghép.
- Phân biệt trạng thái đã chọn nguồn nhưng chưa chọn vùng, đã thiết lập vùng và cần kiểm tra lại nguồn.
- Số lượng trên nút Nhóm cần ghép phải khớp danh sách thực tế.
- Cập nhật đúng khi thêm, bỏ, Undo/Redo, lọc lại và mở lại phiên.
- Không tạo trùng cặp.
- Bảo toàn đúng các asset ID và quyết định nguồn ghép.
- Không tạo assignment vùng mặt giả khi chưa có dữ liệu tương ứng.

### V6.07 — Chuông thông báo

- Thay ký tự chuông bằng icon vector đồng bộ với giao diện.
- Badge riêng hiển thị số lượng chưa đọc.
- Popup có tiêu đề Thông báo.
- Mỗi thông báo có tiêu đề, nội dung và thời gian.
- Khoảng cách giữa các thông báo khoảng 8–10 px.
- Padding mỗi thông báo khoảng 12 px.
- Phân biệt rõ đã đọc và chưa đọc.
- Đường dẫn dài được rút gọn khi hiển thị, có thể xem đầy đủ khi cần.
- Bảo toàn dữ liệu thông báo, trạng thái đã đọc và hành vi khi mở lại ứng dụng.
- Giữ đúng chức năng điều hướng khi người dùng chọn thông báo.

### V6.08 — Phím tắt Giữ/Bỏ

- Space = Giữ ảnh hiện tại hoặc Giữ ảnh bên trái khi so sánh.
- Delete (Del) = Bỏ ảnh hiện tại hoặc Bỏ ảnh bên trái khi so sánh.
- Sử dụng sự kiện Delete chuẩn của Qt/Windows để tương thích các loại bàn phím.
- Hỗ trợ numpad/Fn nếu hệ điều hành gửi sự kiện Delete.
- Không đồng nhất Backspace hoặc dấu thập phân với Delete.
- Không kích hoạt Giữ/Bỏ khi người dùng đang nhập liệu hoặc thao tác ở cửa sổ không liên quan.
- Chặn auto-repeat để tránh giữ phím gây Bỏ hoặc Giữ liên tiếp nhiều ảnh.
- Không kích hoạt nhầm Giữ cả 2.
- Chỉ chuyển ảnh theo hàng đợi Duyệt sau khi lưu quyết định thành công.
- Nếu lưu thất bại, giữ nguyên ảnh đang duyệt.
- Hiển thị phím tắt tương ứng trên nút Giữ/Bỏ.
- Bỏ là quyết định lọc ảnh, không phải xóa file vật lý.

### V6.09 — Font chữ và độ tương phản

- Tăng độ đậm chữ trên nút, tab và tiêu đề.
- Nội dung chính rõ ràng, thông tin phụ có phân cấp hợp lý.
- Sử dụng tỷ lệ tương phản 4,5:1 làm mốc kiểm tra chữ thông thường.
- Đồng bộ font, icon, màu sắc và khoảng cách.
- Kiểm tra các trạng thái normal, hover, focus, selected và disabled.
- Không để chữ bị chìm vào nền, cắt hoặc che khuất nút.
- Kiểm tra bố cục ở Windows scaling 100% và 125% thực tế nếu môi trường hỗ trợ.
- Giữ phong cách nhận diện hiện tại của OTIS.

### V6.10 — Rà soát hiệu lực cài đặt lọc

Giữ nguyên hai mục Thiết lập gu và Quyết định theo gu.

Đọc kỹ source và lập bảng mapping cho toàn bộ cài đặt:

`UI control → validation → persisted value → effective settings → engine consumer → test`

Yêu cầu:

- Mọi cài đặt cho phép chỉnh phải thực sự có hiệu lực trong phạm vi và chế độ được mô tả.
- Giá trị trên giao diện, giá trị được lưu và giá trị engine sử dụng phải nhất quán.
- Khi người dùng thay đổi ngưỡng, source phải sử dụng đúng ngưỡng đó để kiểm tra và đưa ra quyết định.
- Rà soát các điều khiển legacy và các giá trị hardcode có thể ghi đè cài đặt người dùng.
- Cài đặt không có hiệu lực trong chế độ hiện tại phải được giải thích hoặc vô hiệu hóa phù hợp.
- Kiểm tra hiệu lực các quy tắc Giữ/Duyệt/Bỏ.
- Phân biệt rõ Lưu gu và Áp dụng cho phiên hiện tại.
- Kiểm tra lưu, mở lại, đổi gu, lọc mới và lọc lại.
- Thống nhất điều kiện xác minh bằng chứng khi áp dụng cài đặt.
- Nếu bằng chứng không đủ để lọc lại, phải thông báo chính xác.
- Bảo toàn gu tùy chỉnh, quyết định thủ công và snapshot lịch sử.
- Sử dụng fixture phù hợp để chứng minh cài đặt thực sự ảnh hưởng đến hành vi engine.

### V6.12 — Chuyển ảnh Đạt

Kiểm tra chức năng Chuyển ảnh Đạt.

Nếu MOVE hiện đang bị khóa hoặc chưa được phép sử dụng:

- Bỏ lựa chọn MOVE khỏi giao diện.
- Chỉ hiển thị COPY.
- Đảm bảo cài đặt cũ lưu MOVE không khiến luồng này thực hiện MOVE.
- Hiển thị đúng thao tác COPY trước khi xác nhận.
- Bảo toàn cơ chế xác minh nguồn/đích, COPY nền, journal, toast và chuông thông báo.
- Kiểm tra bằng thư mục ảnh thử và đích COPY riêng biệt.

Khoanh vùng chính xác đường đi của `transfer_mode` và các hộp thoại liên quan trước khi sửa.

## 4. Xử lý 7 test FAIL tồn đọng từ V5

Kết quả suite cuối V5: 1.388 PASS, 7 FAIL, 4 SKIP.

Đọc assertion và traceback tại:

`evidence/runs/rev2-source-full-qt-item-lifetime/junit.xml`

Trong thư mục handoff V5.

### B1 — Tag preload: 1 FAIL

Test:

`test_review_evidence_rc2::test_preloaded_tags_keep_their_rows_and_count_edits_once`

Nguyên nhân: cơ chế sắp xếp xóa rồi chèn lại hàng tag khiến `QPersistentModelIndex` mất hiệu lực, `slot.data()` trả về None.

Giải pháp:

- Giữ định danh tag/model ổn định.
- Sắp xếp và ẩn/hiện ở lớp hiển thị.
- Cập nhật hợp đồng test theo yêu cầu V6.
- Giữ đầy đủ assertion về số đếm, chống cộng trùng và bảo toàn lựa chọn.

Xử lý cùng V6.03.

### B2 — Settings concurrent relink: 1 FAIL

Test:

`test_settings_concurrent_relink::test_settings_cannot_replace_evidence_after_other_window_relinks`

Nguyên nhân: test mở lịch sử khi nguồn còn tồn tại nên Relink bị disabled. Sau khi đổi tên thư mục, trạng thái nút không cập nhật và thao tác click không thực hiện relink.

Giải pháp:

- Tái hiện đúng tình huống.
- Sửa luồng kiểm thử để thực sự thực hiện relink.
- Kiểm tra lại theo luồng Lịch sử → Mở → Nối lại nguồn của V6.
- Xác nhận cài đặt hoặc bằng chứng cũ không ghi đè dữ liệu nguồn mới khi hai cửa sổ thao tác đồng thời.

### B3 — Bảo toàn ảnh đã Giữ: 4 FAIL

Test:

`test_033_representative_source::test_unavailable_source_cannot_replace_previous_keep_lock`

Các trường hợp: `pair`, `stale`, `unreadable`, `history_mismatch`.

Nguyên nhân khả dĩ: fixture tạo ảnh A/B thiếu bằng chứng nhận diện hợp lệ. `eye_status` mặc định UNAVAILABLE, khiến ảnh A bị FACE_CHECK_UNAVAILABLE và chuyển thành technical.

Trong logs, override Giữ của A vẫn còn và việc chọn B làm đại diện đã bị từ chối, nhưng assertion yêu cầu một ảnh có disposition keep bị FAIL.

Giải pháp:

- Tạo fixture A có bằng chứng hợp lệ.
- Xác nhận A thực sự có disposition keep trước khi tạo lỗi.
- Chỉ làm ảnh B không hợp lệ.
- Kiểm tra A giữ nguyên quyết định, B không chiếm đại diện.
- Kiểm cả dữ liệu runtime và snapshot đã lưu.
- Nếu vẫn FAIL, phân tích và sửa đúng nguyên nhân trong production.

### B4 — Face crop landmark: 1 FAIL

Test:

`test_p0_cropped_landmarks::test_each_located_face_measured_on_its_crop_and_mapped_back`

Nguyên nhân khả dĩ:

- FakeDetector chỉ có hai câu trả lời.
- Source hiện gọi hai crop và một lượt toàn frame.
- Lần gọi thứ ba có thể gây IndexError, khiến kết quả không có `face_observations`.
- Test cũ còn phụ thuộc thứ tự vùng mặt trong khi source sắp xếp theo diện tích.

Giải pháp:

- Tái hiện và xác nhận diagnostics.
- Điều chỉnh FakeDetector đúng hợp đồng gọi hiện tại.
- Đối chiếu vùng mặt theo tọa độ tương ứng thay vì phụ thuộc thứ tự.
- Giữ assertion về đo từng crop và ánh xạ tọa độ về ảnh gốc.

Các nguyên nhân trên được xác định qua đọc source và assertion. Phải kiểm chứng lại bằng thực nghiệm trước khi kết luận cuối cùng.

Không sửa test chỉ để làm kết quả xanh. Nếu phát hiện nguyên nhân khác, cập nhật plan và giải pháp theo bằng chứng thực tế.
