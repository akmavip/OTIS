# Điểm tiếp tục · 28/12/2026

[Kế hoạch](00-README.md) · [Biên](01-SOURCE-IMPACT-MAP.md) · [QA](QA-MANIFEST.md) · PLAN_CONTRACT_ACK=v2.1 · D001–D035 · NO_BUILD.

**Hiện tại · G3 hoàn tất.** CODE_COMPLETE · TARGETED_CHECKS 18/18 · BUILD NOT_REQUESTED · GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED.

## Mốc tạm dừng trước khi đổi phiên

G0 đã đọc AGENTS, contract 00–04 và 06–10, brief, trạng thái, SPEC và hồ sơ đánh giá AI. HEAD 3ae7f49. Đã kiểm tra quota phiên trên metadata. WAIT_QUOTA trước G2 do phần còn lại gần mức dự phòng và không đủ bảo đảm hoàn tất các nhóm. Kiểm lại quota hiện hành trước khi tiếp tục. Chưa nâng v2.1, chưa thay đổi mã hoặc đóng P1. GUI_PENDING_OWNER, EFFECTIVENESS_NOT_TESTED, PERFORMANCE_NOT_TESTED. Không build, commit hoặc push.

## Tiếp tục G0–G1

PLAN_CONTRACT_ACK=v1.2 (điểm vào cũ) · PLAN_CONTRACT_ACK=v2.0 (repo chính) · D001–D032 · NO_BUILD. Đã đối chiếu 00–10, brief, state, SPEC 01–04, bản đồ AI, rủi ro và hồ sơ này. Dùng quy tắc chặt hơn của checkout chính. Giữ giới hạn non-Qt D004/D011 dù hướng dẫn TDD chung đề nghị full suite. Phiên mới đủ quota, bỏ WAIT_QUOTA. Nhánh và upstream cục bộ như master, 62 thay đổi gồm hồ sơ này, chưa có diff src. Đã rà resolver checkout, build.cmd, kiểm tra archive và hash trong packager, catalog v3, cache và chẩn đoán. Không dùng dữ liệu thật, không xuất bản.

G2 · PLAN_CONTRACT_ACK=v2.1 · D001–D035 · NO_BUILD. Áp dụng thêm hướng dẫn AI đã đọc, sáu câu trong biên tác động và QA. Giữ D001–D032.

## G2–G3 · Kết quả tại checkout chính, chưa commit

- R12 trước sửa 5 lỗi và 1 đối chứng đạt. Sau sửa 6/6 đạt. Tách phương thức thật bằng AST, kiểm tra ghi đích, lưu trực tiếp, rollback SQL và nhập JSON, không nạp Qt. Đường lưu Gu và lọc lại chỉ rà caller cùng biên transaction.
- R13 đối chiếu điều kiện thoát, mốc hơn 30 ngày, dữ liệu còn lại và dọn thủ công. Chỉ sửa tài liệu, không chạy bảo trì.
- R15 trước sửa lọt 3 ca mâu thuẫn, 6 đối chứng đạt. Sau sửa 9/9 và ca loại trừ theo tag đạt. Ảnh và dữ liệu trộn do test tạo. Xác nhận đường nhập lịch sử, chưa thấy bằng chứng phân tích thông thường tạo lỗi. Không thực hiện COPY.
- R01 tái hiện lẫn lỗi cũ. Sau sửa 2/2 đạt. Chọn toàn bộ lô còn việc, tính cả mục kết thúc chưa ẩn. Dùng truy vấn hiện có, không cần thay Card, render hay _finish. Rà tĩnh ưu tiên thông báo và hai bộ đếm.
- Check quality trả 0 với 35 D-ID, 49 trang, 433 đường dẫn nội bộ. AST, git diff --check, Ruff lint và format trên 3 test mới và công cụ đạt. So Ruff 5 tệp ứng dụng với HEAD, không thêm cảnh báo, còn 54 cảnh báo cũ. Giữ module lớn để không trộn refactor với sửa lỗi. Rà một lượt phạm vi, 73 tệp cục bộ không có cảnh báo mẫu riêng tư, index không thay đổi.
- Dấu kiểm SHA-256 của 5 tệp src thay đổi và 3 test P1 theo thứ tự đường dẫn tương đối, mỗi đường dẫn UTF-8 dạng POSIX, byte 0, nội dung gốc liên tiếp: 0fdf1ff3734895406a52878a74c6228e486c1287fb5af436e810e5afa1edd1fd.
- Giữ nguyên brief vì mục tiêu và người dùng không đổi. Không thay schema, mô hình, thuật toán, cache, hạn lưu, tệp nguồn người dùng hoặc EXE. Không có quyết định kiến trúc mới cần ADR. Không stage, commit, push, build hoặc bàn giao.
- Bước kế tiếp khi có bản chạy phù hợp là [nghiệm thu của chủ dự án](../../../../SPEC/06_LO_TRINH_PHIEN_BAN_TIEP_THEO.md). Chỉ phân tích log thật theo đúng lượt. Không dùng EXE cũ để xác nhận thay đổi này.
