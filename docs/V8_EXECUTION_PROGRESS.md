# V8 · Tiến độ thực thi

Ngày 30/11/2026 (UTC+7) · `v8/update`. Base local và origin `v7/update` cùng ở `94e10d5d7ea0d125e8e15fae870380e3c629fd01`. Checkout chính là repo duy nhất được dùng.

| Nhóm | Trạng thái |
|---|---|
| G1 · Gu và menu lọc | Đã triển khai · commit `75056be` |
| G2 · Thư mục xuất ảnh | Đã triển khai |
| G3 · QA và EXE | `BUILD_PASS` · `PACKAGE_CONTENTS_VERIFIED` |
| UI | `UI_PENDING_OWNER` |

- `gu-red` tái hiện fallback Tiêu chuẩn khi công tắc OFF. `gu-green` đạt với Gu/mode đã lưu, ngưỡng nghiêng, học gu và snapshot tiêu chuẩn cũ. Gu/mode V7 hiện hành giữ nguyên; nếu dữ liệu đã lưu Tiêu chuẩn làm mode của Gu thì hiện “Tiêu chuẩn” trong bộ chọn Gu. Bỏ qua migration đổi default từ V7 khi mở V8.
- `profile-regression` đạt 3/3 node non-Qt hiện có về lưu/mở Gu, migration và snapshot độc lập.
- `destination-red` xác nhận thiếu đường lưu riêng. `destination-green` đạt; lần tự review phát hiện reset trường ẩn trong cơ chế lưu cũ. `hidden-settings-red` tái hiện, `hidden-settings-green` đạt khi chọn/lưu, từ chối đường dẫn sai, rollback lỗi ghi và reset. Payload thiết lập ẩn và snapshot phiên giữ nguyên.
- AST đạt với 5 file Python, `git diff --check` đạt. Tự review một lượt. Phân tích ảnh, GUI và bộ test đầy đủ thuộc ngoài lần QA này.
- Các receipt hiện có ở `%USERPROFILE%/Desktop/mcp-workspace/OTIS_QA_V6/v8-20261130-01/runs/<name>/receipt.json`.

[Kế hoạch V8](superpowers/plans/2026-11-30-otis-v8-exec/00-README.md).

## Bàn giao

`READY_FOR_OWNER_UI_TEST` · CODE `CODE_COMPLETE` · DATA `DATA_CHECKS_PASS` · BUILD `BUILD_PASS` · UI `UI_PENDING_OWNER`.

- Build commit `23d5e83c5ed9c51c6f425bf22803c0e4817b4c81` đã được xác nhận trên `origin/v8/update` trước build. Commit bàn giao chỉ cập nhật kế hoạch và checkpoint.
- Candidate `dist/v8-candidate-23d5e83c5ed9/OTIS_CULLING.exe` · 169981240 byte · SHA-256 `22d877455f2ff9a0dcf18cc3a7346add96cd9fa32e4eb8b87b962603a3eceeaa`.
- Receipt `build-final` đạt exit 0 trong 161.03 giây, cleanup COMPLETE. Xác minh AMD64 PE32+, 37 dependency pins, 5 model assets, 4 nhóm thư viện native và các module V8. Hash EXE gốc và candidate V7 đã đối chiếu trước/sau.
- Thư mục candidate có build-report, README, REPORT và MANUAL_REVIEW. Checklist của owner bao gồm đổi/sửa Gu, lưu/khôi phục thư mục xuất, copy thực tế và đối chiếu dữ liệu/màn ảnh V7. Các test Qt hiện có của V7 vẫn tham chiếu một số điều khiển cũ và nằm ngoài lần QA V8 này.
