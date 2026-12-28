# ADR-008 · Hàng đợi trên máy độc lập

28/12/2026 · Áp dụng cho bộ cài 1.0.0 theo yêu cầu chủ dự án. Giữ [ADR-002](ADR-002-shared-models.md) cho DEV.

Điều kiện DEV từng yêu cầu checkout. Chỉ chép EXE sẽ khóa hàng đợi. Bỏ kiểm tra sẽ mất khả năng nhận diện tệp hỏng. Vì vậy [công cụ đóng gói](../../tools/build_setup.py) sinh report riêng từ candidate đã xác minh, kèm spec, lock, model và giấy phép sẵn có. [Bộ kiểm tra](../../src/otis_culling/workflows/queue_receipt.py) đối chiếu cặp mode và layout, xác minh hash trên worker. Đổi tệp có thể khóa menu. Report không có chữ ký không xác nhận danh tính bên phát hành.

Kiểm chứng bằng [test_queue_receipt](../../tests/integration/test_folder_queue_catalog.py), kiểm tra payload trên bản thật, sau đó chủ dự án xác nhận trên Windows độc lập. Khi lỗi giữ nguyên chặn và quay lại bộ cài hợp lệ. Không sửa report thủ công.
