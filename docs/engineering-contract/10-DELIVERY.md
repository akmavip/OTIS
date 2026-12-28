# 10 · Tài liệu, kiểm tra và điều kiện hoàn thành

[Contract v2.1](00-START-HERE.md) · [D028–D032](06-DECISION-REGISTRY.md) · [Lệnh thực hành](../../CONTRIBUTING.md)

## D028 · Viết cho nhu cầu cụ thể

Áp dụng [Diátaxis](https://diataxis.fr/). Người mới cần bài thực hành có kết quả quan sát được. Người đang làm việc cần hướng dẫn theo mục tiêu với điều kiện, các bước, lỗi và cách quay lại. Người tra cứu cần tên, giá trị, mặc định và giới hạn. Người tìm hiểu cần lý do và đánh đổi. [Bản đồ tài liệu](../README.md) trỏ tới từng nhóm.

Mỗi thông tin có một nguồn chính. README giới thiệu, brief giữ phạm vi, CURRENT_STATE giữ mốc và nghiệm thu, SPEC mô tả hành vi, contract quy định cách làm. Dùng liên kết tương đối tới tệp và tên symbol. Khi trạng thái thay đổi, cập nhật trang chính và liên kết từ nơi khác. Tóm tắt thay đổi hướng người dùng trong CHANGELOG. Dùng dữ liệu tổng hợp và ghi rõ tư liệu lịch sử.

## D029 · Quyết định kiến trúc

Dùng [arc42](https://arc42.org/overview/) để định hướng tài liệu kiến trúc và [ADR](https://adr.github.io/) cho lựa chọn khó đảo ngược về lưu trữ, runtime, tương thích, quyền riêng tư hoặc ranh giới module. Một quyết định một bản ghi. Nêu bối cảnh, phương án, lựa chọn, lý do, hệ quả, trạng thái, cách kiểm chứng và liên kết thay thế. [Danh mục ADR](../decisions/README.md) phân biệt quyết định đã có và đề xuất. ADR không tự cấp quyền. D-ID quản lý quy định, ADR giải thích thiết kế.

## D030 · Kiểm tra theo phạm vi

| Thay đổi | Kiểm tra | Không suy ra |
|---|---|---|
| Chỉ tài liệu | Liên kết, UTF-8, trạng thái và diff | Hành vi sản phẩm |
| Python mới | Ruff lint, format check, AST, ca non-Qt liên quan | GUI hoặc hiệu năng |
| Python cũ | Rà phần thay đổi với Ruff, phân biệt nợ cũ. Giữ format phần ngoài phạm vi | Quyền sửa hàng loạt |
| Import và kiến trúc | Kiểm tra AST cho biên lớp bị ảnh hưởng | Bao phủ import động |
| Refactor hoặc lưu trữ | Chứng cứ tương đương D026–D027 và ca âm | Khả năng di chuyển mọi catalog |
| Trước commit được phép | Kiểm tra index D017, diff, metadata, phạm vi D015 | Quyền push |

Pyright áp dụng dần cho module mới khi môi trường đã có. Dùng Ruff C901 cho độ phức tạp. Không yêu cầu công cụ bổ sung để lặp cùng phép đo. Khi thiếu công cụ, ghi NOT_TESTED hoặc BLOCKED cho đúng phần. Không tự cài, hạ chuẩn hoặc thay báo cáo cũ vào. Không chạy Qt, full suite hoặc benchmark theo mặc định.

## D031 · Một nơi ghi nhận nợ kỹ thuật

Dùng [docs/RISKS.md](../RISKS.md). Đối chiếu mã đã có trước khi thêm. Phân biệt lỗi tái hiện, điều quan sát được trong mã và giả thuyết. Nêu điều kiện, tác động, cách xác nhận, mức ưu tiên và quyết định cần chủ dự án cân nhắc. Không đưa dữ liệu thật, trùng vấn đề hoặc tự sửa ngoài yêu cầu. Nếu phát hiện nguy cơ mất dữ liệu, dừng phần liên quan và báo ngay.

## D032 · Definition of Done

- [ ] G0–G1 có phiên bản hợp đồng, phạm vi được duyệt, trạng thái Git và rủi ro.
- [ ] G2 diff đúng phạm vi. Không thay đổi hành vi ngoài thỏa thuận. Có cách quay lui an toàn.
- [ ] G3 có kết quả kiểm tra đúng thay đổi và ghi rõ giới hạn. Mỗi lỗi chưa xử lý dẫn tới mã rủi ro nếu liên quan.
- [ ] Tài liệu, ADR, CHANGELOG và checkpoint cập nhật đúng phần. D017 áp dụng cả khi chưa commit.
- [ ] Nêu riêng CODE, TARGETED_CHECKS, BUILD, GUI_OWNER, REAL_RUN_EFFECTIVENESS và PERFORMANCE_EVIDENCE. Không gọi phần chưa thử là PASS.
- [ ] Chỉ thực hiện G4–G6 theo quyền đã cấp. Báo rõ worktree, commit, push, gói chạy và nghiệm thu nếu có. Hoàn tất công việc kỹ thuật không thay thế nghiệm thu của chủ dự án.

Với agent, [D033–D035](../architecture/AI-DEVELOPMENT.md) yêu cầu đối chiếu sáu câu hỏi từ G1 với kết quả tại nơi sử dụng. Ghi rõ phần còn thiếu và bước tiếp theo trong checkpoint hiện có.
