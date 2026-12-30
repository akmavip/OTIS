# OTIS CULLING — Menu cùng khoảnh khắc, thiết lập gu và đo COPY/refilter

**Contract:** `docs/engineering-contract/00-START-HERE.md` v1.2, cùng 01, 02, 03, 06, 07, 08. `PLAN_CONTRACT_ACK=v1.2`.
**Status:** `COMPLETED_PENDING_GUI_OWNER` — code, targeted checks và A/B evidence đã hoàn tất. GUI owner acceptance vẫn giữ riêng.
**Branch/HEAD:** `feature/2026-12-29-ui-studio` / `3e8f7dfc20b8007d4dae15dc187bb8e2b0f78fa7`.
**Build mode:** `DEV_CANDIDATE` đã được tạo theo yêu cầu owner.

## Mục tiêu và phạm vi đề xuất

1. Chỉ hiện các thao tác tắt trong tab Đạt. Tab Tất cả chỉ giữ thao tác Giữ ảnh và Bỏ ảnh vì đây là lưới hiển thị đầy đủ. Trong tab Đạt, thêm **Tắt cùng khoảnh khắc** bên cạnh **Tắt biến thể khác**. Cả hai dùng mặt nạ phiên cho ảnh Đạt đủ điều kiện trong vùng chọn, ẩn khỏi lưới, loại khỏi tập COPY, giữ quyết định tay và hỗ trợ hoàn tác/làm lại.
2. Đồng bộ nhãn hiển thị tiếng Việt trong màn hình Thiết lập gu. Phần gom vào **Thiết lập nâng cao** vẫn `PENDING_OWNER` sau khi chủ dự án chọn trong bảng hỏi. Không đổi khóa lưu, schema, ngưỡng, model hay quy tắc quyết định.
3. Đo đối chứng trên cùng lịch sử đã lọc 576 ảnh với Xác thực ảnh bật và tắt. Tách thời gian lập kế hoạch, fingerprint nguồn, SHA-256, dựng lại nhóm/quyết định, lưu và các bước COPY nếu có. Chỉ tối ưu sau khi có nút thắt được chứng minh.

## Hành vi phải giữ

- Mặt nạ chỉ là trạng thái hiển thị/phạm vi COPY, không sửa `decision.override`, quan hệ, đại diện, nhóm, lịch sử phân tích hay ảnh nguồn.
- Tập COPY được kiểm lại theo ID trước khi ghi. Không làm mất loại trừ cũ khi thêm loại trừ mới.
- Bật/tắt Xác thực ảnh không trộn giữa các snapshot. Lịch sử cũ không bị tự phân tích lại hay biến đổi.
- Không đổi threshold, mode, model, cache key, RAW/JPG pairing, cancellation hay journal an toàn.
- GUI và kết quả thực tế do chủ dự án nghiệm thu. AI chỉ chạy kiểm tra tĩnh và phép đo đã được chủ dự án yêu cầu.

## Quyền và cổng

- G0 đã đọc hợp đồng, owner lock QC01–QC13 và ST01–ST08, kiểm tra branch/HEAD/diff.
- G1 là bước hiện tại. Kế hoạch này cần chủ dự án duyệt rõ phiên bản và phạm vi trước G2.
- Phạm vi thiết lập nâng cao chưa chốt. Nếu chọn khác đề xuất, cập nhật impact map và trình lại phần đó.

## Rollback

Hoàn nguyên mặt nạ session mới và menu mới về trạng thái hiện tại. Không xóa snapshot, catalog, cache, nhật ký COPY hoặc ảnh nguồn. Nếu phép đo thiếu liên kết run_id/fingerprint thì đánh dấu `NOT_VERIFIED`.

## Owner approval checkpoint

- **Scope 1:** APPROVED, revised by owner. Tab Tất cả không có thao tác tắt nào. Tab Đạt có Tắt biến thể khác và Tắt cùng khoảnh khắc, cùng ẩn khỏi lưới, loại khỏi COPY, giữ quyết định tay và hoàn tác/làm lại.
- **Scope 2:** APPROVED. Phần chính giữ Mờ/rung, Nhắm mắt, Ảnh tương tự, Ý đồ cảnh, Vai trò được xét, Đại diện, Thu gọn loạt, Ngân sách và Mục tiêu. Thiết lập nâng cao chứa độ mở mắt, độ nhạy, góc nghiêng, ngưỡng tối, ngưỡng cụm, diện tích thân, khoảng thời gian loạt và các cờ kỹ thuật.
- **Scope 3:** APPROVED. Đo cùng lịch sử 576 ảnh đã lọc xong với Xác thực ảnh bật/tắt, ghi riêng fingerprint nguồn, dựng lại nhóm/quyết định, lưu kết quả và tổng thời gian.
- **G1 decision:** `APPROVED`, owner response is the authoritative approval for revision 1.
- **Completion decision:** implementation and bounded evidence complete. GUI owner acceptance remains pending by contract.
