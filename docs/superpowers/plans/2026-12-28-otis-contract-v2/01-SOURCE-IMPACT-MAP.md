# Phạm vi và bảo toàn hành vi

| Tệp, người dùng | Thao tác | Rủi ro và kiểm chứng |
|---|---|---|
| AGENTS, README, PROJECT_BRIEF, CURRENT_STATE, CONTRIBUTING, CHANGELOG, SECURITY, docs/README, SPEC/06 | EDIT | Trùng nguồn hoặc quy tắc cũ. Kiểm tra đường dẫn và chỉ dẫn |
| docs/engineering-contract 00–04, 06–10, docs/architecture, decisions, guides, reference, tutorials, explanation, archive, plans, RISKS, hồ sơ này | EDIT | Giữ D001–018, thêm D019–032, không sửa hồ sơ cũ. Kiểm tra liên kết và trạng thái |
| pyproject.toml, .editorconfig, .pre-commit-config.yaml, tools/check_quality.py | EDIT | Chỉ cấu hình công cụ. Đối chiếu project, pytest và cấu hình build với mốc đầu. Không kích hoạt hook |
| tests/architecture, tests/regression, tests/fixtures | EDIT | Kiểm tra AST biên import, bất biến cài đặt và dữ liệu giả. Không mở Qt |
| src, tests hiện hữu, các tool cũ, launcher, build.cmd, spec đóng gói, lock, installer, model, EXE, ảnh, lịch sử, cache, dữ liệu người dùng | READ_ONLY | So sánh Git với HEAD. Không sửa logic, DB, cache, chính sách, COPY, worker, schema hoặc tệp nguồn |
