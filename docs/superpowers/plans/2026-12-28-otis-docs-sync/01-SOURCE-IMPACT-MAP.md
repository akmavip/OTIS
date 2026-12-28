# Phạm vi và bất biến

| Phạm vi | Hành động | Rủi ro và kiểm tra |
|---|---|---|
| README, PROJECT_BRIEF, CURRENT_STATE, AGENTS tại gốc | EDIT | Đọc đúng tuyến, phân biệt source và gói, xác nhận SHA |
| SPEC/01–06, SPEC/history | EDIT | Giữ nội dung cũ có phân loại, kiểm liên kết, đối chiếu tên hàm và nhãn |
| docs/engineering-contract/00–08 | EDIT | Không nới D001–016. Thêm D017–018 về riêng tư và đồng bộ tài liệu |
| docs/README, docs/multi-folder-queue/{PLAN,PROGRESS}, docs/overnight-2026-12-27/BRIEF, hồ sơ kế hoạch này | EDIT | Trạng thái kế thừa, giữ biên nhận lịch sử |
| .gitignore, tools/check_staged_privacy.py | EDIT | Chặn nhầm dữ liệu, thử mẫu giả cả hai chiều, không đọc dữ liệu thật |
| src/otis_culling, tests, tools/package_windows.py, build.cmd, run_source.cmd, models, ảnh, EXE, catalog, cache, hợp đồng Gu và quyết định, chuyển file | READ_ONLY | So với 55a8469. Không đổi logic, môi trường, kết quả hay hành vi UI |
| Ba nhánh đã nêu, hai checkout hiện có | CONDITIONAL | Chỉ fast-forward, kiểm tra remote và cả hai status. Không tạo worktree |
