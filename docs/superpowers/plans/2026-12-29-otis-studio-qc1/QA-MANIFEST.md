# G3–5 · Bằng chứng duy nhất cho QC1

Trạng thái tại [checkpoint](PROGRESS.md). D014 mỗi lỗi có một ca chứng kiến và tối đa hai lần khắc phục có căn cứ. Dừng phần liên quan sau hai lần chưa giải quyết hoặc timeout. Không chạy lại phần không đổi.

- Tài liệu, 30 giây mỗi lệnh — git diff --check, kiểm link và khoảng trắng cả file mới, node --check cho JS tách qua stdin, xem mẫu HTML. Không suy ra GUI Qt.
- Mỗi nhóm sửa Python, 30 giây — git diff --check và python -B -c "import ast,pathlib,sys; [ast.parse(pathlib.Path(p).read_text(encoding='utf-8-sig')) for p in sys.argv[1:]]" kèm danh sách file đã đổi.
- Khi đổi logic thuần, dùng interpreter đã ghim, python -B -m pytest -q kèm đúng selector dưới, 60 giây/nhóm. Các node test_studio_qc1 là dự kiến, chỉ tạo khi có logic tương ứng, không import Qt. Kiểm ca lỗi trước, kết quả sau. Chỉ vẽ thì kiểm tĩnh và chủ dự án thử GUI.

|Bước|Selector trong tests/unit/|Chủ dự án thử trên ứng dụng|
|---|---|---|
|5|test_studio_qc1.py::test_sidebar_restore|Cây sâu, cuộn ngang, kéo hai biên, thu/mở, resize, mở lại, nhấp đúp. Giữ footer|
|6|test_studio_qc1.py::test_action_availability, ::test_refilter_anchor, ::test_copy_scope và test_fast_refilter.py::test_refilter_uses_saved_measurements_when_nothing_changed, ::test_full_analysis_requires_confirmation, ::test_pending_refilter_rechecks_scope|Cuộn nhanh rồi nhấn từng lệnh, bấm lặp, hủy chờ, thiếu số đo, kiểm tab và neo. Tải thật phải khóa. Đổi tập Đạt trước xác nhận COPY, không chép nhầm|
|7|test_studio_qc1.py::test_pending_and_resume|Đơn, nhiều thư mục, lỗi, hủy, restart, chuông hai lần, hủy chờ, mở khi rảnh. Thử riêng pause thật, checkpoint hợp lệ, lịch sử hoàn tất và album khác. Không xuyên click|
|8|test_studio_qc1.py::test_save_default nếu đổi logic lưu|Gu cũ, reset, thử, áp dụng, hủy tên, lỗi ghi, Esc/× nháp sạch và bẩn. Mở lại mặc định, kết quả cũ nguyên vẹn|
|9|test_studio_qc1.py::test_tag_priority|Ảnh ngang/dọc, 4 icon, tag dài, +N, ẩn kết quả, hover, focus, kéo chọn, phím, tương phản cao|
|10|test_gallery_selection.py::test_gallery_batch_actions và test_gallery_selection.py::test_disjoint_selection_history|Chọn hỗn hợp, chỉ biến thể hợp lệ bị loại, đổi tab, chọn ẩn, hoàn tác/làm lại. Quyết định giữ nguyên|
|11|test_studio_qc1.py::test_filename_order|Tên 2/10, tiền tố, cùng stem khác đuôi/thư mục, trước lọc, lịch sử, mọi tab và view, trước/sau, rời tab. So nhóm và ghép|

Bước 12 dùng bản sao phiên 576 đã có ở 100/125/150%, cùng trạng thái trước/sau. Mẫu 3.000 tên chỉ đo sort thuần nếu cần theo Q66. Không chạy lại toàn album. Chủ dự án nghiệm thu GUI. Khi có lượt thật, đối chiếu đúng build, run, thời gian, footer, log worker và snapshot chỉ đọc, phân biệt cache và phân tích mới. Thiếu bằng chứng ghi NOT_TESTED.

Sau bước 12 · R1/R2 chỉ đổi giao diện. Kiểm AST trước/sau trong 30 giây, chỉ chấp nhận vùng keep của delegate, không để nút trước/sau mang thông báo, kiểm đường gọi cập nhật nhãn và điều hướng. Kiểm tĩnh các ca Qt, không chạy Qt. Chủ dự án thử thân ảnh tại (20, 45), kéo chọn, nút thật ở thẻ rộng/hẹp và ảnh chờ. Thử ảnh cùng cảnh đến trước, sau, hai phía, không thêm ảnh, đổi ảnh và hàng Cần duyệt. So ID, nhãn, hai nút và phím. R3 chờ chứng cứ riêng.

Bước 13 chỉ khi được phép. Trước từng commit kiểm staged diff, danh tính, message và python -B tools/check_staged_privacy.py. DEV tối đa 15 phút, kiểm model manifest, resolver trong EXE, không sidecar. Ghi receipt ngoài Git. Không cài thêm gói hay ghi đè bản cũ.
