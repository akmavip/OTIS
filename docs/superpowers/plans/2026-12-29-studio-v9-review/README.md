# Rà OTIS Studio theo hành vi v9

PLAN_CONTRACT_ACK=v1.2 · D001–D018 · [Quyết định ST01–ST08](../2026-12-29-otis-v9-ui-studio/03-OWNER-DECISIONS.md)

## Checkpoint duy nhất

29/12/2026 · [Bước 12 · nghiệm thu DEV](12-ACCEPTANCE.md) · Chủ dự án đánh giá bước 11 ổn. Bản f0ebedc đã xác minh gói. Chủ dự án đã nghiệm thu DEV f0ebedc với E01–E04. Hoàn tất 12 bước, giữ NOT_TESTED cho các ca thiếu bằng chứng. Q1–39 đã duyệt. Q37A giữ Justified Gallery. [Hợp đồng](01-DESIGN.md), [impact](05-IMPACT.md), [findings](FINDINGS.md). Bước 6 đã áp nền dùng chung. Bước 7–8 nhóm 1 đã push tại 4fa1132. Chủ dự án đã thử source và đánh giá khá ổn, cho phép commit nhóm 1 và chuyển nhóm 2. Chưa có receipt từng ca hoặc ba DPI. Chủ dự án đã thử nhóm 2 trên source, đánh giá khá ổn và yêu cầu commit, push rồi chuyển nhóm 3. Chưa có kết quả riêng từng ca GUI. Nhóm 2 đã push f8344b4. Chủ dự án đồng ý chuyển từ nhóm 3 sang nhóm 4. Chủ dự án đánh giá nhóm 4 ổn. Nhóm 3–4 đã push fba4a2f. Chủ dự án đánh giá nhóm 5 ổn, đồng ý chuyển nhóm 6. Nhóm 5–6 đã push d8e1b51. Chủ dự án đánh giá bước 9 ổn. [Bước 10](10-REGRESSION.md) đã kiểm phi Qt. Chủ dự án đã duyệt bước 10 và yêu cầu bước 11. Chưa xác nhận riêng từng ca GUI hoặc DPI. Các ghi chú bên dưới là nhật ký theo thời điểm. Không tiếp tục phase của kế hoạch cũ. Nhánh feature/2026-12-29-ui-studio, mốc Studio 2f74449c39aa97d1edc50dc1d12185bd979e19b5, origin/v9/update a8e29a31e42a00677edbf33f6bd674dc04f164da. Chênh 0/20 ở mốc Studio ban đầu, 0/25 ở f0ebedc. So tại hai SHA cố định bằng git show và git diff, không đổi checkout. Khi resume kiểm HEAD, upstream, status, sai khác từ checkpoint. Không tự đổi baseline.

Phạm vi hiện tại README.md, 01-DESIGN.md, 02-COMPONENTS.md, 03-BEHAVIOR.md và demo tĩnh bước 4 tại đây. Tài liệu cũ và source chỉ đọc. Không đổi brief, SPEC hoặc trạng thái sản phẩm vì chưa đổi hành vi. Một agent. Trước mỗi bước cập nhật phạm vi, ghi kết quả và điều kiện qua bước tại đây. Chỉ đánh dấu xong khi có bằng chứng. Mọi thay đổi ST cần yêu cầu cụ thể của chủ dự án.

## Trình tự và sản phẩm cần giao

1. Khóa token, ưu tiên và ngoại lệ sau khi chủ dự án duyệt. Không coi bản nháp là quyết định.
2. Lập 02-COMPONENTS.md cho header, sidebar, toolbar, filter, photo card, footer, icon, dialog, toast, queue và overlay. Ghi chủ sở hữu, nơi dùng, phần chung, biến thể và phụ thuộc. Chưa hợp nhất component chỉ vì giống nhau.
3. Lập 03-BEHAVIOR.md. Mỗi hàng có ID, tiền điều kiện, thao tác, kết quả v9, Studio, ID ảnh chịu tác động, khác biệt cho phép và bằng chứng. Bao phủ chọn đơn, kéo nhiều, chuột phải cụm, hover/focus/selected, mở lớn, đóng overlay, Giữ/Bỏ/Undo/Redo, lọc, nhóm, so sánh, ghép, lịch sử, queue, tooltip, phím tắt, chọn ẩn và COPY. Thiếu bằng chứng ghi UNKNOWN.
4. Demo tĩnh riêng, dữ liệu giả, không Qt. Mỗi component có default, hover, focus, selected, disabled, loading, error, empty hoặc lý do N/A. Đặt cạnh bố cục tổng thể ở ba DPI. Chủ dự án duyệt bố cục trước khi rà triển khai. Demo không chứng minh hành vi thật.
5. Lập 05-IMPACT.md đối chiếu từng hàng với file, symbol, caller, handler, signal, model, worker, shortcut, mặc định, dữ liệu cũ và đường lỗi ở hai SHA. Khóa danh sách file theo nhóm. Chỉ presentation được sửa. Filter logic, decision, worker, điều phối queue, model, cache, lịch sử và giao dịch chỉ đọc nếu chưa có duyệt riêng.
6. Rà khả năng tái sử dụng trước khi bổ sung token loader, typography, icon, màu trạng thái, focus/hover, tooltip, toast và dialog shell. Kiểm tra từng primitive cùng nơi dùng, tránh thay đồng loạt.
7. Lần lượt gallery/card → toolbar/result filters → footer/queue → sidebar/history → dialog/overlay → header/logo. Mỗi nhóm so v9 với Studio, giữ phần đạt, ghi sai lệch tái hiện được, sửa tối thiểu trong phạm vi rồi chạy bước 8 trước nhóm tiếp theo.
8. Theo manifest dưới đây, cập nhật FINDINGS.md theo ID, SHA, bước tái hiện, kỳ vọng/thực tế, rủi ro, giữ/sửa/chờ duyệt, kiểm tra lại. Lỗi chưa giải quyết không được đóng nhóm. Lặp 7–8.
9. Chủ dự án smoke GUI với bộ 3 RAW và bộ 3 JPG, cùng trạng thái trước/sau tại 100%, 125%, 150%, gồm footer, queue, dialog và overlay. Ảnh và log lưu riêng ngoài Git.
10. Đối chiếu toàn ma trận theo ID, worker khởi động/kết thúc/hủy/phục hồi, filter, history, queue, chọn ẩn, COPY, không xuyên click, không mất thao tác. Tách sai lệch đã duyệt khỏi regression.
11. Chỉ commit phạm vi đạt checkpoint khi được phép. Theo D017 chạy python -B tools/check_staged_privacy.py và rà diff, metadata trước từng commit. Kiểm tra lại hợp đồng build, tree sạch, model dùng chung và resolver. DEV_CANDIDATE mới trong dist, không portable. Chủ dự án smoke launch cô lập. Ghi SHA nguồn, SHA256, kích thước, receipt và giới hạn.
12. Tổng hợp ảnh và bằng chứng trong kênh riêng, PASS/FAIL/NOT_TESTED/BLOCKED và ngoại lệ theo ID. Chủ dự án nghiệm thu. Không tự merge hoặc phát hành.

## QA manifest

- Tài liệu mỗi bước. Kiểm tra liên kết, ID, diff, mốc Git. Không chạy lại kiểm tra cũ.
- Sau mỗi nhóm. AI kiểm compile trong bộ nhớ từng file Python đổi, git diff --check, đối chiếu kết nối và handler với bước 5, chạy ca phi Qt nhỏ đích danh đã ghi trong map. Chủ dự án kiểm select, drag-select, right-click, hover, focus, keyboard và mất signal theo hành vi. Chưa có bằng chứng thì chờ, không tự chạy GUI.
- Rủi ro chính là sai ảnh, mất thao tác, reset chọn ẩn, click xuyên, gián đoạn worker hoặc che lưới. Dừng nhóm khi tái hiện lỗi. Không dựng lại album hoặc benchmark. Áp dụng D014.
- CODE chưa đổi. TARGETED_CHECKS sản phẩm, BUILD, GUI_OWNER, REAL_RUN_EFFECTIVENESS và PERFORMANCE_EVIDENCE đều NOT_TESTED.

### Quyết định B · 29/12/2026

Chủ dự án cho rà toàn bộ ST01–ST08. Đề xuất từng thay đổi bằng demo, chỉ thay đổi từng mục sau khi chủ dự án duyệt rõ ràng. Mẫu mới được đánh giá tích cực về icon và tông màu. Loại logo mẫu khỏi phạm vi. Bước 1 đã khóa sau hai vòng. Không có quyền sửa sản phẩm từ việc chọn B.
Bước 2 đã lập [14 nhóm](02-COMPONENTS.md). Bước 3 đối chiếu tĩnh, không dùng lịch sử như receipt mới.
Bước 3 đã lập [19 ca](03-BEHAVIOR.md), còn UNKNOWN. Bước 4 demo HTML cục bộ, dữ liệu giả, SVG mẫu đã duyệt. Không chạy Qt.
Giới hạn bước 4. Mẫu tổng thể có card A/B và điều khiển đại diện cho 14 nhóm ở 8 trạng thái. Không mô phỏng đủ mọi dialog, overlay, nghiệp vụ hoặc DPI Qt. Đã chốt tên dưới ảnh, chờ duyệt bố cục trước khi hoàn thiện demo từng nhóm. Chưa được phép bước 5.
Kiểm HTML desktop 1920×1080, 7 cột, vùng ảnh cao 157, khoảng cách 12. Dải 28 và 36 đều hiện 4 hàng trọn khi thu, 3 khi mở queue 100px. Ảnh giả, chỉ thử HTML. Chưa xác nhận hành vi v9, DPI Qt hoặc hiệu năng.
Bước 4 · HTML 1920×1080, 32 minh họa AI lặp trong 56 ô. Đã xem thử sidebar mở 7×4 và thu 8×4 ở cỡ mặc định khi queue đóng. Đã duyệt sidebar tại Q25. Không suy ra hiệu năng hoặc hành vi Qt.
Vòng 5 · Đã duyệt Q25–28, thêm B20–22. Bước 4 chờ duyệt bố cục gallery. Nút Tab v9 chỉ đổi tab và phạm vi menu, không tái hiện toàn bộ v9. Demo thêm 6 trạng thái, menu minh họa, bộ nhớ tùy chọn HTML. Đã xem Studio mặc định và tab v9 thu sidebar mở queue. Chưa kiểm lưu qua lần mở lại hoặc tương tác Qt. Chưa đủ demo chuyên biệt từng dialog và overlay. Bước 5 chưa mở.
Vòng 6 · Q29–33 chốt theo 01-DESIGN. [Gallery](04-WEDDING.html) có ba bộ kết quả giả và guard kéo minh họa 10px CSS, không quy định ngưỡng Qt. Khi có chọn ẩn, demo dừng mô phỏng lệnh thay vì quyết định B12. [12 khung cửa sổ](04-PANELS.html) minh họa bố cục và trạng thái, không thay form hoặc quyền lệnh thật. Ma trận 24 ca. Bước 4 chờ duyệt bố cục. Chưa mở bước 5. NO_BUILD.
Checkpoint hiện hành · Q34–36 đã duyệt. Bước 5 mở tại 2f74449. Cho ghi 05-IMPACT.md, FINDINGS.md và cập nhật 01-DESIGN.md, 03-BEHAVIOR.md, README.md. Source hai mốc chỉ đọc. Rủi ro sai phạm vi ID, tín hiệu, worker và dữ liệu cũ. Kiểm AST, diff và đường gọi. NO_BUILD.
Bước 5 · Đã so tĩnh 35 file Python mỗi mốc, chỉ mục 156 symbol, 8 phát hiện. Fixture phi Qt chỉ đo kích thước hình học giả và kiểm snap_thumbnail_width. Chờ chủ dự án quyết định F01 vì Q22 có điều kiện bảo toàn v9. Không sửa sản phẩm. NO_BUILD. GUI_OWNER, REAL_RUN_EFFECTIVENESS, PERFORMANCE_EVIDENCE NOT_TESTED.
Q37A–39 giải quyết F01. Mở bước 6 theo phạm vi bổ sung 05-IMPACT. NO_BUILD. Kiểm nền trước nhóm 1. Không thay đổi mục tiêu PROJECT_BRIEF.
Bước 6 · Kiểm compile 5 file, tập connect/emit, 15 tổ hợp QSS và 4 SVG bằng XML. Mở nhóm 1 theo 05-IMPACT. F09 gồm cả lớp dim bản vẽ trong bộ nhớ của delegate, giữ khóa cache theo biến thể hiển thị và không đổi pipeline thumbnail.
Receipt nhóm 1 · Python 3.12.10, kiểm phiên bản gói đã ghim, compile 7 file, AST connect/emit và handler, XML 4 SVG, cấu trúc 15 QSS, 5 ca nhánh caption và đối chiếu 720 ô trong 24 cấu hình với 2f74449. Giữ nguyên điểm xuống hàng và chiều rộng, tăng 8px chiều cao ô. GUI_OWNER cần kiểm ảnh dọc hẹp, hover, focus, chọn, kéo, phải cụm, phím và các dấu trạng thái. Chưa kiểm render Qt, build, log thật và hiệu năng. Q38–39 chờ nhóm 2–3.
Mốc nhóm 1 · Chủ dự án đã kiểm tra source và cho phép commit, push. Không suy ra PASS từng ca GUI hoặc hiệu năng. Bốn demo là fixture thiết kế, dùng vector tự tạo, ảnh cưới tạo bằng AI, tên giả, font và logo dự án. Không dùng dữ liệu khách.
Nhóm 2 · HEAD 4fa1132 xác nhận trên origin. PLAN_CONTRACT_ACK=v1.2 · D001–D018 · NO_BUILD. Phạm vi app.py (_analysis_done), desktop/otis_shell.py (toolbar, batch), SPEC 02, CURRENT_STATE, checkpoint, findings. Kiểm Q29–32, Q38, AST signal, tab sau lọc và khoảng trống chọn. Chờ GUI chủ dự án trước nhóm 3.
Nhóm 2 · Python 3.12.10, compile hai file, so AST connect/emit với 4fa1132, kiểm riêng nhánh Q38 bằng 160 tổ hợp và ShellState.selection bằng 24 tổ hợp mock. Chưa chạy Qt, build, hiệu năng hoặc kiểm tác động thực trên album. Chờ chủ dự án kiểm tab, chọn/bỏ chọn, menu phải và viền focus ở DPI thực.

Nhóm 3 · f8344b4 đã push. PLAN_CONTRACT_ACK=v1.2 · D001–D018 · NO_BUILD. Bước 7–8 Q13/Q39, B16–17. Chỉ sửa trình bày QueuePanel, QueueRow trong desktop/folder_queue_panel.py và footer make_gallery trong otis_shell.py, cập nhật SPEC 02, CURRENT_STATE, FINDINGS và checkpoint. Không đổi controller, worker, lệnh, xác nhận hủy, kho dữ liệu, receipt hoặc mô hình. Kiểm tọa độ cuộn, mở/thu, tiến độ và tín hiệu bằng AST/fixture phi Qt. Chờ GUI chủ dự án.
Nhóm 3 · Python 3.12.10, compile 2 file, AST phạm vi và connect/emit, 8 trường hợp mở/thu lặp với offset và grid ẩn/hiện, 5 ca tiến độ/dọn hàng, 2 ca thông báo hoặc Mở khi rảnh. Mock chỉ kiểm yêu cầu phục hồi offset. Không xác nhận layout thật, DPI, focus, click xuyên hay lifecycle worker. Lệnh queue có thể khóa trên source. Không bỏ qua receipt. Nếu khóa, ghi NOT_TESTED và dành kiểm queue thật cho DEV. GUI_OWNER chờ phản hồi, BUILD/REAL_RUN_EFFECTIVENESS/PERFORMANCE_EVIDENCE NOT_TESTED.
Nhóm 3 · Chủ dự án đánh giá ổn và yêu cầu chuyển nhóm 4. Không suy ra đã chạy queue thật hoặc đủ DPI. Giữ thay đổi nhóm 3 tại local. Nhóm 4 · PLAN_CONTRACT_ACK=v1.2 · D001–D018 · NO_BUILD. Tại f8344b4 có nhóm 3 chưa commit. Phạm vi Q25–26, B15, B22 theo 05-IMPACT. Kiểm AST signal, khôi phục sidebar, bảo toàn cỡ GRID, nguồn, tìm kiếm và lịch sử. Chờ GUI chủ dự án.
Nhóm 4 · TARGETED_CHECKS PASS trên Python 3.12.10. Compile 5 file Python đang sửa, đối chiếu AST connect/emit với f8344b4, mô phỏng 6 đầu vào × 2 lượt đổi và khôi phục, kiểm workflow 2. GUI_OWNER chờ kiểm nút, tooltip, thu/mở qua lần chạy, cỡ GRID, chọn nguồn, tìm kiếm, focus và mở lịch sử bằng Enter hoặc bấm đúp. BUILD, REAL_RUN_EFFECTIVENESS, PERFORMANCE_EVIDENCE NOT_TESTED.

Nhóm 5 · HEAD fba4a2f đã xác nhận trên origin. PLAN_CONTRACT_ACK=v1.2 · D001–D018 · NO_BUILD · ST01–08, Q3, Q8–10, Q15, Q34–36. B07–08, B19 và COPY. Phạm vi theo 05-IMPACT. Rủi ro mất focus, click xuyên, cắt chữ, sai trạng thái khóa. Kiểm compile, AST handler và signal, QSS hai palette, fixture trả focus/cuộn. GUI và log do chủ dự án kiểm trước nhóm 6.
Nhóm 5 · TARGETED_CHECKS PASS Python 3.12.10, compile và AST connect/emit 12 file so với fba4a2f. Xem FINDINGS F09 về baseline, mock và giới hạn. GUI_OWNER chờ chủ dự án thử Esc, Enter, ×, click nền, focus, cuộn, chọn ảnh, bản nháp Gu, COPY và DPI. BUILD, REAL_RUN_EFFECTIVENESS, PERFORMANCE_EVIDENCE NOT_TESTED.

Nhóm 6 · PLAN_CONTRACT_ACK=v1.2 · D001–D018 · NO_BUILD · ST01–08, Q2–3, Q8–11, C01/C08/C10, B18–19. HEAD fba4a2f, nhóm 5 local. Phạm vi theo 05-IMPACT. Kiểm AST logo, signal, giới hạn popup, badge và thao tác bằng mock phi Qt. Rủi ro cắt chữ, focus và tương phản ở DPI cao. Chờ chủ dự án kiểm GUI và log.
Nhóm 6 · TARGETED_CHECKS PASS Python 3.12.10, xem F10. GUI_OWNER chờ kiểm trên source. BUILD, REAL_RUN_EFFECTIVENESS, PERFORMANCE_EVIDENCE NOT_TESTED. Chưa mở bước 9.

### Checklist GUI nhóm 6

- [ ] So logo và tên OTIS Studio với nhóm 4. Thu/mở sidebar, mở Cài đặt chung và đóng bằng Esc.
- [ ] Dùng Tab/Shift+Tab kiểm focus và tooltip. Kiểm nút không bị cắt khi thu hẹp cửa sổ.
- [ ] Kiểm chuông lúc trống và lúc có thông báo. Phân biệt mục chưa đọc với mục được chọn, thử mở bằng bàn phím và bấm đúp. Đóng popup, kiểm không kích hoạt nhầm bên dưới.
- [ ] Kiểm mép màn hình và chữ ở 100%, 125%, 150%. Ghi NOT_TESTED khi thiếu trạng thái hoặc DPI. Không xóa lịch sử thật để tạo ca kiểm.

Chủ dự án đồng ý chuyển bước 9. PLAN_CONTRACT_ACK=v1.2 · D001–D018 · ST01–08 · NO_BUILD. Không suy ra PASS từng ca từ phản hồi theo nhóm. Không đổi mục tiêu hoặc đối tượng nên giữ brief và README gốc. SPEC 02 và CURRENT_STATE đã đồng bộ. Bước 9 chỉ cập nhật checkpoint và hướng dẫn QA, bằng chứng riêng ngoài Git. Rủi ro thiếu ảnh đối chứng cùng trạng thái, sai DPI, queue khóa trên source. GUI_OWNER chờ chạy và xác nhận.

### Bước 9 · GUI_OWNER_PENDING

Đã push nhóm 5–6 tại d8e1b51 và xác nhận origin. EXE gốc khớp SHA256 Git LFS của a8e29a3. So V9 EXE với Studio source, ghi ngoại lệ môi trường đóng gói nếu có. Đã xác định hai bộ ba ảnh riêng, không ghép cặp chéo. Đã chuẩn bị ngoài Git hai lệnh mở thủ công với thư mục dữ liệu riêng và ma trận 36 cặp cảnh. Kiểm đường dẫn và cấu trúc phi Qt đạt. Chưa chạy app, chưa có ảnh trước/sau hoặc log mới.

Tại 100%, 125%, 150%, mỗi bộ RAW và JPG so cùng trạng thái gallery, chọn nhiều, overlay, dialog, footer, queue. Giữ cùng ảnh, tab Tất cả, cỡ lưới và đầu cuộn. Ghi riêng tab ban đầu Q38. Ghi NOT_TESTED khi thiếu thao tác hoặc queue khóa. Chờ chủ dự án chạy và xác nhận trước bước 10. BUILD, REAL_RUN_EFFECTIVENESS, PERFORMANCE_EVIDENCE NOT_TESTED.

Bước 10 · Chủ dự án đánh giá bước 9 ổn và yêu cầu tiếp tục. CSV còn 36 cặp NOT_TESTED, không có PNG/log mới trong thư mục bước 9. PLAN_CONTRACT_ACK=v1.2 · D001–D018 · ST01–08 · NO_BUILD. So a8e29a3 với d8e1b51. Chỉ cập nhật checkpoint, findings, báo cáo hồi quy và CURRENT_STATE. Kiểm AST, fixture selection, queue, lịch sử, Undo/Redo phi Qt. Rủi ro sai ID, click xuyên, mất signal và worker không dừng. GUI/log do chủ dự án xác nhận. Không sửa logic.

[Bước 10](10-REGRESSION.md) · TARGETED_CHECKS PASS 11 test và mock chọn ẩn, worker, overlay, tab. Fast refilter phụ thuộc Qt NOT_TESTED. Chưa xác nhận GUI từng ca, worker thực, hiệu năng. Chờ chủ dự án trước bước 11.

### Bước 11 · DEV_CANDIDATE

PLAN_CONTRACT_ACK=v1.2 · D001–D018 · ST01–08. Chủ dự án cho phép commit và push checkpoint 9–10, sau đó build DEV. Phạm vi CURRENT_STATE, checkpoint, FINDINGS, 10-REGRESSION, thư mục dist/build mới và receipt ngoài Git. Mục tiêu, SPEC và mã sản phẩm không đổi. Giữ EXE gốc và model dùng chung. Không tạo handoff. Kiểm tree sạch, SHA, PE x64, archive, phụ thuộc, model, hash, kích thước và report. Wrapper thiếu môi trường ở đường dẫn mặc định, dùng trực tiếp tools/package_windows.py với CPython 3.12.10 AMD64 sẵn có đã kiểm pin. GUI_OWNER và log do chủ dự án kiểm bằng lối mở cô lập. Các ca NOT_TESTED ở bước 10 vẫn mở.

### Bước 12 · Nghiệm thu

PLAN_CONTRACT_ACK=v1.2 · D001–D018 · ST01–08 · NO_BUILD. Chủ dự án đồng ý chuyển bước 12. Phạm vi README của kế hoạch, 12-ACCEPTANCE và CURRENT_STATE. Kiểm lại hash, archive, model, receipt queue và bằng chứng bước 9–11. Rủi ro còn mở là thiếu xác nhận GUI theo ca và log chạy thật. Không sửa sản phẩm, không build lại. [Kết quả và ngoại lệ](12-ACCEPTANCE.md).
