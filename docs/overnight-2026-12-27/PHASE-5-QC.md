# Phase 5 QC · 27/12/2026

[Hợp đồng v1.1](../engineering-contract/00-START-HERE.md) · [Kế hoạch](PLAN-V2.md) · [Checkpoint](EVIDENCE-LOG.md) · [Phiên gốc](RAW-576-SETUP.md)

PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD. Mốc kiểm tra là 2901413 trên overnight/2026-12-27-quality-perf. Ba thay đổi hiển thị trong mã nguồn. Không thay đổi quyết định nào trong 576 ảnh khi giữ nguyên thiết lập. Setup 100cede trên Drive và EXE gốc giữ nguyên.

## 1. Menu chọn nhiều ảnh

- Tái hiện từ bằng chứng Windows của bản đã phát hành. Chọn 6 ảnh Đạt không có biến thể rồi bấm phải. Trong `windows1/disabled0.jpg`, “Tắt biến thể khác” cùng màu vàng với “Đã chọn 6 ảnh” dù đã khóa. So với `windows1/context0.jpg` khi chọn 20 ảnh có biến thể, lệnh khả dụng lại nhạt hơn.
- `PhotoGrid._batch_menu` đặt màu vàng cho mọi mục bị khóa. `PhotoMenu.initStyleOption` chỉ đổi bảng màu của lệnh đang bật. Sửa đúng một giá trị QSS trong `photo_grid.py` từ #ffcf59 sang #7f8999 như menu trong `otis_actions.py`. Dòng đếm cũng chuyển xám vì là mục bị khóa, vẫn có vạch phân cách. Không đổi cách chọn, phím tắt, điều kiện bật hay xử lý sự kiện.
- So từng byte với 2901413 sau thay đúng mã màu. `selection.py` dựng ReviewFilterIndex trên snapshot, 38 biến thể trong 172 Đạt. Hai vùng chọn dựng lại cho kiểm thử logic gồm 6 ảnh thường và 18 ảnh thường cộng A128, A142. Lần lượt có 0 và 2 biến thể. Tắt cho 172 và 170 ảnh đủ điều kiện xuất, chỉ ẩn A128, A142 ở ca thứ hai. Bật lại khớp tập 172 ID. Chưa xác nhận màu hiển thị sau sửa trên Windows.

## 2. A263 · Nền tối phía trên bó hoa

- Xem ảnh thật và vùng phóng to ở `screens/A263.png`. Khung trên nền tối sát hoa không có mặt người. Hộp chuẩn hóa x/y/rộng/cao 0,2052 / 0,0056 / 0,2802 / 0,2044. Điểm nét 0,sample_049, độ sáng 0,1266. Bản cũ hỏi về độ nét của “vùng mặt chủ thể”.
- `face._face_hits` thu điểm mốc từ ảnh cắt và toàn khung. Snapshot không chỉ ra nhánh phát hiện cụ thể. `_measure_one` gán VALID khi các điểm mắt nằm trong ảnh và khoảng cách hai mốc mỗi mắt đạt 4 px. Điều này chưa chứng minh có mặt thật. `classify_subject_roles` chọn PRIMARY với duy nhất GEOMETRIC_PROMINENCE, độ tin cậy MEDIUM. Cả hai mắt, mũi, miệng đều UNCERTAIN và bộ phân vùng báo foreign_fraction 1,0. `context_review._other_focus` đã nhận ra mơ hồ nên chuyển BLUR sang Duyệt.
- Không loại vùng phát hiện hoặc tự nâng ảnh. A246, A274 và A276 cũng có tín hiệu hình học cùng bốn vùng thiếu chắc chắn nhưng mỗi ảnh có ba vùng mặt. Bỏ mọi vùng như vậy có thể che lỗi thật. Đề xuất trước khi thay detector là kiểm chứng độc lập trên mẫu nền tối, mặt bị che và mặt sát mép đã gắn nhãn, rồi phát lại từ trước bước chọn chủ thể. Replay Fit không đủ chứng minh an toàn cho thay đổi này.
- Sửa ở lớp hiển thị. `detail_decision.uncertain_blur_region` chỉ xét một quan sát SUBJECT, đúng một vùng BLUR hợp lệ khớp ID và thỏa `_uncertain_detection`. Khi Duyệt vì mờ, hỏi người dùng kiểm tra đó có phải khuôn mặt và kiểm tra độ nét chủ thể. `PhotoDetailDialog` giữ khung và ảnh phóng to, đổi nhãn thành “Vùng nghi là khuôn mặt” và cập nhật tên đọc hỗ trợ. Không ghi lại snapshot.
- `test_blur_review_does_not_assume_a_single_unconfirmed_face` thất bại trước sửa vì câu hỏi mặc định, sau sửa đạt. Đối chứng từng vùng rõ, mặt ghim và nhiều mặt giữ câu hỏi cũ. So `detail_summary(record, None)` với 2901413 trên 576 ảnh, chỉ A263 đổi câu hỏi. Điều kiện đổi nhãn cũng chỉ đúng ở A263. Quyết định vẫn Duyệt/BLUR, 0 ảnh đổi nhóm.

## 3. A572 · Đổi suất theo chế độ

Ảnh thật ở `screens/A572.png`. Vùng BLUR nằm góc dưới phải (x 0,92375, y 0,72915), hai mặt chính ở giữa đạt điều kiện nét của [T2](PHASE-2.md). A572 là thành viên cụm bàn, trước Fit ở Duyệt/BLUR, ngoài 411 ứng viên. `finish_fit` gọi `_hard_range` với phiên bản 9 và cờ xét ngữ cảnh. Sau khi cắt bớt, `range_coverage.exchanges` trao A238 cho A572, A239 còn làm neo. Marker CLEAR_GROUP khiến `core._table_coverage_disposition` trả KEEP/TABLE_COVERAGE_CLEAR_GROUP. Hai cặp khác là A430 → A084 và A140 → A518.

| Cấu hình | Đạt | Dự phòng | Duyệt | Bỏ | A572 |
|---|---:|---:|---:|---:|---|
| 25–30% | 172 | 240 | 68 | 96 | Đạt |
| 172 tuyệt đối | 172 | 239 | 69 | 96 | Duyệt |
| 160 tuyệt đối | 160 | 251 | 69 | 96 | Duyệt |
| 160 giữ cuối loạt | 212 | 199 | 69 | 96 | Duyệt |
| 300 giữ cuối loạt | 300 | 111 | 69 | 96 | Duyệt |
| 25% tuyệt đối | 144 | 267 | 69 | 96 | Duyệt |
| Trở về 25–30% | 172 | 240 | 68 | 96 | Đạt |

Khi chuyển từ khoảng sang đúng 172, A084 và A518 từ Đạt sang Dự phòng, A140, A238 và A430 từ Dự phòng sang Đạt, A572 từ Đạt sang Duyệt. Sáu thay đổi nhóm này xảy ra cả trước và sau bản sửa UI. Có 198 bản ghi khác ít nhất một trường khi so hai chế độ vì marker Fit và Range khác nhau. Không có ID Bỏ nào thay đổi. Số lượng và phần trăm dùng `_fit` theo PD-F2, chỉ chuyển ứng viên giữa Đạt và Dự phòng. Kể cả 300 suất vẫn không có bước đổi với ảnh Duyệt. Đúng phạm vi T2, giữ nguyên quy tắc.

## 4. Cảnh báo lịch sử

- `StorageDialog` đã nêu xóa vĩnh viễn sau 30 ngày. Xác nhận dọn thủ công chỉ dành cho cache và nhật ký. `HistoryDialog.forget_selected` xác nhận khi xóa từng phiên. Trước sửa, danh sách lịch sử thiếu cảnh báo tự xóa.
- `app.main` gọi `maintain` sau vòng lặp khi mã thoát bằng 0 và đã đóng kho lịch sử. Không có xác nhận ở bước này. `_expire_history` tính từ lúc tạo phiên theo UTC. Thêm nhãn xuống dòng ngay trên danh sách, nêu thời điểm, phạm vi xóa vĩnh viễn và dữ liệu được giữ. Không thêm hộp thoại, đổi thời hạn hay sửa cơ chế dọn.
- Bảy ca `test_storage_maintenance.py` trên dữ liệu giả đạt. Đúng 30 ngày chưa hết hạn, thêm một giây thì hết hạn. Dọn thủ công giữ cả hai phiên 29/31 ngày. Dọn tự động chỉ còn phiên 29 ngày trong lịch sử, Gu và bằng chứng học còn nguyên. Lỗi xóa quay lui giao dịch. Không mở kho thật.

## Biên nhận và nghiệm thu

- Dưới `build/overnight-20261227/`, ảnh cũ ở `supervisor-setup-raw-100cede/`, mã và kết quả thử cục bộ ở `phase5-qc/`. Không đưa ảnh, DB hay tên RAW vào Git.
- Dùng .venv-build với PYTHONPATH=src, Python -B. `python -B -m pytest -p no:cacheprovider -q tests/test_context_review.py tests/test_range_coverage.py tests/unit/test_storage_maintenance.py` đạt 16/16, 2,91 giây, exit 0, checks.xml. AST 5 tệp Python đạt. Đã sửa dấu xuống dòng CRLF trên các dòng mới trong tệp hỗn hợp, git diff --check sạch.
- `replay.py before` và `replay.py green` exit 0, before.log và green.log. Catalog thử [private-id], xác minh SHA-256 report-final.json theo biên nhận gốc. Bản sao RAM bỏ marker CLEAR_GROUP, hoàn nguyên RANGE/OVER, dùng PreviewBudget.try_fit, theo dõi cặp trao đổi. Ở cấu hình gốc và khi quay lại, 0/576 sai khác trên chín trường gồm quyết định và lý do hiển thị, final_action, final_reason, marker, nhóm, đại diện, ảnh thay thế, lựa chọn tay, bảo vệ ghép. Chỉ replay Fit, không chạy lại nhận diện hay đo tốc độ.
- CODE_COMPLETE · TARGETED_CHECKS_PASS · NO_BUILD · GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED. Khi có bản thử sau này, chủ kiểm màu menu với 0 và 2 biến thể, xem nhãn A263 rồi mở ảnh mặt rõ, đối chiếu A572 khi đổi mục tiêu và kiểm tra cảnh báo lịch sử trên dữ liệu thử. Không dùng bản đã phát hành để nghiệm thu thay đổi này.
