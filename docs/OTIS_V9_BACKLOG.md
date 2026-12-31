# OTIS V9 · Sổ đề xuất và quyết định

Cập nhật 31/12/2026 · Nhánh `v9/update` · Mốc đã push và đóng gói `47b0421`.

**Điểm tiếp tục:** Đợt 1 đã có mã cục bộ và kiểm thử. EXE tại `47b0421` chưa chứa tối ưu thumbnail. Còn phải đo trên giao diện thật và đối chiếu kết quả trước khi kết luận. Đợt 1B/phương án C đã dừng theo quyết định của chủ dự án và không còn mã chạy. Đợt 2 đã bắt đầu ở PERF-01. Chưa thay đổi cách xét khuôn mặt.

File này giữ các đề xuất qua nhiều đợt. Khi bắt đầu một đợt, chọn mã bên dưới, lập kế hoạch chi tiết riêng trong [thư mục kế hoạch](superpowers/plans/), rồi cập nhật trạng thái và liên kết bằng chứng tại đây. “Đề xuất” chưa có nghĩa là chủ dự án đã duyệt triển khai.

## 1. Điều kiện chung của mọi tối ưu

- Giữ nguyên kết quả lọc. Dùng cùng tập ảnh, cấu hình, phiên bản mô hình và chế độ xác thực khi so A/B. Đo riêng lần đầu, lần dùng lại cache và Lọc lại.
- So từng ID ở Đạt, Duyệt, Bỏ và Dự phòng, ảnh đại diện, quan hệ nhóm, điểm, lý do, lựa chọn tay, nguồn ghép và danh sách tệp COPY. So cả thứ tự hiển thị khi liên quan. Tổng số ảnh giống nhau chưa đủ.
- Không hạ độ phân giải đầu vào AI, đổi ngưỡng, bỏ kiểm tra nguồn hoặc dùng thumbnail màn hình thay dữ liệu phân tích. Nếu có khác biệt chưa giải thích được, giữ đường xử lý cũ.
- Ưu tiên cache hợp lệ và mẫu nhỏ. Tách kết quả kiểm thử, thời gian thực đo, nghiệm thu GUI, EXE và hiệu quả album. Chưa đo thì ghi `NOT_TESTED`. Chỉ chạy lại toàn album nếu kế hoạch của đợt có yêu cầu.

## 2. Hiệu năng đợt 1 · Duyệt ảnh và lịch sử

| Mã | Trạng thái | Nội dung cần nhớ |
|---|---|---|
| PERF-05 | Mã cục bộ | Cache ảnh đã giải mã từ 24 MiB cố định sang các mức 64/128/256/384 MiB, giảm theo RAM khả dụng, sàn 24 MiB và tối đa 512 ảnh. Kiểm tra RAM khi lọc và duyệt cùng lúc. |
| PERF-06 | Mã cục bộ | Hai luồng nền đọc PNG bằng QImageReader. Chỉ nhận kết quả còn khớp thẻ và nội dung. Phương án chuyển nguyên QImage.fromData sang luồng nền từng làm tổng thời gian tăng. |
| PERF-07 | Mã cục bộ | Ưu tiên vùng đang xem, tải trước tối đa 32 PNG có sẵn theo hướng cuộn sau 65 ms. Không đọc trước RAW. Kiểm tra khi đảo chiều, kéo xa, đổi tab và đổi phiên. |
| PERF-09 | Mã cục bộ | Mở lịch sử theo lô tối đa 8 thẻ, đồng thời tối đa 2 lần đọc có xác thực. Theo dõi kết quả vẽ từng phần, hủy việc ngoài vùng nhìn. Cần đo thời gian hiện ảnh đầu và đầy màn hình. |
| PERF-08 | Đề xuất dự phòng | Thử ảnh nhỏ khi cuộn, thay bằng ảnh rõ khi dừng nếu còn nhiều ô trống. Tách khỏi dữ liệu AI. Chỉ cân nhắc sau nghiệm thu bốn mục trên. |

**Bằng chứng hiện có.** 106 bài đạt, Qt offscreen. Với 64 PNG tổng hợp 512 × 341, trung vị 5 lượt màu phẳng, tải đầu 112,88 → 78,39 ms và đọc ngược 42,73 → 0,51 ms. Với ảnh nhiễu, trung vị 3 lượt tương ứng 195,72 → 126,89 ms và 75,95 → 0,57 ms. Cache giữ 36 → 64 ảnh. Các phép đo này không cho biết tốc độ cuộn hoặc tốc độ phân tích RAW thực tế.

**Chờ nghiệm thu.** Cuộn thật, độ trễ khi đổi tab, RAM đỉnh, thời gian mở lịch sử từ đầu đến cuối, EXE mới và đối chiếu toàn album đều `NOT_TESTED`. Xem [kế hoạch đang dùng](superpowers/plans/2026-12-30-otis-smooth-ui-review-copy/00-README.md), [tiến độ](superpowers/plans/2026-12-30-otis-smooth-ui-review-copy/PROGRESS.md) và [QA](superpowers/plans/2026-12-30-otis-smooth-ui-review-copy/QA-MANIFEST.md).

## 3. Hiệu năng đợt 2 · Đang thực hiện PERF-01

| Thứ tự | Mã | Hướng thử | Cách quyết định |
|---|---|---|---|
| 1 | PERF-01 | Lọc lại và Thử gu. Đo phần tính lại khi chỉ đổi tỷ lệ Đạt, hạn mức tư thế, Duyệt hoặc độ nhạy. Tìm lý do bỏ cache, tái sử dụng kết quả không phụ thuộc thông số vừa đổi. | So với tính lại đầy đủ, kể cả khi thiếu cache. Dưới 10 giây cho 576 ảnh khi chỉ đổi tỷ lệ là mục tiêu thử, chưa đạt kiểm chứng. |
| 2 | PERF-02 | Đếm lần giải mã RAW theo ảnh và mục đích. Kiểm tra cơ chế chia sẻ khung hình sẵn có trước khi kéo dài thời gian giữ trong RAM. | Chỉ chia sẻ khi thông số giải mã, pixel, hướng và nguồn khớp. Đo RAM đỉnh, số lần đọc thật và thời gian chờ. |
| 3 | PERF-03 | Chuẩn bị đặc trưng độc lập trong khi các ảnh khác còn phân tích. Kiểm tra phần đã xử lý cuốn chiếu để tránh làm trùng. | Chốt quyết định toàn album sau khi đủ dữ liệu. So cả thứ tự khi lịch chạy thay đổi và khi hủy. |
| 4 | PERF-04 | Tách chi phí kiểm cuối, ghi checkpoint, chuyển đổi và lưu SQLite. Đã có lô 32 bản ghi. Thử tránh ghi lại phần giống hệt. | Không giảm mức xác thực. Kiểm tra hủy, nối lại, nguồn đổi và lỗi ghi. |

- PERF-02 lọc mới 576 RAW, bật Boost và tắt xác thực. Một cặp đo giảm từ 573,135 xuống 538,608 giây. Khớp 576 quyết định và PNG, giữ nguyên 247 lượt giải mã cảm biến. Số tiến trình và thông tin chẩn đoán có khác biệt. 149 kiểm thử đạt. [Chi tiết](superpowers/plans/2026-12-31-otis-performance-phase2.md).

**Mốc tham khảo cũ.** [Lọc lại 576 ảnh](superpowers/plans/2026-12-30-otis-menu-settings-transfer/PROGRESS.md) mất 62,36 giây khi tắt xác thực, trong đó 50,80 giây gom nhóm và phân bổ. Bật xác thực mất 90,14 giây. Ba lượt phân tích mới 576 RAW trên các bản cũ mất 433–490 giây, riêng kiểm cuối 17–23 giây và chốt nhóm 47–58 giây. Cần đo lại trên bản dùng để so sánh. Không cộng thời gian của các luồng song song.

### 2026-12-31 · PERF-01 baseline

Đã đo trên 576 RAW tắt Xác thực ảnh. Thử gu khi đổi khoảng Đạt mất 5,24 → 4,04 giây. Lọc lại đầy đủ mất 68,05 → 62,80 giây. Khớp 576/576 ở cả bốn ca. [Phương pháp và giới hạn](superpowers/plans/2026-12-31-otis-performance-phase2.md).

## 4. Đợt 1B · Ảnh đi bàn và chủ thể trong vùng nét · DỪNG

Phần này chỉ giữ lại bằng chứng lịch sử để không mất đề xuất cũ. Theo quyết định ngày 31/12/2026, không tiếp tục thử nghiệm hoặc đưa phương án C/1B vào mã sản phẩm. Các công cụ thử nghiệm và plan riêng đã được gỡ khỏi working tree. Không dùng các con số bên dưới làm tiêu chí cho đợt 2.

### 2026-12-31 — Phương án C shadow

Đã chạy phương án C trên snapshot RAW_ONLY 576 ảnh bằng `tools/subject_review.py`. C dùng vị trí tương đối trong khung, độ nét tương đối và khoảng cách tới cả bốn mép. Không dùng `face_width_px` sau crop. Kết quả giữ nguyên phân bố 434/95/47 nhưng có 8 ca đổi quyết định. Hai ca đổi quyết định không có mặt bị loại khỏi `subject_context`, vì vậy chưa bật mặc định. Xem báo cáo riêng `OTIS_QC_20261231/PHUONG_AN_C_20261231.md` và progress `docs/superpowers/plans/2026-12-31-otis-subject-review/PROGRESS.md`.

Đo chi phí 1B cho thấy path hiện tại có 207 ảnh và 458 lượt mặt cần detail. Oracle theo context giảm còn 138 ảnh và 228 lượt, tiết kiệm 69 lần RAW và 230 crop. Mẫu 5 RAW đo trung bình 1,112 giây decode và 0,356 giây inference, tương đương khoảng 159 giây CPU theo quy đổi tuyến tính. Đây là trần oracle vì context xuất hiện sau detail, chưa phải tối ưu có thể bật.

Pre-gate preview-only đã chạy production trên 576 RAW với `verify_images=False`. Run control 1306,910 giây, gate sau sửa 1302,979 giây, giảm 0,30%. Gate bỏ 29 mặt, nhưng bỏ nhầm 8/381 subject cần detail, recall 97,9003%, và làm 26 ảnh đổi hành động. Chưa đạt điều kiện an toàn, giữ cờ thử nghiệm tắt mặc định.

**Giả thuyết cần thử.** Người ngoài nhóm có thể đứng gần máy và bị mờ, hoặc ở xa nhưng vẫn nét. Không lấy mặt lớn nhất làm chuẩn. Đo khoảng cách từ hộp mặt tới cả bốn mép. Dùng độ nét cục bộ trên JPEG hoặc ảnh xem trước, so với các mặt có kích thước tương đương. Ước lượng khoảng cách tương đối từ bề rộng mặt so với trung vị nhóm chính, kiểm tra thêm vai và tư thế nếu có sẵn trước bước đọc sâu. Không suy ra số mét. Mặt nhỏ, quay nghiêng, sát mép hoặc thiếu số đo riêng lẻ chưa đủ để loại.

Tách việc giữ vị trí người để nhận diện nhóm khỏi việc có cần đọc RAW sâu cho người đó. Thử song song với luồng chuẩn, chỉ ghi dự đoán. Không bỏ qua cả khung RAW nếu tác vụ khác còn cần. So với nhãn người dùng và kết quả chuẩn, nhất là chủ thể thật bị mất nét hoặc nhắm mắt. Chỉ mở rộng ngoài ảnh bàn sau khi kiểm chứng.

**Ý kiến chủ dự án.** Người ở bàn khác có thể bị mờ do máy lấy nét vào chủ thể chính. Đọc RAW để xét sâu từng mặt có thể tốn thời gian và làm người ngoài nhóm ảnh hưởng đánh giá nhắm mắt. Muốn tận dụng JPEG, độ nét và dấu hiệu ảnh bàn. Có thể mở rộng sang sân khấu, gia đình, đón khách và ảnh đông người nếu thử nghiệm chứng minh khả thi.

**Quyết định hiện tại: giữ nguyên xử lý RAW.** Một nhật ký 576 RAW có 247 lượt giải mã cảm biến. Chưa thể quy tất cả cho khuôn mặt. Một lần giải mã có thể phục vụ nhiều tác vụ. Hiện bước đo lại mặt xảy ra trước khi có đầy đủ bằng chứng xác định ảnh bàn. Không giả định có thể dùng nhãn cuối để quyết định ở bước đầu.

| Phép thử trên 80 bản ghi đã lưu, 3 ảnh được nhận diện là ảnh bàn | Kết quả |
|---|---|
| Loại mọi quan sát SOURCE_CROP | 3/3 ảnh mất nhận diện bàn. Loại phương án này. |
| Chỉ loại quan sát SOURCE_CROP có độ nét dưới 50% mặt nét nhất của ảnh | 1/3 ảnh mất nhận diện bàn. Loại cả 5 mặt mang nhãn SUBJECT trên ảnh bàn và 14 mặt trên ảnh khác. Không áp dụng ngưỡng này. |

Đây là mô phỏng trên số đo **sau** xử lý. Chưa có đối chứng JPEG trước khi đọc RAW hoặc nhãn chủ thể do người xác nhận. Chưa chứng minh lỗi nhắm mắt sai hay mức tiết kiệm thời gian.

**Hướng thử tiếp.** Ghi riêng bằng chứng có sẵn trước khi đọc RAW. Đối chiếu độ nét tương đối, kích thước, vị trí, nhóm người, hướng mặt và độ chắc chắn. Phân biệt chủ thể, người chưa chắc chắn và hậu cảnh. Luôn giữ đường xét sâu cho trường hợp không chắc chắn. Đo riêng số lần đọc RAW tránh được, số vùng mặt xét lại, chủ thể bị bỏ sót và thay đổi quyết định cuối. Chỉ triển khai nếu đủ bằng chứng an toàn và tiết kiệm thực.

## 5. Quyết định QC đêm 31/12

Các mã có dấu gạch nối dưới đây thuộc báo cáo đêm, khác bộ yêu cầu Studio QC01–QC13. Nguồn chi tiết nằm ngoài Git tại `../OTIS_QC_20261231/BAO_CAO.md` tính từ gốc kho. [Tiến độ QC Studio](superpowers/plans/2026-12-29-otis-studio-qc1/PROGRESS.md) lưu bối cảnh trước khi chủ dự án phân loại lại.

| Mã | Quyết định | Khi nào cần xem lại |
|---|---|---|
| QC-09 | Đã sửa ở 47b0421 | Thận trọng tra trạng thái thật của ảnh đại diện sau phân bổ và lựa chọn tay. Kiểm lại khi mở lịch sử. |
| QC-06 | Chủ dự án bỏ qua | Mục tiêu tỷ lệ không có số ảnh nguyên trên tập nhỏ. Footer B không thay đổi thuật toán. |
| QC-13 | Đóng theo chủ đích thiết kế | Giữ màu Đạt #21E691, Duyệt #FFCA28, Bỏ #FF5C68, Dự phòng #55ACFF. SVG và kiểm thử màu cũ có thể cần đồng bộ riêng. |
| QC-01 | Phòng ngừa, chưa duyệt sửa | JPG và RAW trùng tên nhưng khác buổi hoặc máy. Kiểm tra giờ chụp, cảnh báo cặp nghi vấn. |
| QC-05 | Ngoài phạm vi sửa hiện tại | COPY có xác thực bị ngắt rồi đổi Giữ/Bỏ. Đối chiếu ID trong kế hoạch, báo phần đã chép và còn chờ trước khi xác nhận. COPY tắt xác thực bị chặn tiếp tục trong ca đã thử. |
| QC-02 | Tạm hoãn | Chỉ RAW xuất kèm ảnh độc lập trùng tên. |
| QC-03 | Tạm hoãn | Ảnh độc lập có thẻ nhưng bị chặn COPY khi trùng tên. |
| QC-04 | Tạm hoãn | Thiếu thẻ ảnh độc lập khi cặp hai gốc lệch giờ. |
| QC-07 | Tạm hoãn | Phục hồi kế hoạch có thời gian sửa trước năm 1970. |
| QC-08 | Tạm hoãn | Đường dẫn Unicode khác nhau bị gộp, giao nhầm RAW/XMP. |
| QC-10 | Tạm hoãn | Nối lại hai gốc lồng nhau rồi bị chặn COPY. |
| QC-11 | Tạm hoãn | Nội dung đổi nhưng kích thước và thời gian sửa giữ nguyên, phân tích dùng dấu kiểm cũ. |
| QC-12 | Tạm hoãn | Ảnh hỏng trong lúc phân tích vẫn có thumbnail cũ. Kiểm tra ảnh trả về muộn ở đợt 1 không giải quyết toàn bộ lỗi này. |

Ưu tiên trên dựa vào quy trình chép nguyên trạng từ thẻ, chủ yếu JPG/RAW, nguồn và vị trí ổn định. Khi thay đổi quy trình cần đánh giá lại các mục tạm hoãn.

## 6. Giao diện đã duyệt và đã đóng gói tại 47b0421

| Hạng mục | Quyết định cần giữ |
|---|---|
| UI-01 đến UI-07 | Ẩn phiên bản thuật toán và mã nội bộ trong lời giải thích, lỗi gu, lọc lại và học gu. Giữ thông tin chẩn đoán cho DEV. |
| UI-08 | Footer B. Ví dụ “Đã lọc 1.000 ảnh · Tỷ lệ Đạt 30% · Mục tiêu 25–30%”. Không lặp số đếm từng tab. Giữ tiến trình, cảnh báo quét, hủy và lỗi lưu. |
| UI-09 đến UI-19 | Rút gọn Thiết lập gu, dùng “Giới hạn ảnh Đạt”, “Cách chọn ảnh đại diện” và hướng dẫn Thử/Lưu gu. |
| UI-20 đến UI-25 | Giải thích lý do giữ, bỏ, dự phòng bằng ngôn ngữ người dùng. |
| UI-26 đến UI-32 | Việt hóa lỗi cài đặt, dữ liệu phân tích, thư mục nguồn và bộ nhớ đệm. |
| Nhật ký | Bỏ “Kiểm tra lỗi…” và “Lưu báo cáo lỗi” khỏi menu Cài đặt lọc. Cài đặt chung hiển thị tên thư mục cuối, loại lượt và giờ. Không hiện đường dẫn đầy đủ hoặc mã. Thiếu liên kết thì ghi “Chưa rõ thư mục”. |

169 bài kiểm tra liên quan đã đạt trước đợt hiệu năng. Gói DEV đã xác minh nội dung và điều kiện bật Lọc nhiều thư mục. Nghiệm thu GUI thật và tái hiện chính xác hộp lỗi gu chủ dự án từng thấy vẫn `NOT_TESTED`.

## 7. Khi mở một đợt mới

Ghi ngày, mã đề xuất, commit gốc, trường hợp chậm hoặc sai, số đo ban đầu, tiêu chí giữ kết quả, liên kết kế hoạch và bằng chứng. Sau thử nghiệm ghi rõ **giữ / loại / hoãn**, lý do, phạm vi đã kiểm, phần chưa kiểm và bản build chứa thay đổi nếu có.

Ghi chú 31/12/2026: chủ dự án đã dừng 1B/phương án C. Các công cụ thử nghiệm và pre-gate đã được gỡ khỏi working tree, kết quả chỉ còn trong báo cáo lịch sử.

**31/12/2026 · Shadow triage 576 RAW · Loại**. Mốc 9d0424a. [Kế hoạch và điều kiện giữ](superpowers/plans/2026-12-31-otis-performance-phase2.md#shadow-triage-576-raw--31122026). Cắt theo nhóm chỉ tránh được 4 lần đọc cảm biến ở ngưỡng 5 giây, 80 bit và hai ảnh bảo vệ. Thử dùng JPEG nhúng thay 225 lần đọc cảm biến giảm 9,34% thời gian, dưới ngưỡng 10%, thay 9/172 ảnh giữ và giảm số cảnh có đại diện từ 165 xuống 164. Số chuỗi có đại diện phụ thuộc cách chia nhóm. Giữ nguyên sản phẩm. Chưa đo 5.000 RAW, chưa có bản build chứa thử nghiệm.

**31/12/2026 · Tối ưu giữ nguyên kết quả · Giữ**. Mốc 9d0424a. [Kế hoạch và số đo](superpowers/plans/2026-12-31-otis-performance-phase2.md#results-for-unchanged-output--31122026). Giảm phần tính dư trên vùng mặt, bộ đệm JPEG và chi phí xử lý thumbnail, hạn mức. 576/576 kết quả giữ nguyên. Đo chốt nhóm giảm trung bình 2,43 giây. Chưa chứng minh tăng tốc đáng kể toàn lượt. SFace vẫn đọc lại 52 preview theo cơ chế kiểm nguồn hiện hành. Chưa build hoặc đo 5.000 RAW.
