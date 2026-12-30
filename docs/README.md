# Bản đồ tài liệu

[README](../README.md) → [Brief](../PROJECT_BRIEF.md) → [Trạng thái](../CURRENT_STATE.md). Agent bắt đầu ở [AGENTS](../AGENTS.md) và làm đủ preflight trước khi sửa.

## Tài liệu hiện hành

| Câu hỏi | Nguồn |
|---|---|
| Sản phẩm làm gì? | [01 · Chức năng](../SPEC/01_SAN_PHAM_VA_CHUC_NANG.md) |
| Thao tác và trạng thái nào? | [02 · Giao diện](../SPEC/02_GIAO_DIEN_VA_TUONG_TAC.md) |
| Dữ liệu đi đâu? | [03 · Kiến trúc](../SPEC/03_KIEN_TRUC_SOURCE_VA_DU_LIEU.md) |
| Quyết định được hình thành thế nào? | [04 · Model và thuật toán](../SPEC/04_MODELS_VA_THUAT_TOAN.md) |
| Chạy và đóng gói thế nào? | [05 · Build và kiểm tra](../SPEC/05_BUILD_KIEM_THU_VA_TAI_TAO.md) |
| Còn việc gì cần xác nhận? | [06 · Nghiệm thu và thay đổi sau này](../SPEC/06_LO_TRINH_PHIEN_BAN_TIEP_THEO.md) |
| Tài liệu quy trình tham khảo | [Tài liệu quy trình v1.2](engineering-contract/00-START-HERE.md) và [tài liệu privacy Git](engineering-contract/08-PRIVACY-GIT.md) |

## Hồ sơ lịch sử

| Nhóm | Cách sử dụng |
|---|---|
| [SPEC cũ](../SPEC/history/01_SAN_PHAM_VA_CHUC_NANG.md), các tệp V5–V9 và OTIS_UPDATE tại đây | Đối chiếu thiết kế từng thời kỳ. Liên kết dòng và SHA chỉ đúng theo thời điểm ghi. |
| [Các kế hoạch](superpowers/plans/), [thiết kế](superpowers/specs/), [hiệu năng](performance/) | Mặc định là tư liệu. Chỉ tiếp tục kế hoạch được chủ dự án giao cụ thể, sau khi kiểm tra lại trạng thái. |
| [Brief overnight](overnight-2026-12-27/BRIEF.md) | Quyền tự chủ và hạn mức của đợt cũ đã kết thúc. |
| [Kế hoạch nhiều thư mục](multi-folder-queue/PLAN.md) | Đã tích hợp. Các trạng thái chờ cũ được giữ để đối chiếu diễn tiến. |
| [Đồng bộ tài liệu](superpowers/plans/2026-12-28-otis-docs-sync/00-README.md) | Phạm vi và kiểm tra của lần chuyển sang v1.2. |

Ưu tiên chỉ dẫn hiện hành của chủ dự án và hợp đồng. Với hành vi thực tế, kiểm tra mã tại commit đang làm việc. Nếu tài liệu và mã lệch nhau, ghi rõ điểm lệch trước khi quyết định sửa. Không dùng một kế hoạch cũ để tự cấp quyền chạy lại kiểm thử, build, push hoặc xuất gói.

