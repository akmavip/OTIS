[Hợp đồng v1.1](../../../engineering-contract/00-START-HERE.md) · PLAN_CONTRACT_ACK=v1.1 · D001–D016 · HANDOFF_PORTABLE (chỉ một Setup EXE theo yêu cầu mới)

# Hai lựa chọn dữ liệu trong bộ cài Windows

G0 · Chủ yêu cầu Cập nhật và Cài đặt sạch có sao lưu. Nhánh overnight/2026-12-27-quality-perf, f3f1f1775ace510075e8160fe854e2f06d5ed7ae trùng upstream, cây sạch. Đã đọc AGENTS, 00–07, PLAN-V2, tác động/QA, Phase 10, EVIDENCE-LOG và SETUP ngày 27/12. Không kế thừa ngoại lệ chạy Qt hay quyền phát hành. ISCC có sẵn. Không có trở ngại sửa mã. [Checkpoint](PROGRESS.md).

## G1 · Phạm vi

- EDIT installer/OTIS_CULLING.iss. InitializeWizard → chọn một chế độ, mặc định giữ dữ liệu. NextButtonClick xác nhận riêng. PrepareToInstall kiểm điều kiện. CurStepChanged chỉ đổi tên nguyên thư mục sau cài thành công. Chặn khởi chạy và báo lỗi nếu sao lưu thất bại. Giữ đường giải nén /PORTABLEDIR của bộ cài 100cedea3900, không áp dụng reset khi chạy ngầm. EDIT hai tài liệu tại đây.
- READ_ONLY app.py SessionStore.__init__ → workflow_catalog.catalog_for_workflow → ProfileStore và thumbnail_cache. Hai thế hệ catalog, WAL, Gu, lịch sử, cache cùng thư mục phải đi cùng nhau, có thể phục hồi khi đóng OTIS. Không đổi thuật toán, model, mặc định Gu, ảnh gốc, transfer, DB hay cấu trúc cache. Chỉ thao tác dữ liệu lúc người dùng xác nhận trên máy đích. Không xóa, ghi đè bản sao lưu hoặc đi theo liên kết. Rủi ro gồm thư mục cài trùng dữ liệu, OTIS đang chạy, hủy/lỗi cài, xung đột tên và lỗi quyền.

## G2–G6 · Manifest QA khi sửa mã (NO_BUILD lúc đó)

G2 một agent. G3 kiểm diff, kiểm tĩnh nhánh và thông báo hai ngôn ngữ, ISCC /O- kiểm cú pháp không xuất EXE với nguồn SetupQA có sẵn, đối chứng đổi tên trong thư mục giả theo Windows. Mỗi kiểm tra tối đa 60 giây, D014. Không chạy Setup, Qt hoặc dữ liệu thật. G4/G6 bỏ qua. G5 chủ thử trên tài khoản thử, kiểm Cập nhật, hủy, sao lưu, phiên mới, khôi phục và lỗi khóa. Khi có lỗi đối chiếu bản cài, thông báo và log Setup đã ẩn đường dẫn riêng. Chưa có bằng chứng máy đích.

## G4–G6 · Yêu cầu xuất Setup EXE mới

Chủ yêu cầu xuất bộ cài 2 lựa chọn. Theo tiền lệ [Setup](../../../overnight-2026-12-27/SETUP.md), chỉ xuất một tệp cài đặt trong thư mục mới cạnh repo, không thêm bản ZIP, bản portable rời, cài trên máy chủ hoặc đưa lên Drive. Giữ AppId và phiên bản dự án. Không ghi đè bản cũ.

- G0–G3 đối chiếu lại Git, ISS và dấu vết kiểm tra còn hiệu lực. Đóng băng nguồn sau khi được phép commit cục bộ đúng ba tệp. Không push. Giữ nguyên D004/D005, không dùng ngoại lệ của kế hoạch đêm.
- READ_ONLY build.cmd → tools/package_windows.py → installed.model_directory, mã ứng dụng, models, ảnh, dữ liệu thật. EDIT tài liệu kế hoạch, bằng chứng và kịch bản tạm dưới build, đầu ra DEV mới dưới dist và một thư mục Setup mới. Rủi ro dùng nhầm EXE cũ, thiếu model, lẫn tệp ngoài phạm vi, nhầm đích cài đặt. Dừng nếu sai hash, resolver, đầu vào hoặc nhánh.
- G4 build.cmd --check, build.cmd qua tools.qa_v5.run_child 1200 s, kiểm PE, hash, commit, archive và shared models. G6 ISCC 600 s từ mẫu đã kiểm, thay đường dẫn icon, dùng EXE và build-report gốc, liệt kê cụ thể các model theo hash. Kiểm đầu vào trước và sau, PE và SHA-256, đường dẫn model khi di chuyển, log ISCC, không chạy GUI. D014. Biên nhận ở build và checkpoint. G5 chủ nghiệm thu trên máy đích theo mục trên.
