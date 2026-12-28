# Phase 4 · Lưu và mở lại Gu

[Hợp đồng v1.1](../engineering-contract/00-START-HERE.md) · [Plan v2](PLAN-V2.md) · [Checkpoint](EVIDENCE-LOG.md)

PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD · GUI_PENDING_OWNER. Đọc AGENTS, hợp đồng 00–04, 06–07, brief, phạm vi QC và checkpoint. G0 tại 2f6fd7b, overnight/2026-12-27-quality-perf sạch, trùng upstream. Dùng một checkout và Python .venv-build. Chỉ SQLite giả, AppData và TEMP riêng dưới build/overnight-20261227. Không Qt, không phiên thật hoặc ảnh. Không đổi thuật toán, Gu mặc định, trần, schema DB, cache, model dùng chung, lịch sử hay EXE. Không có blocker ở G0.

## Q9 · Chế độ trên bản lưu

G1 EDIT otis_profiles.saved_profile_title, desktop/profile_editor.py ProfileController.show_history và show_snapshot, tests/unit/test_gu_copy.py. READ_ONLY ProfileStore.save/set_default/snapshot, mode_key, template của describe_diff và đường ghi phiên. Giữ nguyên tên, version và chế độ máy lưu. Chỉ nhãn người dùng phải khớp mode_key như thanh trạng thái. Rủi ro hiển thị sai phiên cũ hoặc đổi nhầm cơ sở so sánh thông số. Không di trú dữ liệu.

- Trước sửa, probe.py trong q9-history-before lưu bản sao Thận trọng selector 4 vào SQLite giả, đặt mặc định rồi đóng và mở kết nối mới. default trả cautious, snapshot có mode less_review và cautious_review_version=1. Đánh giá riêng hai biểu thức tiêu đề từ AST trên chính snapshot cho “Ảnh thử · Bản lưu 1 · Ít duyệt” cả hai chỗ. Assertion yêu cầu Thận trọng thất bại, exit 1, không nạp Qt. Lỗi ở phần hiển thị, chưa thấy mất chế độ đã lưu.
- G3 chạy python -B -m pytest -q -p no:cacheprovider, timeout 90 giây, test_saved_profile_title_after_reopen và test_legacy_profile_titles trong test_gu_copy.py. AST hai chỗ dùng chung hàm, git diff --check. G4/G6 bỏ qua. G5 chủ đối chiếu nhãn khi rê chuột trên Chi tiết và tiêu đề khi mở ở hai chế độ.

- Sau sửa, hai chỗ gọi saved_profile_title(saved) dùng mode_key. AST kiểm đúng cả hai caller, ba tệp Python LF, git diff --check sạch. q9-history-after/receipt.json exit 0, 3 qua trong 0,61 giây. So lại tên, version, default và nội dung snapshot thật của DB giả sau mở lại. Chưa kiểm hiển thị GUI.

## Q10 · Nâng cấp Gu có sẵn cấu hình V10

- G1 EDIT otis_profiles.ProfileStore.upgrade_delivery và tests/unit/test_gu_copy.py. READ_ONLY ProfileEditor.upgrade_profile/duplicate → persist, ProfileStore.alternate_delivery/save/snapshot, validate_decision_policy, keep_budget.budget_options. Phạm vi chỉ bản nháp khi người dùng yêu cầu nâng cấp hoặc nhân bản. [Quy ước lưu cấu hình độc lập](../superpowers/plans/2026-12-26-otis-gu-copy/01-SOURCE-IMPACT-MAP.md) và [nâng cấp dùng selector đã lưu](../superpowers/plans/2026-12-26-otis-v10-jpg/01-SOURCE-IMPACT-MAP.md). Không sửa cấu hình gốc, không tự nâng cấp khi đọc, không tạo budget nếu bản lưu không có.
- Repro tại c133c19, q10-alternate-before/receipt.json, exit 1. Tạo bản sao V10, lưu cấu hình V1 làm chính và V10 làm alternate qua API hợp lệ. Khi dựng lại V10, giới hạn đơn/đôi/nhóm/tĩnh 8/2/3/4 thành 6/3/1/1, thời gian 15 giây tắt thành 45 giây bật, khoảng 35–40 thành 25–30. Một cấu hình V10 cũ hợp lệ không có keep_budget gây KeyError ở bước sao chép target từ V1. Editor chỉ bắt ValueError. Hai triệu chứng cùng do vẫn chạy nhánh chuyển đổi lần đầu sau khi đã tìm lại V10.
- Hướng sửa giới hạn ở alternate selector 4 đã tồn tại. Kiểm hợp lệ và dùng lại nguyên cấu hình đó. Các tham số chung của Gu vẫn đi theo bản nháp. Rủi ro gán nhầm thời gian V1 lên V10 hoặc vô tình bật ngân sách. Nếu không có alternate V10, giữ cách chuyển đổi V1 cũ. G3 pytest 90 giây test_restore_saved_v10_recipe, test_first_upgrade_imports_legacy_limits, test_switch_recipe_and_legacy_opt_in trong test_gu_copy.py và test_upgrade_keeps_history trong test_v10_gu_jpg.py. G5 chủ kiểm Cập nhật cách chọn ảnh, Nhân bản gu và Hủy trên bản thử.

- Sau sửa, trả về bản V10 đã kiểm hợp lệ trước bước chuyển V1. Với V10 có sẵn, dùng thời gian và giới hạn đã lưu riêng của V10, kể cả khi V1 hiện tại khác. V1 vẫn được lưu riêng khi lưu lại hoặc nhân bản. Với V10 chưa từng lưu, chuyển các giới hạn từ V1 như cũ. q10-alternate-after/receipt.json exit 0, 6 qua trong 0,94 giây. AST và diff sạch. Chưa kiểm trực tiếp hộp thoại.

## Q11 · Lỗi ghi giữa chừng và hai kết nối cùng sửa

- G1 READ_ONLY ProfileEditor.persist → atomic_write, ProfileStore.save / save_factory_delivery / set_default / delete. G3 chỉ fixture SQLite riêng trên đĩa, 90 giây, test_profile_write_rollback và test_stale_profile_edit trong tests/unit/test_gu_copy.py. EDIT hai test và tài liệu. Buộc SQLite từ chối ghi bước cuối để kiểm rollback sau khi ghi dở, sau đó xác minh kết nối khác mở được, không còn giao dịch treo và bản cũ không ghi đè được bản mới. Không gọi Qt hoặc thay đổi app nếu chưa có lỗi.

- q11-rollback/receipt.json exit 0, 2 qua trong 0,63 giây. Hai trigger TEMP từ chối ghi bảng budget sau cập nhật shoot_options và từ chối đặt mặc định sau khi tạo Gu. Mở lại vẫn đúng bản ban đầu, không có Gu lưu dở, có thể lưu lại thành công. Hai kết nối cùng mở bản 1, sau khi kết nối thứ nhất lưu bản 2 thì kết nối thứ hai không thể dùng bản 1 để ghi đè hoặc xóa. Không cần sửa đường giao dịch. Chưa mô phỏng mất điện hay hỏng tệp DB.

## Kết luận

Q9 `c133c19`, Q10 `d48c41e`. Các receipt bên dưới build/overnight-20261227/ ghi lệnh, HEAD nền trước commit, exit và kết quả. Các bản sửa hẹp, không đụng dữ liệu thật. 11 ca qua theo ba nhóm, kiểm AST, LF và git diff --check. CODE_COMPLETE · TARGETED_LOGIC_PASS · BUILD_NOT_REQUESTED · GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED. DEV 036014f trước đó chưa chứa hai sửa này. Chờ Muse QC.
