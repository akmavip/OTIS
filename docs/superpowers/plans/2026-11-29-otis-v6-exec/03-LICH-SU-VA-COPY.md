# G3 — Lịch sử, nối lại nguồn và COPY

**Requirement:** V6.05, V6.12, B2. **Phụ thuộc:** G0; dùng style G1. Một nhóm commit hợp lý cho các đường nguồn và tác vụ liên quan.

**Revision 4:** AI chỉ Q2/U3/S theo manifest06. Owner H05/H12 kiểm GUI 100%; mọi tên test UI ngoài Q2 là REFERENCE_ONLY. Không mở app để nghiệm thu GUI, chạy native E2E hoặc chụp giao diện. Q2 được phép tạo widget/event headless trong fixture để kiểm concurrent relink theo06.

## G3.1 — Lịch sử hai nút và Mở → Nối lại nguồn

**Hiện trạng/nguyên nhân:** HistoryDialog có nút Mở, Bỏ lịch sử, Relink, Sao chép, Đóng và hàng advanced. Mở chỉ báo thiếu nguồn; trạng thái Relink phụ thuộc lúc refresh. relink của SessionCatalog đã kiểm thành viên/fingerprint trước cập nhật root.

**File/symbol:** desktop/history_dialog.py: __init__/refresh/_update_actions/copy_selected_path/reopen_selected/relink_selected/forget_selected; app.py: open_history/reopen_history_entry. Reuse SessionCatalog.relink và cơ chế DetailOverlay/_DismissSequence khi phù hợp.

**Giải pháp:**

1. Khung lịch sử chỉ có Mở màu lục và Xóa màu đỏ. Bỏ các nút khác khỏi khung này; không xóa backend của tính năng khác.
2. Enter chỉ mở entry đang chọn. Double-click chỉ copy đường dẫn đầy đủ đang được hiển thị ở hàng đó, có toast ngắn, không đồng thời gọi Mở. Với hai nguồn, không ghép hai đường dẫn thành một đường dẫn giả; root còn lại vẫn truy xuất được trong chi tiết/tooltip.
3. Escape hoặc click ngoài đóng khung. Tái dùng nguyên tắc dismiss hiện có để consume cả chuỗi press/release/double-click, không cho click xuyên. Loại vùng của child dialog/file picker khỏi “click ngoài”; không đóng parent giữa luồng chọn nguồn.
4. Khi Mở, kiểm trạng thái nguồn ngay thời điểm thao tác. Nếu thiếu/đổi tên/không truy cập được, chuyển vào picker cho từng root cần nối lại. Cancel giữ nguyên phiên.
5. Gọi xác minh relink hiện có; chỉ cập nhật sau khi toàn bộ root và member đạt. Không chỉ so tên thư mục/số tệp, không bỏ fingerprint. Kết quả mismatch/permission/stale ghi thông báo đúng và giữ dữ liệu cũ.
6. Khi thành công, nạp lại entry từ catalog theo cùng run ID rồi mở snapshot; giữ manual decision/revision và các asset ID. Không tái phân tích ngầm.
7. Xóa yêu cầu xác nhận trên đúng run ID; cancel không đổi gì, confirm chỉ xóa lịch sử phiên chọn. Không xóa file nguồn, session khác hoặc notification dữ liệu không liên quan.

**B2 tái hiện và sửa test:**

- Hai cửa sổ cùng catalog; cửa sổ 1 đang verify evidence cũ.
- Đổi tên bản sao QA; cửa sổ 2 thực hiện Mở → chọn lại nguồn theo UI mới.
- Chứng minh catalog đã chuyển root trước khi release cửa sổ 1. Không click vào một nút disabled rồi cho rằng relink đã diễn ra.
- Cửa sổ 1 không được ghi đè source/evidence/settings/revision mới. Giữ source hash và run ID.
- MainWindow._commit_settings hiện đã kiểm root trong transaction; chỉ sửa production nếu test thực sự chứng minh guard còn thiếu. Kiểm lại B2 sau G4 khi diff settings chạm guard này.

**Targeted regression:** Q2/B2 và hai node relink U3; có source bytes/ID/revision/snapshot assertions. H05 do owner kiểm Enter/double-click/clipboard/Escape/click ngoài/delete/cancel. Không chạy test_history_dialog_workflow, test_history_relink_gui hoặc test_detail_outside_click theo mặc định.

**Nghiệm thu:** chuột/Enter/Escape/double-click đúng và không xuyên; valid relink giữ ID/quyết định/snapshot; invalid/cancel không đổi dữ liệu; stale writer bị chặn; delete chỉ xóa đúng phiên.

## G3.2 — Chuyển ảnh Đạt chỉ COPY khi MOVE đang khóa

**Hiện trạng/nguyên nhân:** source hiện ghi “Di chuyển — Đang khóa trong phiên bản này”, nhưng cả form cài đặt và transfer dialog vẫn có MOVE; defaults core/domain cũng MOVE.

**File/symbol:** app.SettingsDialog._fill/apply; MainWindow.open_transfer/_exec_transfer_dialog; desktop/transfer_dialog.py: TransferPlanDialog.__init__/_configuration_changed/preview_plan/confirm_copy; core.CullingSettings/domain.CullingSettings cho mặc định mới nếu cần. Đọc đủ đường đi transfer_mode trước sửa.

**Giải pháp:**

1. Xác nhận capability MOVE đang khóa từ gate hiện có; theo source hiện tại, chọn thiết kế UI chỉ COPY. Bỏ option/card MOVE ở luồng này và chỗ cài đặt tương ứng.
2. Normalization tại biên tạo transfer draft/job: giá trị cũ MOVE không được dùng để tạo giao dịch MOVE mới. Giá trị hiệu lực, dòng review và câu xác nhận đều COPY.
3. Defaults mới cho luồng COPY dùng COPY. Không ghi lại hàng loạt snapshot lịch sử hoặc sửa các journal MOVE cũ. Giữ khả năng recovery giao dịch cũ độc lập với việc khóa tạo MOVE mới.
4. Giữ preflight nguồn/đích, hash, collision behavior, verified COPY, background ownership, journal, toast, bell và navigation.
5. Không thay logic copy service nếu vấn đề chỉ ở lựa chọn/normalization. Không bật MOVE hoặc biến nút Bỏ ảnh thành file delete.

**Interface:** thêm transfer_mode_for_new_job(stored_mode: str) -> str trong desktop/transfer_dialog.py, trả mode COPY theo capability khóa hiện tại. preview_plan/confirm_copy và form cài đặt dùng cùng biên normalization; kiểm lại mode lúc confirm, không tin draft cũ. Helper chỉ áp dụng giao dịch mới, không đọc/ghi lại journal phục hồi. Giữ kiểu/mode chuyển vào service hiện có bằng adapter tại biên nếu service dùng enum.

**Targeted regression:** U3 dùng verified COPY/source-changed hiện có và một node NEW cho settings MOVE cũ → normalization thật → plan/job COPY; node mới tái dùng fixture/service COPY hiện có, không QWidget. Assert nguồn không đổi và journal MOVE cũ không bị rewrite. H12 do owner kiểm preview/confirm/cancel/toast/bell/restart.

**Fixture dữ liệu của AI:** nguồn giả/bản sao nhỏ, destination riêng trong QA run, không lấy album owner. Settings cũ transfer_mode=MOVE phải ra plan/job COPY qua helper thật; so hash nguồn/đích và nguồn còn. Confirmation/cancel trên GUI thuộc H12 của owner.

**Nghiệm thu:** không có MOVE trong lựa chọn mới; dữ liệu cũ không kích hoạt MOVE; kết quả copy và journal/notification đúng; recovery cũ không bị mất.

## Chốt nhóm

Gộp source validation/relink/copy theo U3; không chạy suite lịch sử sau đổi nút. Nếu B2/source safety bị BLOCKED thì giữ đúng trạng thái và tiếp tục phần độc lập. Khi phần code/data đạt, commit + normal push origin/v6/update, cập nhật một checkpoint; H05/H12 vẫn UI_PENDING_OWNER, không chờ nghiệm thu GUI để đi tiếp.
