[Kế hoạch](00-README.md) · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · DEV_CANDIDATE

G0/G1 · Đã đối chiếu Git, luật, phạm vi và QA. Phiên [private-id], generation 3, 100cedea3900, workflow 3, RAW_ONLY, NEW Ít duyệt, selector 4, raw_quality_version 4 thiếu context_review_version. sample_344/sample_345 bị Bỏ vì mờ, sample_346 vì mắt. Không sửa ảnh hay phiên. Không có blocker. GUI_PENDING_OWNER.

## Kết quả rà soát

- Hai điều kiện làm lệch kết quả. enable_raw_quality_revision chỉ cấp xét ngữ cảnh cho ID otis. snapshot_settings bỏ phiên bản đo nếu đổi ID và chỉ giữ xét ngữ cảnh cho otis. Thiếu xét ngữ cảnh ảnh hưởng mờ cục bộ, dấu hiệu nhắm mắt bất đồng và bước đổi ảnh dư lấy đại diện thiếu trong khoảng tỷ lệ v9. Thiếu phiên bản đo có thể tắt ưu tiên so cặp gần, kiểm mặt bàn, gợi ý mời bàn ở nguồn hỗn hợp và xét rung hai kích thước. Đường dự phòng rung RAW v2 của Phase 10 vẫn còn khi đã mất phiên bản.
- Rà nhánh FACTORY, otis, delivery_owner, custom_delivery_version, mode_key, selector, phiên bản đo và xét ngữ cảnh trong src. Kiểm đường tạo, nhân bản, lưu, đọc lại, đổi chế độ, thử, áp dụng, chọn đại diện, quota, bảo vệ và hiển thị. Các nhánh riêng còn lại phục vụ lưu và bảo vệ Gu gốc, di trú, xác thực nguồn cấu hình, đường dự phòng hoặc phiên cũ. Không phát hiện thêm điều kiện chỉ dành cho Gu gốc làm lệch phân loại của bản sao V10 cùng cấu hình. Gu đã chỉnh vẫn giữ tiêu chí và hạn mức riêng.

## G2–G3

- CODE_COMPLETE trên 400d1a8 cộng thay đổi cục bộ. Xét ngữ cảnh v2 cho phân tích mới Ít duyệt V10. Cùng quy trình hợp lệ thì giữ phiên bản đo của phiên dù đổi ID, giữ phiên bản xét ngữ cảnh đã có khi vẫn Ít duyệt. Thận trọng có quy tắc riêng. Khi chủ động thử hoặc lọc lại bằng Ít duyệt, cho phép bổ sung xét ngữ cảnh còn thiếu trên phép đo v4. Không thay phiên khi chỉ mở, không viết cờ vào kho Gu. Không suy ra phiên bản đo từ bản nháp. Phiên mất hẳn phiên bản đo cần phân tích mới để nhận đầy đủ cơ chế. Không thay tệp dữ liệu, model, ngưỡng, EXE hoặc thuật toán nhận diện.
- TARGETED_CHECKS_PASS. .venv-build Python -B gọi pytest qua subprocess timeout 120 giây theo [manifest](QA-MANIFEST.md). Biên nhận cục bộ build/gu-inheritance-400d1a8/{red,green1,parity}/results.xml và output.log. RED exit 1 với 2 ca mờ trả Bỏ, 1 ca mất so cặp gần và 1 ca thiếu tham số cho lọc lại. GREEN exit 0, 26 đạt, 14 bỏ qua theo selector. Đối chiếu bổ sung toàn bộ cấu hình hai chế độ cùng đường đổi chế độ và chống nhận nhầm phiên bản từ bản nháp, 4/4 exit 0, nằm trong 26 ca. AST 6 tệp và git diff --check sạch. Tự rà soát các đường gọi trong bản đồ tác động.
- Đối chiếu Python -B trong RAM, exit 0. Trace [private-id], run ID ở G0, SELECT mode=ro query_only đúng 3 asset [private-id], [private-id], [private-id]. Tái hiện khớp toàn bộ policy_result 3/3 trước. Thử evaluate trên số đo lưu với NEW lọc lại, bản sao lọc lại, cấu hình phân tích mới của bản sao. Cả ba cách đều thành Duyệt cho sample_344 (mờ và mắt), sample_345 (mờ), sample_346 (mắt). Chưa chạy lại gom nhóm, hạn mức hoặc nhận diện. Đây là kiểm tra quyết định, không phải phiên thực mới.

G4/G6 NOT_REQUESTED · G5 GUI_PENDING_OWNER · REAL_RUN_OBSERVED ở bản cũ, EFFECTIVENESS_NOT_TESTED sau sửa · PERFORMANCE_NOT_TESTED. Sau khi có bản chạy mới, chủ xem thử trước khi áp dụng vào lịch sử, kiểm lại ba ảnh và khóa tay. Chưa commit hoặc push.

## Tiếp tục theo phê duyệt commit cục bộ và build EXE

G0–G2 · PLAN_CONTRACT_ACK=v1.1 · D001–D016. Đọc lại AGENTS, hợp đồng 00–04, 06–07, kế hoạch, tác động, QA và checkpoint. HEAD 400d1a83fd2b053578c7b9b5f9b2c9560753787d trên overnight/2026-12-27-quality-perf, trước origin cùng nhánh 1 commit. Đúng 6 tệp Python đã sửa trong [bản đồ tác động](01-SOURCE-IMPACT-MAP.md) và 4 tài liệu mới cùng thư mục (00-README.md, 01-SOURCE-IMPACT-MAP.md, QA-MANIFEST.md, PROGRESS.md). Không sửa lại mã hoặc kiểm thử. Rủi ro chính là gán nhầm phiên bản đo, đổi kết quả lịch sử hoặc làm mất bảo vệ khi đổi Gu. Không có blocker G0.

G3 · Chạy lại GREEN theo manifest trên 6 tệp Python của bản sửa, pytest exit 0, 26 passed, 14 deselected trong 3,71 giây. Khớp 26 ID với green1, không lỗi, không skip. AST 6/6 và git diff --check sạch. Biên nhận build/gu-inheritance-400d1a8/resume/{results.xml,output.log,sources.json} trước khi ghi dòng này.

G4 · DEV_CANDIDATE sau commit. Biên nhận riêng trong dist/dev-candidate-<commit12>-<suffix>/build-report.json. G5 GUI_PENDING_OWNER, EFFECTIVENESS_NOT_TESTED, PERFORMANCE_NOT_TESTED. Chủ kiểm ba ảnh, khóa tay và hai chế độ theo manifest, ghi run ID, generation, nguồn và số ảnh, Gu, lọc mới hay lọc lại, log thời gian và phiên bản EXE để đối chiếu. G6 bỏ qua, không push hoặc merge.
