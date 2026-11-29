# V7 G2 — Duyệt nhóm và trạng thái đối chiếu

Đọc cùng Task2 ở00. V7.04/05 là contract được giữ và kiểm chứng; V7.06 là thay đổi UI riêng, bắt buộc bàn giao.

## 1. Giữ một ảnh trong nhóm chưa có đại diện

Áp dụng trong confirmed set, không lan ra toàn scene/album. Với nhóm N ảnh chưa có manual keep:

| Hành động | Kết quả cần đạt |
|---|---|
| Giữ một ảnh | 1 Đạt, N-1 Bỏ,0 Duyệt; một manual keep, peers do quan hệ đại diện |
| Undo | Khôi phục cả nhóm và counter/queue theo trạng thái trước thao tác |
| Redo hoặc mở lại phiên | Khôi phục cùng kết quả đã lưu |
| Giữ thêm ảnh vì cảm xúc | Bảo toàn mọi manual keep; không ép chỉ còn một ảnh |
| Lỗi revision/save giữa transaction | Rollback ledger, snapshot và counters; không lưu một phần |
| Ảnh ngoài confirmed set | Không đổi |

“Bỏ” không xóa file. Chế độ Xem nhóm có thể tiếp tục hiển thị peers để chọn lại; danh sách Duyệt không được tính các peers đã giải quyết.

### Evidence và giới hạn sửa

Replay baseline với từng sample_003/sample_004/sample_005/sample_006/sample_007 đã đạt5/5 trên stage_related_choices + ReviewHistory + catalog transaction; chưa kiểm MainWindow/GUI. Không tuyên bố đã sửa bug core nếu baseline vốn đúng.

Đọc đúng call chain hiện có:
set_manual_choice → _record_review/_record_changes → _commit_review → stage_related_choices → catalog.update_decisions → runtime/grid update → refilter/counter/next_unresolved_id.

Nếu R vẫn PASS, giữ core này. Nếu queue UI sai trong owner test, cần witness/call path cụ thể để mở conditional edit trong01; không giải quyết bằng N-1 manual reject, bỏ qua revision hoặc clear toàn bộ review queue.

R kiểm history/persistence/index/queue bằng API sản phẩm trên bản sao DB. Nếu chưa gọi GUI orchestration thì báo rõ giới hạn; không gọi headless data replay là GUI test.

## 2. V7.06 — Trạng thái ảnh BÊN PHẢI, bắt buộc

NEW comparison_status_text(record)->str trong desktop/issue_presentation.py, thuần dữ liệu, không cần QApplication. Dùng disposition(record) và visible_override(record), ưu tiên technical/source guard. Không suy status từ auto_keep, raw_action hoặc việc có warning.

| Quyết định hiệu lực / nguồn | Chuỗi trạng thái |
|---|---|
| keep, manual keep | ĐẠT · Bạn đã giữ |
| keep, máy chọn bình thường | ĐẠT · Máy chọn |
| keep, fallback LESS_REVIEW_BEST_AVAILABLE | ĐẠT · Máy chọn · Có cảnh báo |
| review | DUYỆT · Chưa chốt |
| reject, manual reject | BỎ · Bạn đã bỏ |
| reject, máy loại | BỎ · Máy loại |

Trạng thái technical, lỗi nguồn hoặc chưa phân tích phải hiện đúng “CHƯA ĐO ĐƯỢC”, “VẤN ĐỀ NGUỒN” hoặc “CHỜ PHÂN TÍCH”, theo status/guard thực tế; không gán ĐẠT vì còn một override cũ. Nếu keep thông thường cũng có warning, phần giải thích sẵn có tiếp tục hiện warning, không đổi quyết định.

Áp dụng cả:

- Detail compare: caption phải có prefix/tên file và trạng thái helper. _update_peer cập nhật caption/accessible text trước early return của _peer_key. Lấy peer hiện tại từ model, tránh giữ snapshot cũ khi chỉ peer đổi quyết định.
- Scene compare: phần tên bên phải trong _show dùng cùng formatter; refresh sau các hành động có sẵn, Undo/Redo/đổi partner theo callback hiện hữu.

Không force re-decode/reload ảnh khi chỉ status đổi. Không thêm panel, thay layout hoặc thay shortcut. Nếu cần sửa _record_updated/_model_reset/refresh callback, ghi đúng lý do trong impact map.

Reason LESS_REVIEW_BEST_AVAILABLE được dịch ở explanation/tag thành “Máy chọn ảnh tốt nhất hiện có; ảnh vẫn có cảnh báo”. Warning gốc vẫn nhìn được; không nói “đạt chất lượng tuyệt đối”.

## 3. Owner GUI acceptance — 6 mục, chưa chạy trong plan

AI chỉ chuẩn bị checklist với candidate/source/hash. Owner thực hiện trên EXE; không tự động hóa hoặc chờ owner giữa các task code.

| ID | Thao tác nghiệm thu | Expected |
|---|---|---|
| H01 | Cài/default cũ đủ điều kiện; mở app, bật gu; sau đó lưu một default khác và mở lại | Lần migration chọn Tự động; về sau tôn trọng default người dùng lưu; toggle không tự đổi mode |
| H02 | So sánh cùng dữ liệu/cấu hình Tự động, Thận trọng và gu OFF trước/sau V7; mở gu cũ và đổi mode | Cấu hình/hành vi cũ giữ nguyên, gu cũ không tự nâng recipe; chỉ factory Ít duyệt mới thay chính sách |
| H03 | Dùng bộ5 ảnh ở spec với factory Ít duyệt V7 | Máy chọn sample_004 làm đại diện có cảnh báo;4 ảnh còn lại Bỏ,0 Duyệt; gu không tự lấy mẫu để tăng Duyệt |
| H04 | Trên trạng thái cũ “Chưa có ảnh đại diện” của bộ5 ảnh, giữ1 ảnh | Ảnh giữ Đạt;4 peers rời Duyệt sang Bỏ; counter/queue đúng; ngoài nhóm không đổi; vẫn mở nhóm và giữ thêm được |
| H05 | Undo/Redo H04, đóng/mở lại phiên | Nhóm/counter/quyết định đúng theo lịch sử; giữ thêm không bị xóa |
| H06 | Mở cả detail compare và scene compare; đổi quyết định ảnh đối chiếu, Undo/Redo, đổi peer | Bên PHẢI hiện ĐẠT/DUYỆT/BỎ + nguồn quyết định, cập nhật tức thời; không chỉ “Ảnh đối chiếu” |

H03 dùng policy mới; H04 dùng snapshot trước đó/recipe cũ để vẫn có nhóm chưa đại diện. Không dùng H03 đã resolve xong làm tiền điều kiện H04 rồi kết luận thiếu case. Owner có thể dùng copy phiên; không yêu cầu AI sửa live AppData để chuẩn bị GUI.

Kết quả owner chưa có luôn là UI_PENDING_OWNER. Không đồng nhất CODE_COMPLETE/DATA_CHECKS_PASS với PRODUCT_PASS.
