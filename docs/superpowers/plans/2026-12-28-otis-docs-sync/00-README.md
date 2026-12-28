# Đồng bộ tài liệu OTIS · 28/12/2026

[Contract](../../../engineering-contract/00-START-HERE.md) · đã đọc v1.1, 01/02/03/06/07/04/05, chuyển sang v1.2 trong phạm vi chủ dự án duyệt. PLAN_CONTRACT_ACK=v1.1 · D001–D016 · NO_BUILD.
[Phạm vi](01-SOURCE-IMPACT-MAP.md) · [Kiểm tra](QA-MANIFEST.md) · [Checkpoint](PROGRESS.md).

Mục tiêu là một điểm bắt đầu cho người dùng và agent, SPEC bám source, quy định riêng tư và Git. Chủ dự án yêu cầu đồng bộ cả nhánh chính. G0 đã đọc hồ sơ multi-folder-queue và kiểm tra cả hai checkout sạch. G1 trỏ theo bảng tác động. G2 viết tài liệu và quy tắc ngăn đưa dữ liệu vào Git. G3 kiểm tra tĩnh. G4–G5 không build, không mở app hoặc dữ liệu thật. G6 chỉ fast-forward main, v9/update, overnight/2026-12-27-quality-perf khi đúng tổ tiên và không thay đổi đồng thời. Không cấp quyền merge cho công việc khác.

Điểm đầu tại overnight/2026-12-27-quality-perf, HEAD 55a8469, upstream chậm 61 commit, main chậm 434, v9/update trùng HEAD. Dừng nếu remote dịch chuyển hoặc có sửa đổi ngoài phạm vi. Không reset, không đổi lịch sử, không phát hành EXE. Khôi phục tài liệu bằng commit sửa riêng khi được duyệt.
