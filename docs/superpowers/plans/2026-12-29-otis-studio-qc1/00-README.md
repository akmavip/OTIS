# OTIS Studio · Kế hoạch QC lần 1

[Tài liệu quy trình tham khảo v1.2](../../../engineering-contract/00-START-HERE.md) · 01–08 · D001–D018 · PLAN_CONTRACT_ACK=v1.2 · DEV_CANDIDATE · bước 13
[Quyết định](02-OWNER.md) · [Tác động và hành vi](01-SOURCE-IMPACT-MAP.md) · [Demo](03-DEMO.html) · [QA](QA-MANIFEST.md) · [Checkpoint và phát hiện](PROGRESS.md)

**Mục tiêu** — Xử lý 12 mục đang mở, giữ QC02. Chủ dự án đã chốt yêu cầu Q1–69 của QC1. Duyệt mẫu và từng nhóm riêng. Một người thực hiện tuần tự trong checkout hiện tại. Giữ nguyên engine, dữ liệu thật, model, lịch sử và xuất ảnh. Ngày 29/12/2026 chủ dự án duyệt code R1/R2 và cho phép commit, push QC1 lên nhánh Studio rồi thực hiện bước 13. R3 chờ kiểm chứng.

**Mốc** — feature/2026-12-29-ui-studio c2b524fb9383ef10c1eac6ddf69e14792192f9ad sạch, cùng upstream origin/feature/2026-12-29-ui-studio lúc bắt đầu. So với ref origin/v9/update a8e29a31e42a00677edbf33f6bd674dc04f164da tại checkout. Không đổi nhánh. [Nghiệm thu cũ](../2026-12-29-studio-v9-review/12-ACCEPTANCE.md) chỉ có giá trị lịch sử.

**Giới hạn tài liệu** — Thư mục này, AGENTS.md, ST01–08, PROJECT_BRIEF.md, CURRENT_STATE.md, SPEC/02_GIAO_DIEN_VA_TUONG_TAC.md. D017–18 chỉ dùng mẫu giả lập và kết luận tổng hợp. Giữ ảnh, log, đường dẫn thật và receipt chi tiết ngoài Git. SPEC dữ liệu, thuật toán và build giữ nguyên vì không đổi giao thức.

## Trình tự

1. G0 đọc contract, khóa QC và ghi mốc Git.
2. G1 đối chiếu caller v9 và Studio, tách sự kiện đã thấy khỏi giả thuyết.
3. G1 giới hạn file, lập ma trận thao tác và phép kiểm.
4. Duyệt mẫu tổng hợp. Chờ chủ dự án cho phép bước 5.
5. G2–3 QC01 nối tay kéo vào tính chiều rộng, thử thu/mở và khôi phục.
6. QC06–07 tách điều kiện hai nút khỏi tác vụ chỉ vẽ. Kiểm cả handler, chờ nhường tài nguyên, chống yêu cầu trùng và kiểm tra lại trước COPY.
7. QC03/13 tách ba trạng thái hàng đợi, chờ mở và phục hồi. Thử chuyển phiên và kết thúc từng luồng.
8. QC05 thay footer, nối lưu mặc định, kiểm hủy, lỗi và tách áp dụng.
9. QC04/09/10/11 thống nhất hình học vẽ và vùng nhận chuột. Kiểm hover, chọn, +N và ẩn kết quả.
10. QC08 giới hạn lệnh biến thể theo ID, kiểm lịch sử mặt nạ.
11. QC12 sắp lớp hiển thị sau lọc, ánh xạ lại neo và điều hướng theo ID.
12. [G3 rà hồi quy](12-REGRESSION.md) đối chiếu [B01–24](../2026-12-29-studio-v9-review/03-BEHAVIOR.md), tự rà diff một lần, báo thiếu bằng chứng.
    - Sau G3, chủ dự án duyệt sửa R1 và R2. Bỏ vùng Giữ/Bỏ phụ trên lưới và tách thông báo ảnh cùng cảnh khỏi nút điều hướng. R3 chờ kiểm chứng, giữ nguyên code.
13. G4 chỉ chuyển DEV_CANDIDATE khi được yêu cầu. Kiểm môi trường đã ghim, resolver và hash model dùng chung, dist mới, SHA256 và kích thước EXE. Sai layout thì BUILD_BLOCKED_CONTRACT. G5 chủ dự án chạy GUI và nghiệm thu, AI đọc log đúng lượt. G6 không bàn giao portable.

Mỗi bước 5–11 bắt đầu bằng ca lỗi và kiểm tra ngược trong QA, cập nhật bản đồ trước mọi thay đổi, ghi kết quả rồi đợi duyệt nhóm. Khi cần quay lui chỉ hoàn nguyên phần của nhóm được phép, giữ quyết định đã khóa và thay đổi của chủ dự án. Khi tiếp tục đọc AGENTS.md, contract, brief, state, SPEC, bốn tài liệu liên kết và kiểm tra Git trước mục còn mở đầu tiên.


