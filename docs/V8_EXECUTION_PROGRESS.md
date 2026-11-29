# V8 · Tiến độ thực thi

Ngày 30/11/2026 (UTC+7) · `v8/update`. Base local và origin `v7/update` cùng ở `94e10d5d7ea0d125e8e15fae870380e3c629fd01`. Checkout chính là repo duy nhất được dùng.

| Nhóm | Trạng thái |
|---|---|
| G1 · Gu và menu lọc | Đã triển khai · commit `75056be` |
| G2 · Thư mục xuất ảnh | Đã triển khai |
| G3 · QA và EXE | AST, diff và dữ liệu đạt · chờ push/build |
| UI | `UI_PENDING_OWNER` |

- `gu-red` tái hiện fallback Tiêu chuẩn khi công tắc OFF. `gu-green` đạt với Gu/mode đã lưu, ngưỡng nghiêng, học gu và snapshot tiêu chuẩn cũ. Gu/mode V7 hiện hành giữ nguyên; nếu dữ liệu đã lưu Tiêu chuẩn làm mode của Gu thì hiện “Tiêu chuẩn” trong bộ chọn Gu. Bỏ qua migration đổi default từ V7 khi mở V8.
- `profile-regression` đạt 3/3 node non-Qt hiện có về lưu/mở Gu, migration và snapshot độc lập.
- `destination-red` xác nhận thiếu đường lưu riêng. `destination-green` đạt; lần tự review phát hiện reset trường ẩn trong cơ chế lưu cũ. `hidden-settings-red` tái hiện, `hidden-settings-green` đạt khi chọn/lưu, từ chối đường dẫn sai, rollback lỗi ghi và reset. Payload thiết lập ẩn và snapshot phiên giữ nguyên.
- AST đạt với 5 file Python, `git diff --check` đạt. Tự review một lượt. Phân tích ảnh, GUI và bộ test đầy đủ thuộc ngoài lần QA này.
- Các receipt hiện có ở `%USERPROFILE%/Desktop/mcp-workspace/OTIS_QA_V6/v8-20261130-01/runs/<name>/receipt.json`.

[Kế hoạch V8](superpowers/plans/2026-11-30-otis-v8-exec/00-README.md).
