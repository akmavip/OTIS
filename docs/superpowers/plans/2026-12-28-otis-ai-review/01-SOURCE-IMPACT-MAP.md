# Phạm vi

| Vị trí và người dùng | Quyền | Bất biến, rủi ro và kiểm chứng |
|---|---|---|
| docs/architecture/AI-DEVELOPMENT.md, docs/architecture/AI-REVIEW.md | EDIT mới | Hướng dẫn agent và kết luận có căn cứ. Kiểm symbol, điều kiện, ví dụ và giới hạn. Không cấp quyền mới |
| docs/RISKS.md | EDIT | Giữ mã cũ, phân biệt tái hiện, quan sát, giả thuyết và ngoại lệ. Chỉ một sổ |
| docs/README.md, docs/plans/README.md, docs/architecture/README.md, CURRENT_STATE.md, hồ sơ này | EDIT | Liên kết đúng, trạng thái không hàm ý thay đổi sản phẩm hoặc nghiệm thu |
| AGENTS, contract, brief, SPEC, ADR, source, test và công cụ | READ_ONLY | Đối chiếu quy tắc, đường gọi, thiết lập, queue, quyết định, lưu và COPY. Không sửa model, mặc định, schema, logic, public API, kiểu dữ liệu hoặc log |
| Ảnh, cache, lịch sử, catalog, model, build, EXE, môi trường và Git index | Không ghi | Chỉ dùng mã và dữ liệu giả độc lập. DEV dùng chung models theo installed.py và package_windows.py. Không build, cài đặt, commit hay push |
