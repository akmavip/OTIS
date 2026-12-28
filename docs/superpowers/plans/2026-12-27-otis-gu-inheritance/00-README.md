[Hợp đồng v1.1](../../../engineering-contract/00-START-HERE.md) · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · DEV_CANDIDATE · [Checkpoint](PROGRESS.md)

# Kế thừa cơ chế lọc khi tạo và đổi Gu

G0 · Chủ yêu cầu rà toàn bộ và sửa việc Gu mới mất cơ chế của Gu gốc. Nhánh overnight/2026-12-27-quality-perf, HEAD 400d1a83fd2b053578c7b9b5f9b2c9560753787d, sạch, trước origin cùng nhánh 1 commit. Đã đọc AGENTS, hợp đồng 00–07, kế hoạch bộ cài, PLAN-V2, tác động, QA và checkpoint Phase 10. Không dùng lại quyền chạy Qt hoặc xuất bộ cài. Không có trở ngại sửa mã.

G1 · [Tác động](01-SOURCE-IMPACT-MAP.md). G2 · Dùng chung quy tắc theo phiên bản và chế độ khi tạo, nhân bản, lưu, thử và lọc lại Gu V10. Giữ luật tùy chỉnh, chế độ, lịch sử, khóa tay, xác minh nguồn, cache và model. Không điều chỉnh vai trò khuôn mặt hay ngưỡng. Yêu cầu mới thay giới hạn chỉ Gu mặc định của Phase 2 và chặn đổi ID giữa hai Gu tương thích của Phase 10. Giữ đường cũ cho phiên thiếu bằng chứng.

G3 · [Manifest QA](QA-MANIFEST.md). Chủ duyệt tiếp “Cho phép commit cục bộ và build EXE”, thay giới hạn NO_BUILD và chưa commit ban đầu. Sau G3, commit cục bộ đúng 10 tệp trong bản đồ tác động. G4 tạo một DEV_CANDIDATE mới trong dist, dùng chung models. G5 chủ nghiệm thu GUI và lọc thật. AI đối chiếu đúng log theo run ID, cấu hình, bản chạy, phiên bản đo và kết quả. Bỏ qua G6. Không push, merge, thay EXE cũ hay mở ứng dụng.
