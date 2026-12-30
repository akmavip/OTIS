# OTIS Studio · kế hoạch bảo toàn thao tác v9

**OTIS Studio · [ST01–ST08](03-OWNER-DECISIONS.md)** có ưu tiên hơn đề xuất cũ. Chỉ đổi khi chủ dự án yêu cầu rõ ràng. GUI_PENDING_OWNER.

29/12/2026 · PLAN_CONTRACT_ACK=v1.2 · D001–D018 · NO_BUILD. Chỉ sửa AGENTS, 06, CURRENT_STATE, SPEC 02 và tài liệu 00, 02, 03 của kế hoạch để tránh mất quyết định. Kiểm tra diff, ID và liên kết. Không đổi mục tiêu, mã hoặc QA. Không có chặn tài liệu. GUI và log chờ chủ dự án. Không mở lại phase cũ.
[Tài liệu quy trình tham khảo v1.2](../../../engineering-contract/00-START-HERE.md) · [Tài liệu quyết định tham khảo](../../../engineering-contract/06-DECISION-REGISTRY.md) · [Tài liệu gate tham khảo](../../../engineering-contract/07-REVIEW-GATES.md) · [Tài liệu privacy tham khảo](../../../engineering-contract/08-PRIVACY-GIT.md)

PLAN_CONTRACT_ACK=v1.2 · NO_BUILD · D001–D018. Muse đã duyệt Phase 5 từ 9ebb04f, gồm kiểm tương tác Qt cô lập và ảnh ba DPI. Dừng trước Phase 6. [Ảnh hưởng](01-SOURCE-IMPACT-MAP.md) · [Thiết kế](02-DESIGN-SYSTEM.md) · [QA](QA-MANIFEST.md).

## G0 · Mốc và thẩm quyền

Đã đọc AGENTS, 00/01/02/03/06/07/08, brief, current state, docs/README, SPEC 01–06 và 04. Không có kế hoạch đang chạy theo CURRENT_STATE. Draft cũ ngoài index có baseline và ACK khác, không dùng làm quyền tiếp tục. Mốc đối chiếu nhánh v9/update cục bộ và origin cùng HEAD ban đầu của feature/2026-12-29-ui-studio là a8e29a31e42a00677edbf33f6bd674dc04f164da. Worktree feature sạch, chưa có upstream khi mở. Checkout chính có tài liệu nháp chưa theo dõi. Tên nhánh tích hợp trong tài liệu cũ không thay đổi lệnh lần này.

- D001, D006, D011, D015, D016. Ngoại lệ rõ ràng chỉ dùng worktree feature đã chuẩn bị. Một implementer. Không sửa checkout chính, merge, đổi lịch sử, phát hành, đụng EXE cũ, installer, Drive hoặc dữ liệu thật. Chỉ push bình thường đúng feature của origin riêng tư sau gate. Không cài hay mua gì.
- D004, D005, D013, D014. Phase 0–1 chỉ kiểm tĩnh và ca nhỏ phi Qt. Yêu cầu kiểm tương tác và chụp ảnh cô lập áp dụng sau GO tương ứng. Muse QC, GUI_OWNER vẫn chờ chủ dự án. Lọc album và đo hiệu năng thật có GO riêng sau Task 1. Không diễn giải số kiểm kê thành hiệu quả.
- D007, D010, D012. Giữ 100% thao tác, thông số, guard, dữ liệu, giao dịch và lựa chọn tay. Chỉ đổi vị trí, trình bày, mô tả. Không suy chức năng từ demo. Cần chạm logic thì dừng phase và gửi bằng chứng cho Muse.
- D002, D003, D008, D009. Chưa build, chưa có đường DEV hợp lệ cho đích cô lập yêu cầu. Xem QA. Không portable.
- D017, D018. Cho phép ở Phase 0–1 chỉ bốn tài liệu trong thư mục này. Một checkpoint duy nhất ở 00-brief/STATE.md trong thư mục bằng chứng riêng do điều phối chỉ định. Inventory, demo, ảnh, log, SHA ứng dụng chạy thật và chẩn đoán không vào Git. Chưa thay sản phẩm, mục tiêu, tích hợp hoặc hợp đồng nên không sửa brief, SPEC, CURRENT_STATE ở bước này. Khi thay giao diện, đối chiếu SPEC 02 và 06, cập nhật trạng thái tích hợp khi phù hợp. Nếu thêm thay đổi chức năng, dữ liệu hoặc build, dừng xin phạm vi cho SPEC tương ứng.

## Yêu cầu xuyên suốt · tiến độ lọc nhiều thư mục

Theo bổ sung ngày 29/12, tiến độ hàng đợi thuộc thanh dưới của màn hình chính, cùng nền, không khung viền. Khi có việc, mặc định phần hàng đợi chỉ hiện thanh tiến độ. Bấm vào thanh mở danh sách, bấm lại hoặc đóng danh sách để thu. Phân biệt đóng danh sách với × của từng việc. Danh sách có chỗ trong bố cục, không che lưới. Lỗi riêng một thư mục không chặn việc kế. Giữ tiến độ, thông báo và lịch sử từng thư mục, phục hồi khi gián đoạn và mọi rào an toàn.

Áp dụng từ Phase 2 đến nghiệm thu. Phase 2 tích hợp phần hiển thị trong bố cục và bảo toàn trạng thái chính. Phase 3–5 kiểm giao diện hẹp, focus, vùng chọn, scroll và vùng ảnh cùng thanh dưới. Phase 6 tích hợp và chạy ma trận Q0–Q7 trong QA khi đủ điều kiện. Phase 7 chốt bằng chứng ba DPI trên DEV hợp lệ. Mỗi phase phải rà bất biến này, ghi NOT_TESTED khi thiếu môi trường. Sau triển khai cập nhật mô tả bảng nổi trong SPEC 02 và 06. Không tự sửa điều phối để đạt tiêu chí hình thức.

## G1–G3 · Các cửa kiểm tuần tự

Mỗi hàng là phạm vi dự kiến. Trước khi sửa, đọc checkpoint ngoài Git, so nhánh/HEAD/upstream và danh sách thay đổi, khóa danh mục thao tác liên quan theo bản kiểm kê nguồn. Chỉ chuyển bước sau gate và đồng ý của Muse. Mọi bằng chứng gắn commit, môi trường, điều kiện và giới hạn.

|Phase|Kết quả dự kiến|Điều kiện để Muse xét tiếp|
|---|---|---|
|0|Kiểm nguồn, quyền, tool, bộ ảnh chỉ đếm, kiểm nhỏ và bảng đối chiếu|Phân loại đường có thật, có điều kiện, chưa nối. Thiếu một thao tác thì bổ sung trước triển khai.|
|1|Chốt plan, hệ thiết kế, map, QA và phản biện|Rà diff tài liệu, privacy, kiểm nhánh sau push. Dừng chờ GO 2.|
|2|Token, shell và thanh tiến độ dưới, logo, dialog dùng chung, Cài đặt chung và bộ nhớ|Giữ nguồn, focus, Boost/Xác thực và lưu/hủy. Ba DPI không lộ chrome trắng hoặc đáy sáng.|
|3|Cài đặt lọc cũ, hai tab Gu, cấu hình lưu, ví dụ, thử và áp dụng|Đủ trường, quy tắc, khóa theo phiên bản, sáu hành động luôn tới được. Không đổi serialize hoặc ngầm áp dụng.|
|4|Lưới, danh sách, Xem lớn, bộ lọc, menu, vùng chọn, phím|So ID quyết định, mask, tập COPY và undo. Không kích quyết định khi kéo, không cướp phím nhập.|
|5|Chi tiết, so sánh, nhóm, người, ghép, mời bàn|Đúng ảnh đích, không xuyên click, giữ đời worker, chọn đại diện và bảo vệ cặp.|
|6|Tiến độ đơn, hàng đợi trong thanh dưới, lịch sử, thông báo, lỗi, nhật ký, COPY và phục hồi|Khóa/hoãn/mở đúng lượt, % nguyên, chặn ghi sai và hủy đúng phạm vi. Đủ ma trận Q0–Q7, không che ảnh, không giật khi cập nhật.|
|7|G4 có điều kiện và G5 nghiệm thu|Chỉ chuyển DEV_CANDIDATE khi giải quyết cả toolchain, model, layout và quyền. Báo cáo riêng từng làn. G6 không giao gói.|

Task 2 chỉ đo và đề xuất, không sửa. Chờ Task 1 đạt gate và GO riêng. Kịch bản và yêu cầu log nằm trong brief riêng. Không thêm bộ đếm vào sản phẩm khi chưa duyệt.

## Phản biện mạnh nhất

1. Dùng chung style có thể làm mất chức năng ngay cả khi số widget giữ nguyên. Footer Gu đang lấy nút preview qua vị trí thứ ba. Chuyển hàng làm hỏng tham chiếu. Đổi sang tham chiếu nút xác định trước khi chia hàng, đối chiếu từng slot và điều kiện khóa. Form phải giữ quan hệ labelForField và setRowVisible. Giữ nhánh ẩn, không mở khóa Gu cũ.
2. Một lưới đẹp nhưng xuất nhầm ảnh là lỗi nghiêm trọng nhất. Kiểm ba tập riêng gồm đang thấy, quyết định đã lưu và đủ điều kiện COPY. Thử lọc chồng, ID trùng tên khác gốc, lựa chọn ẩn, đổi tập sau khi mở menu và sau preview. Chỉ so tổng số không đủ.
3. Rủi ro giật cao nhất là gắn widget hoặc animation vào từng ảnh, tính lại layout khi hover và thay QSS toàn cây theo tiến độ. Giới hạn ở delegate, vùng bẩn, nhịp worker có sẵn. Nếu hover gây reset, decode, gọi model, tăng timer theo số ảnh hoặc làm đổi kích thước hàng thì dừng.
4. Frameless có thể làm mất di chuyển, resize, focus, Alt+F4 và xử lý Esc có điều kiện. Giữ đường reject/closeEvent và quy tắc worker từng dialog. Nếu không đạt, giữ chrome có sẵn cho bước đó và báo QC, không che lỗi bằng cách phá modal.
5. Dừng luồng đơn hiện nối trực tiếp, queue có xác nhận. Menu ảnh trong nhóm và lệnh tắt biến thể vùng chọn khác phạm vi. Muse xác nhận giữ Dừng đơn trực tiếp, xác nhận hủy việc đang chạy và giới hạn thao tác tắt biến thể vào vùng chọn. Không tự đổi logic.

## Tiếp tục

Đọc lại hợp đồng hiện hành theo AGENTS, checkpoint riêng, master, map và QA. Dùng biên nhận còn đúng SHA. Chưa có GO thì không bắt đầu bước kế. Khi có phát sinh ngoài map, giữ lại diff và ca phản ví dụ, ngừng phần ảnh hưởng. Quay lui bằng thay đổi nhỏ chỉ hoàn lại phần mình đã làm sau khi rà công việc song song. Không reset hoặc phục hồi dữ liệu người dùng.


