# Checkpoint chuẩn hóa kỹ thuật · 28/12/2026

[Master](00-README.md) · [Phạm vi](01-SOURCE-IMPACT-MAP.md) · [QA](QA-MANIFEST.md) · [Vấn đề cần cân nhắc](../../../RISKS.md)

G0 tại 3ae7f49, PLAN_CONTRACT_ACK=v1.2. Chốt theo PLAN_CONTRACT_ACK=v2.0 · D001–D032 · NO_BUILD. Giữ nguyên từng dòng quyết định D001–018. Không cấp quyền commit hoặc push trong lần này.

## G1–G3

- CODE_COMPLETE cho tài liệu, cấu hình và công cụ phát triển. Không sửa lỗi sản phẩm. 15 tệp đã theo dõi và 37 tệp mới. Source và đầu vào runtime so với 3ae7f49 không đổi. Phân tích TOML xác nhận chỉ thêm hai bảng công cụ Ruff và Pyright cùng cấu hình con. Không cài dependency.
- TARGETED_CHECKS đạt trong phạm vi đã chạy. Ruff 0.17.5 lint và format check trên ba tệp Python mới, AST Python 3.12, git diff --check, rà khoảng trắng tệp mới. Công cụ kiểm 32 D-ID, 47 trang và 332 đích liên kết nội bộ, không kiểm mạng hay anchor. Kiểm riêng các liên kết trong hồ sơ lần này.
- Pytest giới hạn hai tệp trong manifest, 5 test và 126 subtest đạt, 2,52 giây. Kiểm tra biên import tĩnh, trường hợp vi phạm giả, đọc thiết lập cũ, chiếu thiết lập sang worker và từ chối dữ liệu sai. Không suy ra toàn bộ hành vi lọc ảnh từ các ca này.
- Đối chứng công cụ bằng nội dung giả cho tệp thêm và sửa, sai ACK, sai cú pháp, sai format và tên chưa định nghĩa. Index thực rỗng. Dùng hàm quét riêng tư trên nội dung làm việc của 52 tệp, không có cảnh báo mẫu. Chưa thử hook đã cài hoặc Pyright. Không dùng kết quả này thay kiểm tra index khi commit.
- Đối chiếu candidate cũ bằng hash, EXE, 12 mục model runtime, 5 tài nguyên model, spec và khóa build khớp report. Không tạo biên nhận build mới.

## G4–G6

BUILD_NOT_REQUESTED · GUI_PENDING_OWNER · EFFECTIVENESS_NOT_TESTED · PERFORMANCE_NOT_TESTED. Không chạy album, Qt, benchmark, đóng gói, tạo worktree hoặc phát hành. Đã ghi R01–R11 trong sổ tổng hợp. Không triển khai các thay đổi đó nếu chưa được duyệt.
