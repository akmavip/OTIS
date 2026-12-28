# Checkpoint đánh giá AI

[Phạm vi](00-README.md) · [Biên](01-SOURCE-IMPACT-MAP.md) · [QA](QA-MANIFEST.md) · [Quy chuẩn thực hành](../../../architecture/AI-DEVELOPMENT.md) · [Đánh giá](../../../architecture/AI-REVIEW.md) · [Rủi ro](../../../RISKS.md).

PLAN_CONTRACT_ACK=v2.0 · D001–D032 · NO_BUILD. G0–G1 tại checkout chính, nhánh overnight/2026-12-27-quality-perf, HEAD 3ae7f49 khớp upstream cục bộ. Chỉ dẫn cũ nêu v1.1. Đã đọc và dùng bản hiện hành v2.0 trong checkout chính, giữ giới hạn an toàn cũ. Không tự tiếp tục kế hoạch tính năng cũ.

## G2 · Kết quả

CODE_COMPLETE cho phần rà soát và tài liệu. Giữ nguyên hành vi ứng dụng. Đợt này tác động 11 tệp Markdown, gồm 6 tệp mới và 5 tệp đã có trong đợt chuẩn hóa. Tổng cộng hai đợt có 15 tệp đã theo dõi thay đổi, 43 tệp chưa theo dõi, index rỗng. Không commit, push hay đổi nhánh. Không sửa brief, SPEC, D-ID, ADR hoặc CHANGELOG vì không đổi mục tiêu, hành vi hay quy định bắt buộc. Ghi rõ chênh lệch với SPEC tại R02 và R13. Hướng dẫn AI chỉ bổ trợ. Không phát sinh quyền sửa R01–R17.

## G3 · Bằng chứng mới

- Python 3.12.10, AST toàn bộ 235 tệp ứng dụng. Kiểm đồ thị bằng import nội bộ, giải tên tương đối, gộp cặp cùng hướng, loại cạnh tự trỏ và bỏ nhánh TYPE_CHECKING trực tiếp. Bản đồ không mô phỏng import động, signal hay từng nhánh runtime. Đối chiếu caller ở đường rủi ro. Bốn tình huống tiếp quản là tự đánh giá của một agent.
- Ruff 0.17.5 chế độ chỉ đọc chọn C901, F401, F811, F821, F823, F841 và B023 trong src/otis_culling. Mã thoát 1 với 262 cảnh báo trên source hiện hữu, chi tiết R05 và R08. Không có F821 hoặc F823 trong lần quét này. Không áp dụng sửa tự động.
- R12 dùng thân phương thức tách qua AST và SQLite trong bộ nhớ, bốn đầu vào. R01, R02 và R14 dùng biểu thức trong panel với dữ liệu tổng hợp. Lần dựng schema tối thiểu đầu thiếu cột scan_v1 nên không dùng kết quả đó. Chạy lại bằng bước khởi tạo thật của FolderQueue trong bộ nhớ. R13 dùng thủ tục hết hạn với hai mốc trên schema giả. R15 dùng chín tổ hợp chính sách và hai lượt giả đọc qua catalog tới lựa chọn Đạt, dừng trước khi lập kế hoạch COPY. Các kiểm tra chỉ xác nhận hành vi mô tả trong sổ. Không kết luận dữ liệu người dùng bị ảnh hưởng.
- TARGETED_CHECKS cho tài liệu đạt. Kiểm công cụ v2.0 có 32 quyết định, 49 trang và 407 đích nội bộ. Kiểm riêng Markdown phạm vi này, đường dẫn, 17 mã rủi ro, UTF-8, khoảng trắng, 79 ký hiệu và selector trong 30 tệp bằng AST. git diff --check không báo lỗi. Dùng bộ quét mẫu riêng tư trên 11 tệp làm việc, không có cảnh báo mẫu. Không thay kiểm tra index khi commit. Không sửa src, launcher, lock và build.cmd. Không chạy lại pytest chỉ vì sửa tài liệu.

## G4–G6

BUILD_NOT_REQUESTED · GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED. Không Qt, ảnh thật, AppData người dùng, benchmark, cài đặt hoặc bàn giao. Khi có yêu cầu tiếp theo, ưu tiên R12 về ghi cấu hình, R13 về thời hạn lịch sử, xác minh nguồn sinh R15 và chốt phạm vi R01. Xem tiêu chí GUI tại R01, R02, R14. Không có blocker đối với việc lập báo cáo. Không suy ra nghiệm thu sản phẩm.
