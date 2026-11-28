# G1–G2 — Giao diện, tag và quyết định ảnh

**Chỉ thực thi sau phê duyệt.** Dùng [Impact Map](01-SOURCE-IMPACT-MAP.md) và [QA gates](06-QA-VA-BAN-GIAO.md). Acceptance đầy đủ vẫn theo Spec V6; dưới đây là giải pháp và cách chứng minh.

**Revision 4 — owner kiểm GUI 100%.** AI chỉ S (syntax/diff), Q1/Q3 và U2 theo manifest06. Mọi test UI khác được nhắc trong bản cũ chuyển thành REFERENCE_ONLY; không chạy tự động, không screenshot/native smoke. Nghiệm thu tương tác/hiển thị ghi H01/H02/H03/H06/H07/H08/H09 = UI_PENDING_OWNER.

## G1.1 — Cây thư mục và chọn nguồn (V6.01)

**Hiện trạng/nguyên nhân:** QFileSystemModel bị giới hạn ở home; SourceTree dùng timer biến single-click thành chọn nguồn. SourceFolders còn các đường chọn từ kết quả tìm kiếm/pin. Chỉ sửa double-click sẽ chưa làm các đường chọn nhất quán.

**File/symbol:** desktop/otis_shell.py: SourceTree, make_sidebar; desktop/otis_actions.py: SourceFolders; app.py: _tree_clicked, _tree_activated, _select_active_source.

**Giải pháp:**

1. Chốt dùng QFileSystemModel ở root máy tính, tree gắn trực tiếp model filesystem. “This PC” là hàng tiêu đề gốc không chọn làm nguồn ngay trên cây ổ đĩa; các ổ do Qt/Windows cung cấp. Không hardcode C/D/E, không thêm proxy/scanner riêng để mô phỏng drive hoặc quét đệ quy.
2. Bỏ timer phát sourceSelected của single-click. Single-click cập nhật selection; double-click chỉ expand/collapse; Enter/nút “Chọn thư mục” mới gửi một thao tác xác nhận đường dẫn.
3. Nút Chọn thư mục đọc index hiện tại, chỉ bật với thư mục hợp lệ; This PC không phải nguồn ảnh. Các đường từ cây, danh sách tìm kiếm và browse cùng đi qua bước xác nhận nguồn hiện có.
4. Bỏ tab/nút/wiring ghim và mọi ảnh hưởng pin lên khả năng nhìn thấy thư mục. Không cần xóa dữ liệu pin cũ khỏi SQLite để thực hiện thay đổi UI.
5. Giữ lazy load. Không quét drive để tạo danh sách con hoặc cập nhật đường dẫn khi chỉ chọn/expand. Giữ kiểm tra nguồn, quyền truy cập và JPG/RAW/hai thư mục.

**Kiểm chứng:** AI S + review sourceSelected chỉ đi từ Enter/nút xác nhận; owner H01 kiểm cây/ổ/click/lazy/nguồn lỗi. Không bổ sung hoặc chạy automated tree UI test.

**Nghiệm thu:** root/ổ thật đúng máy; single/double-click không điền nguồn; Enter/nút điền đúng một lần; không khởi động phân tích; mở ổ không đọc toàn album; thiếu quyền/ổ mất kết nối không treo.

## G1.2 — Switch, icon, chữ và thông báo (V6.02, .07, .09)

**Hiện trạng/nguyên nhân:** checkbox kết quả và emoji chuông chưa theo UI; style phân tán. Các đường xử lý toggle OFF và lưu thông báo đã có, cần giữ wiring.

**File/symbol:** otis_shell.make_toolbar/action/icon/_PATHS/style; SettingsDialog._Switch; MainWindow.set_show_filter_results/start_analysis/_apply_history_snapshot; background_tasks.NotificationBell/notification_text; theme.py; style cục bộ của dialog đang đổi.

**Giải pháp:**

1. Dùng lại switch đang có trong SettingsDialog, chỉ tách một widget dùng chung nếu cần. Giữ API checked/toggled, focus và accessible name; paint đủ ON/OFF/hover/focus/disabled.
2. Khởi tạo phiên mới và mở history luôn OFF. Một flag hiển thị đi tới gallery/list/large/detail; OFF ẩn tag, viền, dim layer và defect regions; ON dựng lại từ kết quả sẵn có. Không thay filter/selection/tab, không gọi engine.
3. Thêm đường vector bell vào icon helper hiện có, badge là thành phần riêng. Popup tiêu đề “Thông báo”; mỗi dòng có tiêu đề/nội dung/thời gian thật, padding 12 px, khoảng cách 8–10 px, đã/chưa đọc rõ.
4. Đường dẫn hiển thị elide theo chiều rộng, tooltip/accessible description giữ đầy đủ. Đọc trạng thái từ TaskManager; giữ event ID, hành vi mark-read và điều hướng hiện có, không tự đánh dấu mọi thông báo đã đọc khi chỉ mở popup.
5. Chỉnh các token/style thật sự đang được dùng: nút/tab/heading đậm hơn, primary/secondary rõ. Kiểm normal/hover/focus/selected/disabled, mốc chữ thông thường 4,5:1. Không dựng lại giao diện hay đổi nhận diện OTIS.

**Dependency:** painter/detail/large chỉ được sửa khi xác nhận có lớp kết quả không theo flag; không thay decision/data storage. Thông báo giữ schema hiện có nếu đã có đủ dữ liệu thời gian.

**Kiểm chứng:** AI S + review wiring toggle/read-state/navigation, không mở app. Owner H02/H07/H09 kiểm ON/OFF, restart, hiển thị, focus và scaling. Không thêm snapshot/visual tests hoặc automated UI matrix.

**Nghiệm thu owner:** đủ các trạng thái Spec; chữ không bị cắt/chìm; OFF/ON không đổi dữ liệu; notification state còn sau mở lại. Windows100%/125% do owner kiểm nếu máy hỗ trợ; mức chưa kiểm ghi NOT_TESTED.

**Chốt G1:** một S + một review diff; commit/push/checkpoint CODE_COMPLETE và UI_PENDING_OWNER, chuyển G2. Không chờ GUI acceptance hoặc build EXE tại đây.

## G2.1 — Tag có identity ổn định (V6.03, B1)

**Hiện trạng/nguyên nhân:** _reorder removeItem/insertItem làm index persistent mất hiệu lực. ReviewFilterIndex đã lưu đóng góp theo asset ID, nên không cần viết bộ đếm mới hoặc quét lại album mỗi lần sort.

**File/symbol:** GalleryFilterControls.__init__/_add_choice/_reorder/refresh; ReviewFilterIndex.update; MainWindow._sync_detail_filter/_refresh_issue_counts; photo_grid.PhotoListModel.append/replace/upsert/refilter khi cần reset/remove contribution.

**Giải pháp:**

1. Một source model giữ item và key cố định, vai trò dữ liệu gồm group/kind, tag code, label, count. Một proxy hiển thị sort theo nhóm Lý do chính/Dấu hiệu, count giảm, label ổn định, cuối cùng key để tie deterministic.
2. Cập nhật data của item; không clear/reset/remove rồi tạo lại khi chỉ đổi count hoặc thứ tự. Header giữ identity và không selectable.
3. Proxy ẩn count=0, trừ key đang chọn; “ANY”/header theo hợp đồng UI. Khi key chọn về 0, giữ key và hiển thị empty state; không tự chọn ANY.
4. Selection lưu theo tag code; mọi map giữa source/proxy dùng mapFromSource/mapToSource hoặc key, không lưu row như định danh.
5. Dùng index.counts[active_filter]. Một ảnh góp tối đa một đơn vị cho một key; edit subtract old + add new. Kiểm reset/remove/reopen cùng Giữ/Bỏ/Undo/Redo. Không cộng nhiều lần vì ảnh có JPG/RAW/sidecar.
6. Giữ phân biệt canonical key của Trùng và Cùng khoảnh khắc; UI không suy hai loại là một từ số đếm bằng nhau.

**Interface:** GalleryFilterControls cung cấp source_model, proxy_model, source_index_for(key) và proxy_row_for(key). Consumer lưu key; test persistent index lấy ở source_model. Giữ alias/API picker.model() cho wrapper legacy; không thay .clear() guard d54b121 bằng vòng removeItem cũ.

**B1 cập nhật test đúng hợp đồng:** tag zero có thể không có row ở proxy. Đặt QPersistentModelIndex ở source model để kiểm lifetime; thêm kiểm proxy index của row còn visible qua sort. Giữ nguyên ý nghĩa assertions về tăng/giảm count một lần, lựa chọn bằng key, và không nhân đôi count. Không bỏ assertion khó để xanh.

**Regression:** chỉ Q1/B1, mở rộng cùng node để kiểm source/proxy identity, selected-zero, count và selection theo key. Các test filter/lifetime khác là REFERENCE_ONLY. Wrapper legacy d54b121 được review diff, chỉ chạy node bổ sung ngoài Qt khi có coverage gap cụ thể theo gate01; không tự mở rộng Qt. Owner H03 kiểm rendering và thao tác.

**Nghiệm thu:** source item tồn tại xuyên sort/update; count tab đúng asset riêng biệt; selection không nhảy; zero-tag đúng Spec; không full album scan trên refresh.

## G2.2 — Danh sách toàn bộ nguồn ghép (V6.06)

**Hiện trạng/nguyên nhân:** active_groups lọc record status OK và chỉ nhận plan có assignments; cặp manual pending không vào danh sách. Thay layout đơn thuần sẽ không sửa số lượng.

**File/symbol:** desktop/merge_review.py: active_groups/update_merge_button/open_active_merge_review/MergeDialog; culling/merge_review.py: pending_pair/manual_scopes/plan_ids. Giữ luồng ghi app.keep_pair_as_merge_sources và ledger.

**Giải pháp:**

1. Tạo một phép chiếu danh sách dùng chung cho button count và dialog: union pending source pairs, plan có assignment, mục lưu đang cần kiểm lại nguồn. Không lấy tập đang visible trên gallery làm nguồn.
2. Cặp pending có key canonical từ đúng hai asset ID và run ID; plan dùng ID base/phạm vi thành viên. Hợp nhất cặp đã được thể hiện trong plan để không hiển thị trùng.
3. Ba trạng thái: “Đã chọn nguồn — chưa chọn vùng”, “Đã thiết lập vùng”, “Cần kiểm tra lại nguồn”. Nguồn lỗi/stale vẫn nhìn thấy trong danh sách nhưng chặn thao tác cần nguồn hợp lệ.
4. Bố cục trái danh sách có thumbnail/tên/trạng thái; phải vùng chi tiết nhóm đang chọn. Dùng thumbnail service, không chạy inference hay tải full-res toàn danh sách.
5. Giữ selection theo key qua cập nhật. Reload theo thay đổi model/decision; thêm/bỏ/Undo/Redo/refilter/reopen cập nhật cùng phép chiếu. Khi mục đang chọn mất, chọn mục hợp lệ gần nhất hoặc empty state.
6. Pending pair không được biến thành face assignment cho tới khi có face ID/ROI thật và xác minh nguồn thành công. Giữ kiểm overlap, protected source, transaction, revision và IDs V5.

**Interface:** merge_review_entries(records, run_id) là phép chiếu không tạo QWidget, trả list[dict] có entry_key (tuple ổn định), asset_ids (tuple), base_id (str hoặc None), state (SOURCE_SELECTED/REGIONS_SET/SOURCE_RECHECK). Nút count và dialog dùng chung kết quả. active_groups chỉ làm adapter tương thích nếu còn caller, không giữ hai nguồn dữ liệu khác nhau.

**Regression:** U2: phép chiếu pending/regions/stale + hai node Undo/Redo/rollback thật; không khởi tạo QWidget. Owner H06 kiểm bố cục, thumbnail, chọn dòng và reopen; không chạy test_g06_review_merge hoặc suite UI khác.

**Nghiệm thu:** ít nhất ba mục hỗn hợp nhìn thấy đồng thời; badge=count danh sách, không phụ thuộc tab/filter; không trùng; hai asset ID và manual locks còn sau restart.

## G2.3 — Space/Del và giữ an toàn quyết định (V6.08, B3)

**Hiện trạng/nguyên nhân:** grid nhận Delete nhưng chỉ accept rồi return; detail/large đã có Space keep-only. Các đường cần thống nhất mà không thay cơ chế commit/queue.

**File/symbol:** PhotoGrid.keyPressEvent/signals; PhotoDetailDialog keyboard setup/keyPressEvent; LargeReview keyboard setup/keyPressEvent/_decide_v5; detail_decision.py; MainWindow.set_manual_choice/_commit_review.

**Giải pháp:**

1. Space gọi lệnh Giữ một ảnh; Qt.Key_Delete gọi Bỏ một ảnh. Comparison dùng ảnh bên trái đang hiển thị, không dùng peer/selected batch.
2. Cho phép NoModifier và KeypadModifier phù hợp khi event thực sự là Delete. Fn/numpad được hỗ trợ theo event OS. Không ánh xạ Backspace, dấu chấm hoặc keycode tự đoán.
3. Cả QShortcut và keyPress handler tắt/loại auto-repeat. Chỉ một đường dispatch cho cùng sự kiện, tránh propagation kích hoạt thêm nút.
4. Gate theo cửa sổ review đang active, không có modal/menu khác, không focus ô nhập/editable control. Space tại nút “Giữ cả 2” trong comparison vẫn giữ ảnh trái, không gọi keep-both.
5. Gọi luồng set_manual_choice hiện có. Chỉ advance hàng đợi Duyệt khi commit trả thành công; failure/0/no-op đứng yên. Viewer thường không tự chạy hàng đợi. Nút ghi “Giữ · Space”, “Bỏ · Del”.
6. Bỏ chỉ là quyết định; không gọi unlink/MOVE/transfer từ keyboard.

**B3 fixture:** tạo A có bằng chứng mặt/mắt hợp lệ và disposition keep trước khi gây lỗi. Chỉ làm B pair/stale/unreadable/history_mismatch. Assert A giữ override, disposition, representative ID trước/sau; B không chiếm đại diện; kiểm cả runtime và load_run snapshot. Nếu sửa fixture đúng vẫn FAIL, mới sửa production ở đường chọn đại diện đã khoanh vùng.

**Regression:** Q3 đúng 4 params B3; U2 giữ transaction failure/Undo/Redo/source bytes. Owner H08 kiểm Space/Del, repeat, focus, comparison và không advance khi save fail. AI review handler chỉ advance sau kết quả commit thành công; không thêm automated keyboard/layout tests.

**Nghiệm thu G2:** code + Q1/Q3/U2 đạt thì commit/push/checkpoint DATA_CHECKS_PASS; H03/H06/H08 giữ UI_PENDING_OWNER. Source bytes, quyết định và snapshot phải khớp. FAIL/TIMEOUT/BLOCKED giữ nguyên, không gọi toàn requirement PASS khi chưa có owner GUI.
