# QA duy nhất · OTIS Studio
[Tài liệu quy trình tham khảo v1.2](../../../engineering-contract/00-START-HERE.md) · [Master](00-README.md) · [Bản đồ](01-SOURCE-IMPACT-MAP.md) · D002–D006, D009, D011–D018

NO_BUILD ở Phase 0–1. Mỗi ca dưới đây có điều kiện kích hoạt. Không chạy lại chỉ vì đổi tài liệu. Lệnh, mã thoát, thời điểm, revision, diff, fixture, ảnh và log thật chỉ lưu tại thư mục bằng chứng riêng. Không đưa album hoặc trace vào commit.

|Gate|Khi nào và kiểm gì|Giới hạn|Trạng thái lúc lập|
|---|---|---|---|
|G0|git status -sbuall, rev-parse, worktree list, ls-remote, metadata private và push dry-run, build.cmd --check, chỉ đếm phần mở rộng|30 giây mỗi lệnh|Đã đối chiếu. Wrapper thiếu môi trường.|
|G0 phi Qt|tests/test_v11_18_ui_logic.py với test_variants_shown_by_default_pd02, test_reset_preserves_owner_variant_choice_pd02, test_thumbnail_steps_pd04, test_elapsed_wording_pd07_pd08 qua runpy. Chỉ gọi bốn hàm không fixture.|30 giây|PASS trên Python có sẵn, không phải môi trường build.|
|G1|So tham chiếu PySide6, widget, signal, điều kiện, tham số, quy tắc, dialog nội tuyến với bảng nguồn. Fixture nhỏ thử eligible_keep_ids và undo mask.|60 giây|Đã kiểm tĩnh và fixture, chờ Muse duyệt ma trận.|
|G2–G3|Mỗi batch thay Python, python -B đọc ast.parse từng file trong diff, kiểm LF, git diff --check. Đối chiếu signal, ID, tab, guard và layout cũ.|30 giây|NOT_TESTED cho UI mới.|
|G3 Gu|Chỉ khi chạm đường gọi lưu đã được duyệt, tests/unit/test_v9_ui_export_hotfix.py::test_default_ui_profile_migration_once_and_preserves_snapshots|60 giây|NOT_TESTED|
|G3 lọc/COPY|Khi chạm dây nối tương ứng, tests/unit/test_v9_ui_export_hotfix.py::test_tag_exclusion_export_exact_ids_and_revalidation. Nếu cần kiểm preview stale, tests/integration/test_verified_copy_atomic.py::test_source_changed_after_plan_blocks_before_any_write trên fixture riêng.|90 giây mỗi node|NOT_TESTED|
|G3 trình bày tiến độ|Khi đổi formatter, gọi hàm phi Qt với 0, 9.9, 99.95, 100. Mong đợi 0%, 9%, 99%, 100%. So progress_value với baseline, không đổi cadence.|30 giây|NOT_TESTED|
|D017 và D018|Trước commit kiểm tên từng file, staged diff, git diff --cached --check, python -B tools/check_staged_privacy.py, đọc index và so tác giả, committer, message. Trước push so nhánh đích, private, tổ tiên. Sau push so SHA, upstream và cả hai status.|60 giây mỗi lệnh|Bắt buộc mỗi commit được phép.|
|G4|Chỉ khi có GO build riêng và đủ điều kiện bên dưới|Tối đa 30 phút có supervisor|NOT_REQUESTED, chưa đủ điều kiện|
|G5|Kiểm hình và tương tác tách biệt sau GO, chủ dự án nghiệm thu GUI. Quan sát run thật chỉ khi có lệnh riêng.|Theo protocol|GUI_PENDING_OWNER, typing feel, hiệu quả và hiệu năng NOT_TESTED|
|G6|Không có lệnh handoff|Không chạy|NOT_REQUESTED|

D014 áp dụng cho từng lỗi. Giữ lần đầu và tối đa hai giả thuyết sửa có lý do, dừng khi hai timeout hoặc chưa giải quyết. Ghi exit, stderr, PID/thời điểm tạo, last phase và tiến trình con thuộc tác vụ dài. Không kill rộng, cài gói, sửa logic hoặc đổi timeout để có màu xanh.

## Phiên thử cô lập sau GO

1. Chạy tiến trình con với thư mục mới theo revision và case. Trỏ LOCALAPPDATA, APPDATA, USERPROFILE, HOME, TEMP và TMP của riêng tiến trình vào sandbox ngoài repo. Không sửa hệ thống. Xác minh default_data_dir, SessionStore.root, QSettings fileName, catalog v3, manual mirror, diagnostics, transfer_journals, cache và mọi thư mục đích đều thuộc sandbox trước ghi. Nếu có đường tới dữ liệu thật, dừng và giữ bằng chứng. Không nhập catalog cũ, không chạy bảo trì trên hồ sơ chủ.
2. Chỉ fixture giả nhỏ, ảnh tổng hợp, snapshot tổng hợp phù hợp phiên bản, hai gốc và đích tách biệt. Không dùng OS file picker với thư mục thật hay thay setting Windows. Không gọi phân tích dài để tạo trạng thái. Không tắt verifier, giả report hoặc mở queue trái gate. Đường queue cần DEV hợp lệ. Chưa đủ môi trường thì ghi BLOCKED, không tính đạt.
3. Chụp bằng công cụ Qt cô lập đã được phép, không dùng màn hình desktop thật. Mỗi DPI mở tiến trình mới, đo devicePixelRatio thực và kích thước logic. Chọn QT_SCALE_FACTOR theo tỷ lệ mục tiêu chia cho DPR nền khi cần, giữ appearance/scale của fixture ở 100, tránh nhân đôi. Đánh dấu mô phỏng riêng với DPI Windows thật. Thử cửa sổ rộng và hẹp ở 100%, 125%, 150%. Lưu PNG cả cửa sổ và dialog gồm viền, ảnh riêng popup và trạng thái hover/focus. QWidget.grab không chứng minh native title bar, cần ảnh toàn cửa sổ bằng handle riêng ở môi trường tách biệt hoặc chờ owner. Không chụp màn hình khác.
4. Mỗi ảnh có revision, case, DPI yêu cầu và thực, geometry, font, motion, expected/observed. Chụp trước/sau cùng fixture. Rà cắt chữ Việt, nút ngoài khung, footer Gu, thanh tiêu đề chung, scrollbar, thanh hàng đợi dưới và danh sách mở rộng, mảng trắng, icon 16/24, tương phản cao. Báo riêng typing feel NOT_TESTED.
5. Trong 90 giây mỗi case, kiểm chuột, Tab và Shift+Tab, focus trả về, Enter/Esc, mũi tên, Space/Delete, Menu/Shift+F10, Ctrl+Z/Y trong mỗi view, popup, QLineEdit, QPlainTextEdit, spin và combo. Đổi lựa chọn bằng click, Shift, Ctrl, kéo trái, nhả ngoài, qua hitbox và double-click. Đúng ID và đúng một lần phát. Bấm ngoài detail không lọt xuống ảnh kế. Không đặt Esc chung cưỡng bức dialog bận.
6. Đối chiếu riêng ID thấy được, quyết định lưu, mask và danh sách trước COPY. Thử tất cả Đạt, vùng có Đạt ẩn, chỉ ID chọn, lọc chồng, reset, partial, undo xen manual, đổi target sau khi mở menu. Test Xem và Hiện kết quả độc lập. Gu kiểm biên, ẩn/khóa, hai cách lưu, bản nháp, thử, hủy, apply khi stale. Đối chiếu toàn bộ dòng liên quan trong inventory. Không xóa hoặc chép dữ liệu thật.
7. Kiểm queue/chuyển ảnh trên dữ liệu giả khi đủ guard. Thử rút, hủy, mở khi rảnh, restart, thu bảng, notification và lịch sử cùng nguồn khác lượt. Thử lỗi, JSON/CSV, thiếu nguồn, SHA khác, journal dở, đóng khi worker bận và xác nhận có/từ chối. Không ép vào nhánh cấm.
8. Smoke hiệu năng UI tối đa 60 giây mỗi bản trên cùng fixture 24 thumbnail đã có, trước/sau cùng DPI. Sau warm-up ghi thời gian sự kiện→paint, p50/p95 và max của 20 lượt hover, cuộn, chọn, mở/đóng, task/timer sống và số reset/decode/model. Không lọc lại. Hover không tạo decode, reset hoặc gọi model. Không còn animation sống sau đóng. Nếu xấu đi kiểm trace, không suy tốc độ lọc từ smoke.

## Gate hàng đợi Q0–Q7 · bắt buộc từ thiết kế tới nghiệm thu

Chạy từng dòng ở **100%, 125%, 150%** với cửa sổ hẹp và rộng, dữ liệu tổng hợp, tối đa 90 giây mỗi ca, Q7 tối đa 60 giây mỗi bản. Ghi ảnh toàn cửa sổ trước/sau, DPI thực, geometry, trạng thái, thao tác, ID giả và log theo từng ca. Kiểm trên fixture giao diện khi được phép, kiểm tích hợp với DEV có receipt thật. Tất cả đang NOT_TESTED. Không có môi trường thì báo BLOCKED cho phần cần chạy.

|Ca|Thao tác|Điều kiện đạt|
|---|---|---|
|Q0 Rỗng|Mở cửa sổ, hết thẻ, không có thông báo chờ|Không hiện thanh rỗng hoặc khung nổi, trạng thái và thống kê chính vẫn dùng được.|
|Q1 Một thư mục|Thêm một mục, quét khi chưa biết tổng, chạy, lưu|Mặc định chỉ thanh không viền trong footer. Có tín hiệu đang chạy khi 0/1. Mở thấy tiến độ từng pha, số và % đúng, không hiện xong trước commit.|
|Q2 Nhiều thư mục|Đang chạy, chờ, nhường, rút chờ, hủy có và không xác nhận, đang hủy|Đúng thứ tự và Gu. × theo state, rút khác hủy, đang hủy khóa thao tác lặp, không nhầm ticket khi trạng thái đổi.|
|Q3 Lỗi|Lô A/B/C, B lỗi cục bộ, theo dõi C|B có lý do và thông báo riêng. C tiếp tục, A và C mở đúng lịch sử. Không tạo kết quả thành công giả cho B. Lỗi hạ tầng vẫn giữ chặn an toàn.|
|Q4 Hoàn tất|Đối chiếu thông báo và lịch sử từng thư mục, tổng kết, Mở khi rảnh khi không còn active|Mỗi kết quả đã lưu có đúng run riêng, không nhân thông báo. Hiển thị đúng mục hủy. Ẩn thẻ không xóa lịch sử. Hết pending và không còn việc thì thu dọn phần queue.|
|Q5 Mở/thu|Bấm chính thanh hai lần, mở lại rồi đóng danh sách, thử Tab, Enter/Space, cuộn danh sách dài và đổi kích thước|Mỗi lần chỉ chuyển một trạng thái, thu về thanh, không hủy hay nhận nhầm ×. Không tự bung khi cập nhật. Thanh, danh sách, lưới, thanh chọn và trạng thái không chồng nhau.|
|Q6 Gián đoạn|Khởi động lại trên fixture, Tiếp tục, Để sau và Hủy ở các nhánh riêng|Giữ checkpoint và quyền nối, thiếu bằng chứng phải chặn. Hủy đúng phạm vi, không chạy trùng hoặc mất lượt trước.|
|Q7 Độ ổn định|Quan sát tối thiểu 20 cập nhật khi thu và mở, xem cả bước 9→10 và 99→100, tên dài, toast và giảm chuyển động|Ghi p50/p95/max thời gian sự kiện tới paint cùng bản gốc. Giữa các tick khi kích thước cửa sổ cố định, geometry lưới và footer, ảnh neo, scroll và focus không đổi. Không reset model, decode ảnh, khởi động animation bố cục hay nhân timer. Nếu giật hoặc che ảnh thì dừng và ghi trace.|

## G4 có điều kiện

build.cmd --check thiếu môi trường trong worktree, trọng số SFace không có ở đó. tools/package_windows.py:125,153,225 ràng buộc model chung của checkout và thư mục con dist. workflows/queue_receipt.py:102 kiểm đường dẫn EXE, report, model và build. Chép EXE sang candidate ngoài repo sẽ không giữ hợp đồng này. Đích yêu cầu hiện BUILD_BLOCKED_CONTRACT và BLOCKED_ENV. Không tự chuyển đích, tạo junction, sao chép model, cài dependency hay sửa packaging. Đề nghị Muse duyệt riêng phương án tương thích trước G4, kể cả nguồn model và interpreter pin. Không dùng checkout chính làm đầu ra.

Nếu đã có phê duyệt và giải pháp tương thích, chuyển mode trong plan, xác minh sạch source đã commit, dependency pin, hash/license và resolver thật. Tạo thư mục mới, không đổi code giữa build, kiểm exit, PE, hash, PyInstaller archive, report đúng SHA, không có models cạnh EXE và menu queue hợp lệ. Chỉ nhận BUILD_PASS khi đủ bằng chứng. Không handoff.

## Nhật ký nghiệm thu

Với GO chạy riêng, lưu ánh xạ run_id, generation, nguồn, số ảnh logic, mode/Gu hiệu lực, token fresh, từng lớp cache, provider, tải model, thời gian tường và từng pha, hủy/commit, snapshot, số nhóm và lý do. Dùng timing và trace liên kết chính xác. Thiếu counter là NOT_VERIFIED, live_unlinked không chứng minh đã chạy. Không dùng log cũ hoặc tự chạy benchmark. Tách CODE, TARGETED_CHECKS, BUILD, GUI_OWNER, REAL_RUN_EFFECTIVENESS, PERFORMANCE_EVIDENCE.

## Phạm vi Phase 2 sau GO

NO_BUILD. G3 bổ sung kiểm Boost cũ/mới và so AST của đường lưu, điều phối và hủy với a7e75e0 trong 30 giây. Qt cô lập theo protocol trên, không kích hoạt queue thật. G4 sau lệnh riêng được build dưới dist trong worktree rồi chép candidate ra thư mục bằng chứng. Cho phép dùng môi trường và model có sẵn ở checkout chính chỉ đọc. Thiếu pin, SFace hoặc bằng chứng phân giải hợp lệ thì dừng G4. Không coi bản sao ngoài dist là DEV hợp lệ nếu chưa qua kiểm tra.

## GO Phase 3 · NO_BUILD

So source với f4b67fa. Dùng lại ảnh trước hợp lệ. Qt cô lập theo protocol trên cho hai nhánh cài đặt, hai tab Gu, selector, budget, khóa, lưu, ví dụ, Thử, xác nhận và hủy. So từng ID, kiểm round-trip serialize với fixture và node migration nêu trên, thêm test_archived_profile_survives_rename_edit_delete và test_companions_and_expiry trên thư mục tạm riêng trong 60 giây. Giữ GUI_PENDING_OWNER. Chưa thử queue DEV, hiệu năng hoặc lọc thật.

## GO Phase 4 · NO_BUILD

So với ebb8876, chạy ảnh và tương tác Qt trên dữ liệu riêng ở ba mức hiển thị, gồm chân trang. Kiểm ID của quyết định, mask, COPY và hoàn tác, phím khi nhập, kéo, menu, mở và đóng ngoài. Smoke hover với 24 thumbnail theo protocol trên. Phi Qt trong 90 giây dùng test_tag_exclusion_export_exact_ids_and_revalidation và hai hàm trong tests/unit/test_gallery_selection.py. AST, LF, kiểm staged. GUI_PENDING_OWNER.

Phase 6 chạy lại nhóm kiểm xác minh, gồm test_companions_and_expiry. Ca gốc Phase 3 lỗi fixture, chỉ sửa khi có quyền. Ghi riêng ngoại lệ và phần NOT_TESTED nếu chưa xử lý.

Bổ sung cùng giới hạn phi Qt hai ca test_aggregate_variant_filter_only và test_unified_filter_choices_and_mask trong test_v9_ui_export_hotfix.py để bao phủ biến thể và tìm kiếm.

## GO Phase 5 · NO_BUILD

Qt cô lập ba tỷ lệ với fixture riêng, tái dùng ảnh Phase 4 đúng mốc. Kiểm ID, mask ẩn, hai nguồn cùng tên, click nền, chọn đại diện, cặp, đời worker và kết quả muộn. Mỗi case Qt tối đa 90 giây. Chạy có chọn lọc các hàm test_detail_outside_click, test_detail_live_decision, test_otis_detail_shutdown, test_v3_representative, test_v3_subject_controls, test_v3_merge_review. Phi Qt giới hạn 60 giây với test_table_toast và test_v3_merge_review. AST, LF, staged privacy. GUI_PENDING_OWNER. Phase 6/7 cần đo lại p95 cuộn và popup trên DEV nếu đủ điều kiện, giữ ngoại lệ fixture Phase 3.

Bổ sung test_group_review_actions. Các ca logic gọi riêng qua runpy, có import PySide6 gián tiếp trong test_v3_merge_review, không dựng ứng dụng trong process logic. Giữ tách biệt với test Qt mô phỏng.

