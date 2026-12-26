# OTIS • Đo tốc độ lọc 576 RAW và khả năng dùng máy trong lúc lọc

[Hợp đồng v1.1](../../../engineering-contract/00-START-HERE.md) · đã đọc AGENTS.md, 00–07 · `PLAN_CONTRACT_ACK=v1.1` · D001–D016 · `NO_BUILD`
Chủ máy chạy toàn bộ giao diện và album. AI soạn kế hoạch và đọc dữ liệu sau khi có kết quả. [Phép đo và điều kiện kết luận](QA-MANIFEST.md) · [Phiếu điền](PHIEU-DO.txt) · [Tiến độ và phạm vi](PROGRESS.md)

**Việc cần làm ngay chỉ gồm A1 rồi B1, dự trù 20–25 phút.** Cùng một thư mục 576 ARW, hai lần Phân tích mới. A1 tắt tăng tốc, B1 bật tăng tốc. Sau B1 dừng và gửi tên hai tệp nhật ký cùng cảm nhận dùng máy. Nếu A1 sai nguồn, thiếu nhật ký hoặc lỗi thì dừng ở A1. Không mất thêm một lượt chỉ để lấy ảnh chụp màn hình.

## 1. Cần biết gì sau khi chạy?

| Câu hỏi | Bằng chứng đủ để trả lời |
|---|---|
| Bật tăng tốc có đáng dùng trên máy này? | Thời gian từ bấm tới hiện kết quả, mức khựng khi dùng máy, bộ nhớ còn trống và lỗi. Hai lượt để sàng lọc, đảo thứ tự để xác nhận. |
| Chậm trước hay sau khi máy đã đọc đủ ảnh? | Tách thời gian trước kiểm tra cuối, kiểm tra cuối, gom nhóm và chọn, lưu và hiển thị. |
| Còn thiếu bao nhiêu để đạt 2 ảnh/giây? | 576 / số giây cả lượt. Cần xong trong **288 giây, tức 4 phút 48 giây**. Mốc 1,5 ảnh/giây là 6 phút 24 giây. |
| Thêm lane có giúp máy mạnh hơn? | Lane là một vị trí xử lý ảnh đồng thời. Phải thay riêng số lane và giữ các tham số còn lại cố định. Xem phần kỹ thuật sau khi có A1/B1. |
| Có đổi ảnh được chọn? | Kiểm số lượng ngay trên màn hình. Để kết luận giống hoàn toàn phải so từng ảnh giữa hai phiên đã lưu. |

Mục tiêu 70% tính trên tổng CPU của máy khi bật tăng tốc. Dùng thêm Notepad để kiểm tra khả năng làm việc thật. CPU đạt 70% mà máy khựng hoặc lọc lâu hơn vẫn là kết quả bất lợi. Mức 30% còn lại là kỳ vọng, Windows có thể phân bổ khác nhau từng lúc.

## 2. Chuẩn bị một lần, khoảng 3 phút

1. Chọn lúc không cần giao ảnh gấp. Lưu việc đang làm. Nếu đang có phiên OTIS dở, hoàn tất hoặc lưu phiên trước. Giữ nguyên ảnh gốc, thứ tự, tên, ổ đĩa, thư mục, các phiên và cache cũ. Phân tích mới sẽ tạo dữ liệu phiên và có thể thay đổi phiên đang hiện. Chỉ dùng bộ kiểm thử đã nêu.
2. Cắm nguồn nếu dùng laptop. Không đổi chế độ nguồn giữa các lượt. Đợi sao chép ảnh, xuất Lightroom, đồng bộ nặng và cập nhật Windows hoàn tất. Giữ phần mềm bảo vệ hoạt động. Không cần khởi động lại Windows, xóa cache, cài phần mềm hay đổi ưu tiên tiến trình.
3. Mở [phiếu đo](PHIEU-DO.txt), dùng **Save As / Lưu thành** một bản trong Documents, ví dụ `OTIS-576-may1.txt`. Ghi ngày, múi giờ, tên máy tự đặt, CPU, số nhân/luồng, RAM và loại ổ chứa ảnh nếu biết. Có thể xem bằng **Ctrl + Shift + Esc → Hiệu suất / Performance → CPU, Memory, Disk**. Không rõ thì ghi `?`. Ghi nếu ảnh ở ổ USB, NAS hoặc thư mục đồng bộ.
4. Mở sẵn một cửa sổ Notepad trống để gõ thử. Giữ Task Manager ở cùng trạng thái ở cả hai lượt. Chờ khoảng 60 giây để máy ổn định. Ghi CPU toàn máy và RAM khả dụng trước lượt. Nếu máy vẫn đang làm việc nặng, đợi hoặc ghi rõ tác vụ đang chạy. Không quay video màn hình trong phép so này.
5. Mở File Explorer, dán `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING` vào thanh địa chỉ rồi nhấn Enter. Nhấp đúp **run_source.cmd**. Giữ cửa sổ dòng lệnh mở cùng OTIS. Tất cả lượt dùng đúng tệp này. Bản EXE cũ có thể dùng cách phân bổ CPU khác. Nếu có lỗi khi mở, ghi thông báo rồi dừng. Đừng tự cài thêm gói.
6. Chụp lại **Cài đặt chung** và cấu hình gu ban đầu để khôi phục sau khi đo. Ở **Cài đặt lọc**, kiểm tra gu **OTIS mặc định** và **Ít duyệt**. Vào **Thiết lập gu…** hoặc **Quyết định theo gu…** để xem **Thu gọn theo cụm nội dung** và **Mục tiêu 25–30% ảnh Đạt**. Mốc cần so dùng cả hai. Nếu cấu hình đang dùng khác, giữ nguyên gu đã lưu, ghi khác biệt để phân tích riêng. Nếu thu gọn theo cụm bị tắt có thể thiếu nhật ký chi tiết, kiểm tra sau A1 trước khi tiếp tục. Giữ nguyên toàn bộ lựa chọn ảnh, biến thể, ngân sách và ngưỡng giữa các lượt.
7. Nhấn **Win + R**, dán `%LOCALAPPDATA%\OTIS_CULLING\diagnostics` rồi Enter. Chọn Details / Chi tiết, bật hiện phần mở rộng tên tệp, xếp theo **Date modified / Ngày sửa đổi** mới nhất trước. Ghi tên tệp chính gần nhất hiện có để phân biệt tệp mới. Thư mục chưa tồn tại thì kiểm tra lại sau A1.

## 3. Thực hiện từng lượt theo đúng thứ tự

| Lượt | Tối ưu hiệu năng tự động | Tăng tốc lọc ảnh | Khi thực hiện |
|---|---|---|---|
| A1 | Bật | **Tắt** | Đầu tiên. Lấy mốc trên bản nguồn hiện tại. |
| B1 | Bật | **Bật** | Sau khi thấy tệp của A1. Dừng tại đây để kiểm tra dữ liệu. |
| B2 | Bật | **Bật** | Đợt xác nhận nếu cần. Đóng rồi mở ứng dụng dù cài đặt giống B1. |
| A2 | Bật | **Tắt** | Ngay sau B2 để đảo thứ tự. |

**Trước khi bấm**

1. Với lượt đầu dùng cửa sổ vừa mở. Từ lượt sau, đóng OTIS bình thường, chờ cửa sổ dòng lệnh của lượt trước kết thúc và máy ổn định khoảng 60 giây, rồi mở lại cùng `run_source.cmd`. Mỗi lúc chỉ chạy một OTIS.
2. Mở **Cài đặt chung**. Bật **Tối ưu hiệu năng tự động**. Chỉnh **Tăng tốc lọc ảnh (mục tiêu khoảng 70% CPU)** theo bảng. Bấm **Lưu**, mở lại để xác nhận, rồi đóng hộp cài đặt. Nếu thiếu ô này, dừng và ghi đường dẫn bản đang dùng.
3. Chọn **Chỉ RAW**. Bấm **Duyệt thư mục…** hoặc biểu tượng thư mục trên thanh nguồn, chọn `%USERPROFILE%\Desktop\mcp-workspace\[dataset] file`. Kiểm tra đúng đường dẫn ngay cả khi app nhớ nguồn cũ. Đợi tác vụ mở phiên trước hoàn tất. Không đổi ảnh, không bật lọc vùng riêng, không chuyển ảnh.
4. Chuẩn bị đồng hồ trên điện thoại nếu tiện. Ghi giờ địa phương đến giây, ví dụ `14:03:20`. Bấm **Cài đặt lọc → Phân tích mới · Không dùng cache/lựa chọn cũ** và bắt đầu bấm giờ cùng lúc. Bỏ qua các lệnh Lọc lại, Tiếp tục và Phân tích thường vì chúng có thể dùng dữ liệu trước. Nếu mục bị mờ, kiểm tra nguồn và chờ ứng dụng sẵn sàng. Đừng bấm lặp.

**Trong khi lọc**

5. Để máy yên, thực hiện cùng một bài thử nhẹ ở cả A và B. Khi thấy tiến độ gần **144, 288 và 432 trên 576**, nhìn Task Manager một lần, ghi nhanh CPU toàn máy, RAM khả dụng (GB), mức hoạt động ổ chứa ảnh (%) nếu tiện. Có thể dùng mốc 25%, 50%, 75%. Nếu không có tiến độ tương ứng, dùng phút thứ 2, 4, 6 kể từ lúc bấm, ghi mốc thực tế. Nếu đã xong thì bỏ qua. Lỡ một mốc cứ để trống. Nhật ký là nguồn chính.
6. Ở **mốc đầu và mốc thứ ba**, Alt+Tab sang Notepad, gõ `OTIS 123456789` rồi Alt+Tab về. Ghi điểm theo cảm giác. Cùng thao tác, cùng số lần ở mọi lượt. Nếu không làm được bài thử thì ghi `N/A`. Không tự chấm 0 khi chưa thử.

| Điểm | Trải nghiệm |
|---|---|
| 0 | Đổi cửa sổ và hiện chữ ngay như lúc rảnh. |
| 1 | Hơi trễ, vẫn gõ liên tục thoải mái. |
| 2 | Chữ hiện thành đợt hoặc phải đợi khoảng 1–3 giây để đổi cửa sổ. |
| 3 | Nhiều lần đợi trên 3 giây, ứng dụng đứng hoặc khó làm việc tiếp. |

7. Nếu thấy **576/576** nhưng vẫn đang xử lý, có thể ghi thêm giờ ở mốc này. **Tiếp tục bấm giờ đến khi giao diện hiện kết quả cuối và hết trạng thái đang lọc.** Đây là chỗ dễ bỏ sót gần hai phút. Mốc 576/576 chỉ là quan sát, ranh giới các khâu lấy từ nhật ký.

**Ngay sau khi xong**

8. Dừng đồng hồ, ghi giờ kết thúc, thời gian gần đúng, tổng ảnh, các số đếm đúng nhãn trên màn hình và thông báo lỗi nếu có. Chụp phần thống kê cuối, tránh ảnh mặt và tên khách nếu cần. Ghi riêng Dự phòng nếu thấy. Một số nhóm đã bao gồm Dự phòng, tránh cộng lần nữa.
9. Làm theo mục 4 để ghi đúng tên nhật ký **trước lượt kế tiếp**. Đóng ứng dụng bình thường khi đã xong. Nếu tạm dừng hoặc kết thúc cả đợt, khôi phục các cài đặt ban đầu đã chụp và lưu. Giữ nguyên phiên đo, dữ liệu và các tệp nhật ký để đối chiếu sau.

## 4. Xác định đúng nhật ký trong khoảng 30 giây

1. Trở lại `%LOCALAPPDATA%\OTIS_CULLING\diagnostics` và nhấn **F5**. Tìm tệp mới có giờ sửa khớp lượt vừa xong. Tên chính có dạng **v9-** rồi **32 ký tự chữ số hoặc a đến f** rồi **.jsonl**. Loại các tên chứa `.face.`, `refilter` và tệp kết thúc bằng `.log`. Đừng mở tệp lớn trong khi đang lọc.
2. Dùng **Shift + chuột phải → Copy as path / Sao chép dưới dạng đường dẫn** rồi dán nguyên đường dẫn vào dòng của lượt đó. Hai lượt phải có hai tên khác nhau. Không đổi tên tệp gốc. Nếu có nhiều tệp cùng giờ, ghi các tên nghi ngờ kèm thời gian. Không chọn bừa tệp mới nhất.
3. Muốn đọc tiếng Việt sau khi lượt đã kết thúc, vào **Cài đặt chung → Tạo và mở nhật ký lọc ảnh…**. Đối chiếu thời gian và phần mã cuối với tệp vừa ghi. Bản dễ đọc là tùy chọn. File JSONL gốc giữ các mốc cần để phân tích CPU và từng khâu.
4. Nếu khó thấy phần mở rộng, có thể mở PowerShell **sau khi lọc xong** và dán đoạn chỉ đọc này để hiện sáu tệp chính mới nhất. Không cần quyền quản trị.

```powershell
Get-ChildItem -LiteralPath "$env:LOCALAPPDATA\OTIS_CULLING\diagnostics" -File |
    Where-Object { $_.Name -match '^v9-[0-9a-f]{32}\.jsonl$' } |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 6 LastWriteTime, Length, Name |
    Format-List
```

## 5. Khi nào dừng và gửi gì?

- **A1 có lỗi, thiếu tệp mới, số ảnh khác 576, nguồn sai hoặc chạy nhầm Lọc lại** → ghi mã lượt, giờ và thông báo, dừng kiểm tra nguyên nhân trước B1. Giữ tệp dở. Nếu đã bấm nhầm, giữ bằng chứng và ghi lượt đó là không hợp lệ.
- **Máy gần treo, cảnh báo thiếu bộ nhớ, điểm 3 lặp lại hoặc RAM khả dụng dưới khoảng 1 GB liên tục 30 giây kèm khựng** → ưu tiên lưu việc khác, dùng nút dừng/hủy trong OTIS khi có thể, chờ xử lý xong. Ghi lúc xảy ra, số ảnh đạt tới và trạng thái sau hủy. Đây là ngưỡng thận trọng cho thử nghiệm. CPU vượt 70% trong một khoảnh khắc chưa đủ để dừng.
- **Tiến độ đứng lâu** → ghi giờ, dòng trạng thái và hoạt động CPU/đĩa. Đoạn cuối cũ từng mất khoảng 112 giây. Nếu 5 phút không thay đổi, chụp thông báo và ghi mức đáp ứng. Tránh ép tắt, xóa tệp hay tự chạy lại nhiều lần.
- **Sau A1 và B1** → gửi nội dung phiếu, hoặc chỉ cần dán hai dòng mẫu dưới đây. Trên máy này chỉ cần tên tệp đầy đủ. Nếu lưu nơi khác hãy thêm đường dẫn. Không cần gửi ảnh RAW, toàn bộ thư mục AppData hay cơ sở dữ liệu. Nhật ký có thể chứa thông tin riêng về ảnh và đường dẫn, ưu tiên đọc tại máy.

```text
Máy / ổ ảnh / gu / tác vụ nền = ...
A1 tắt | giờ bắt đầu–kết thúc ... | v9-....jsonl | .../576 | điểm gõ .../... | lỗi hoặc bất thường ...
B1 bật | giờ bắt đầu–kết thúc ... | v9-....jsonl | .../576 | điểm gõ .../... | lỗi hoặc bất thường ...
```

**Nếu có khoảng 40–50 phút cho cả bốn lượt**, có thể chạy luôn B2 → A2 khi hai lượt đầu hoàn tất, tệp đầy đủ, thống kê phù hợp, không có bất thường. Chạy cùng điều kiện. Nếu B1 chậm hơn vẫn giữ kết quả. Hai cặp đảo thứ tự giúp phát hiện ảnh hưởng của cache Windows và nhiệt máy. Cần ghi nếu đổi ngày hoặc khởi động lại. Máy mạnh thứ hai nếu có thì đo riêng cùng quy trình và đúng phiên bản nguồn, không trộn các lượt của hai máy.

## 6. Cách đọc kết quả và bước kế tiếp

Dữ liệu cũ dùng để ước lượng thời gian chờ. 519,3 giây tương đương 1,11 ảnh/giây. Lượt 512,6 giây dùng cấu hình tăng tốc cũ. Bản nguồn hiện có thay đổi chưa commit nên cần cặp A/B mới. Mức 455–460 giây sau tối ưu đuôi là dự báo khoảng 1,25–1,27 ảnh/giây. Nếu còn 50 giây đuôi và 3 giây lưu/hiển thị, phần trước đuôi phải xong trong **235 giây**, tương đương **2,45 ảnh/giây**. Do đó cần đo cả hai phần.

| Sau khi có dữ liệu | Quyết định đề xuất |
|---|---|
| A1/B1 hợp lệ | Báo chênh lệch sơ bộ và khâu nào tạo ra nó. Chưa kết luận từ một cặp. |
| Cả hai cặp đều nhanh hơn khi bật, thời gian trung vị giảm từ 5%, máy vẫn dễ dùng và số liệu hợp lệ | Ưu tiên bật trên máy đã đo. Kiểm tra từng ảnh trước khi chấp nhận thay đổi thuật toán hoặc triển khai tối ưu. |
| Chênh ít, hai cặp trái chiều hoặc lúc bật bị khựng | Ưu tiên cấu hình nhẹ hơn, tìm nguyên nhân theo nhật ký. Chỉ thêm một cặp nếu có yếu tố gây nhiễu cụ thể hoặc cần phân định sát ngưỡng. |
| Khác quyết định, thiếu ảnh, lỗi, chạy lại bằng CPU dự phòng hoặc hủy | Tách ra để điều tra. Không dùng làm bằng chứng tăng tốc thành công. |
| Muốn xác định riêng lợi ích của lane hoặc từng tối ưu đuôi | Xem [các thí nghiệm có điều kiện](QA-MANIFEST.md). Chưa cần chuẩn bị JPG, chạy script đo cũ hay sửa cài đặt hệ thống. |

Mức 5% là tiêu chí sàng lọc được đề xuất. Điều kiện riêng cho phương án đuôi vẫn là tiết kiệm trung vị ít nhất 25 giây trên 576 RAW, không sai khác từng ảnh trên RAW và JPG, kiểm tra bộ nhớ và hủy.

## 7. Phạm vi thực hiện trong repo

G0 đã đối chiếu `v9/update` theo `origin/v9/update` tại `e70a7a75c1040c3fe35d68dbee9202e04c73161a` cùng cây cục bộ đang sửa. G1–G3 giới hạn ở bốn tài liệu trong thư mục này và kiểm tra tĩnh. Chi tiết tệp, rủi ro, quy tắc tiếp tục nằm trong [checkpoint](PROGRESS.md). G4 bỏ qua build. G5 chờ chủ máy đo thật. G6 chưa yêu cầu bàn giao. Chưa duyệt triển khai đuôi, chỉnh lane, ghi thêm log, đổi gu, tạo worktree, commit hay push. Các đường đo cố định lane, chạy lại riêng đuôi và so JPG cần công cụ phù hợp trước khi thực hiện.
