# Bước 12 · Nghiệm thu OTIS Studio DEV

Ngày 29/12/2026 · Nhánh feature/2026-12-29-ui-studio · Chủ dự án đã nghiệm thu DEV f0ebedc.

Chủ dự án đã đánh giá sáu nhóm giao diện và đồng ý qua các bước 9, 10 và 11. Chủ dự án xác nhận không có ảnh hoặc log bổ sung, yêu cầu ghi nhận đánh giá tổng thể và giữ NOT_TESTED cho các ca thiếu bằng chứng. Phạm vi nghiệm thu là bản DEV với các ngoại lệ E01–E04 bên dưới. Chưa có quyết định merge, phát hành, bàn giao hoặc thay EXE gốc.

## Bản được đối chiếu

- Baseline origin/v9/update tại a8e29a3. Mã sản phẩm Studio d8e1b51. Commit build f0ebedcaa516a283eb9b030ac71ea64a9e733212 chỉ bổ sung tài liệu so với d8e1b51.
- Nhóm 1 gallery 4fa1132, nhóm 2 toolbar và bộ lọc f8344b4, nhóm 3–4 footer, queue, sidebar và lịch sử fba4a2f, nhóm 5–6 dialog, overlay, header và thông báo d8e1b51. Giữ logo và [quyết định đã khóa](01-DESIGN.md).
- DEV_CANDIDATE Windows x64, 163.963.037 byte. SHA-256 EXE `ae704de3f6a07ba6cca997117563703b50c6c9c64b55dde6ef1a1597c07f184a`.
- SHA-256 build-report.json `787a73bd624c56c9601320d5d881367bc45029f91c3f2771a626f15860ed89d2`. Không thay đổi receipt sau build.

## Kết quả

|Phạm vi|Trạng thái|Căn cứ|
|---|---|---|
|CODE|PASS|Sáu nhóm đã push, xác nhận chủ dự án theo nhóm. [Phát hiện](FINDINGS.md).|
|TARGETED_CHECKS|PASS trong phạm vi chạy|11 kiểm thử phi Qt và mock theo [B01–B24](10-REGRESSION.md). Đây là kết quả bước 10.|
|BUILD|PASS|PACKAGE_CONTENTS_VERIFIED. Bước 12 kiểm lại kích thước, SHA, 4 nhóm native, backend, resolver, 12 mục model và giấy phép. EXE gốc khớp LFS v9. Không có models cạnh EXE DEV.|
|Queue receipt|PASS tĩnh|Hàm kiểm receipt chấp nhận EXE và báo cáo trong mô phỏng môi trường đóng gói. Không khởi chạy worker thật.|
|GUI_OWNER|Đã nghiệm thu tổng thể bản DEV|Chủ dự án đồng ý qua bước 11. Chưa có kết quả riêng cho từng ca.|
|REAL_RUN_EFFECTIVENESS và PERFORMANCE_EVIDENCE|NOT_TESTED|Chưa có log phiên thật, số đo độ trễ hoặc bằng chứng hiệu quả lọc của bản DEV.|

Không ghi nhận FAIL trong các kiểm tra đã hoàn tất. Không có BLOCKED cho đóng gói DEV. Mọi nội dung thiếu bằng chứng giữ trạng thái riêng.

## Ngoại lệ còn mở

- E01 · B01–B09, B18, B22–B24. Cả 36 cặp RAW/JPG × 100/125/150% × 6 cảnh trong CSV đều NOT_TESTED. Chưa có ảnh trước/sau trong thư mục bước 9 và 11. Chưa xác minh trực tiếp click xuyên, trả focus, cuộn, hiển thị và thao tác theo DPI.
- E02 · B10–B15, B19–B21. Chưa xác nhận trên GUI từng ID khi chọn ẩn, Undo, COPY, đổi bộ lọc, nhóm, ghép, lịch sử và Gu. Ca lọc lại nhanh cần Qt nên chưa chạy.
- E03 · B16–B17. Chưa có log chạy thật chứng minh khởi động, hủy, khôi phục queue và QThread. Trường native_gui_smoke của báo cáo build là NOT_RUN. Log đóng gói chỉ phản ánh quá trình build.
- E04 · Môi trường. Wrapper không tìm thấy môi trường mặc định. Đã dùng trực tiếp packager với CPython 3.12.10 đã kiểm pin. EXE chưa ký số, dùng chung models trong checkout. Bước 9 so EXE v9 với source Studio, chưa có đối chứng từng cảnh trên DEV.

Ảnh, đường dẫn cá nhân, CSV và log thực giữ ngoài Git theo D017. Các ca thiếu bằng chứng vẫn là NOT_TESTED sau nghiệm thu. Commit tài liệu này không thay đổi SHA nguồn của bản DEV.
