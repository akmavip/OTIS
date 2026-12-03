# V11.2 — Checkpoint

PLAN_CONTRACT_ACK=v1.1. D001–D016. BUILD_MODE=DEV_CANDIDATE. Ngày 2026-12-03 (Asia/Bangkok).

- G0: Đã đọc AGENTS.md, contract 00–07, các master/map/QA/checkpoint đang dùng của V11, V11.1, V12, và nội dung draft T01–T08/F01 trong hội thoại owner gửi. Tệp sandbox riêng chưa truy xuất. v9/update @ 937c1690e832a46b4ca3d21df034d55e649e3e6f, origin cùng commit; models/research-v12/ untracked có sẵn. build.cmd --check exit 0. Packager hiện tại khóa tracked inputs, archive resolver, hash model và layout. V11.1 offscreen/album trước đây không áp dụng cho QA này.
- G1: Các tệp/symbol được phép và chốt nguồn/legacy/QA nằm trong 01-SOURCE-IMPACT-MAP.md và QA-MANIFEST.md. Giữ quyền thao tác nguồn và copy safety đầy đủ. Lựa chọn kỹ thuật 2 job history, khóa cache riêng theo quy trình tạo pixels, cache cũ đọc tương thích.
- G2: Chưa sửa source. Tiếp theo A, B, C, D theo 00-README.md.
- G3/G4/G6 chưa chạy. G5 GUI_PENDING_OWNER / EFFECTIVENESS_NOT_TESTED / PERFORMANCE_NOT_TESTED.
- G2-A: RED trước sửa (exit 1, hai API cache chưa có). Đã thêm cache RAW/JPG và verifier history; GREEN ở G3.
- G2-B: Đã nối blob 450 px sau source verification sẵn có và reuse theo đúng quy trình tạo thumbnail. Nhánh prior resize trực tiếp có key riêng. Không dùng thumbnail cache làm input thay thế cho inference RGB.
- G2-C: Đã nối worker viewport hai job, phát ảnh theo kết quả, loại generation/run cũ và tách nhãn tải/lỗi/stale.
- G2-D: Áp tag/VARIANT mặc định ở phiên mới/khác. Cùng run giữ trạng thái Variant khi refresh snapshot/revision/settings. Giữ đường đếm và COPY hiện có. Thêm đối chứng vào selector hiện hữu.
- G2 review: live 512 RAW/JPG dùng cùng đường verified. Source-card không được trả ảnh chưa xác minh vào History. Tác vụ rời viewport bị hủy hợp tác, có log tùy chọn HISTORY_FIRST_THUMBNAIL.

## Receipt G3–G6

- G3 CODE_COMPLETE / TARGETED_LOGIC_PASS. AST 11 tệp Python và git diff --check với cr-at-eol cho file CRLF hiện hữu. Một self-review theo 07: SHA/companion/TOCTOU, input duy nhất của phân tích, cache error/cancel, lifecycle worker, generation/run, count/COPY. Chốt source verification, storage, merge, manual ledger, transfer, model, grouping và Gu ngoài điểm nối được liệt kê.
- G3 non-Qt 9 PASS trong 2,95 s, supervisor exit 0, 4,03 s, 90 s deadline, remaining_owned_pids=[]. Receipt build/v11.2-qa-20261203/G3-targeted/receipt.json; selectors đúng QA Manifest. Fixture RAW giả và JPG tổng hợp trong temp, model measurements mock ở ca engine. Witness bao gồm cache disk hit không decode RAW, hash toàn bộ family một lần trên hit, SHA sai dù metadata không đổi, blob tạo bởi analyze_asset, filter default và cùng run giữ toggle, cùng ID COPY. Không có kết luận GUI hoặc kết quả album.
- G4 BUILD_BLOCKED_CONTRACT: bốn tệp model trong models/research-v12/ được stage đồng thời sau G0. Tệp này thuộc V12 Research, nằm ngoài list V11.2. tools/package_windows.py::tracked_changes kiểm toàn bộ tracked working tree/index, yêu cầu sạch trước khi tạo candidate. Không đổi index ngoài scope. DEV EXE V11.2 chưa được tạo. EXE gốc SHA256 156c4890a9b63fbfb0fb5477d80033dc1d97ca6a1985ab56c34a6a3bb3df9326.
- G5 GUI_PENDING_OWNER / EFFECTIVENESS_NOT_TESTED / PERFORMANCE_NOT_TESTED. G6 local scoped source commit; normal push chờ G4. HANDOFF không yêu cầu.

## Mở lại G4 và chạy nền theo chỉ đạo mới của owner

- Owner cho phép xóa đúng bốn tệp V12 Research đã stage. Đã đối chiếu đường dẫn, Git blob ID và nội dung working tree trước khi gỡ. Git sạch trước build. Không có file xóa trong diff commit V11.2 vì cả bốn tệp trước đó chỉ là staged additions.
- G4 BUILD_PASS. 'build.cmd --gpu-runtime' qua qa_v5.run_child, exit 0, 174.453 s, remaining_owned_pids=[]. Build source [private-id]. EXE %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING\dist\dev-candidate-98f001dc1d76-1610-13587\OTIS_CULLING.exe, 182769953 bytes, SHA256 f2663ba201b542b292408e7e2c8319ed11e60a4b37c4e5f43d8df841d74398a1. Đã kiểm frozen hotfix modules, offscreen plugin, DirectML/CPU, '../../models' và hash EXE. EXE gốc giữ SHA256 đã ghi ở trên. Receipts: build/v11.2-qa-20261203/G4-build/receipt.json và G4-build-verified.json.
- Owner duyệt ngoại lệ D004/D005/D011 cho đúng một lượt lọc nền RAW 576 bằng DEV EXE để làm ấm cache. Giữ D006 cho nguồn và dữ liệu hiện có. RAW_ONLY, factory otis/less_review, Auto=true, fresh=true, hồ sơ AppData mới; run key v112-fresh-raw576-20261203. Manifest metadata nguồn [private-digest] với 576 ảnh và 22482157568 bytes. Build/hash và lệnh chính thức lưu trong G0-owner-run-scope.json, G5-raw576-scenario.json hoặc receipt. G5 đang chạy (deadline 7200 s). GUI thật và hiệu năng mở History vẫn owner nghiệm thu.

- G5 RAW_576_CACHE_READY. Offscreen exit 0, 1830.266 s, clean_close=true, no owned PID left. RUN_COMMITTED [private-id], trace [private-id], 576 snapshots, 419 Đạt / 0 Duyệt / 157 Lỗi. Bước phân tích fresh mất 1821.891 s. Manifest metadata nguồn khớp trước/sau.
- Read-only verify AppData riêng: 576/576 hit disk theo khóa thumbnail phân tích V11.2, 576 checkpoints và 576 raw observations. Receipts: build/v11.2-qa-20261203/G5-raw576/receipt.json và G5-raw576-cache-verified.json. Launcher build/v11.2-qa-20261203/Open-V11.2-RAW576.cmd kiểm đường dẫn bằng --check, mở EXE chuẩn với đúng AppData. GUI_PENDING_OWNER; tốc độ mở History/chuyển tab NOT_TESTED. Owner có thể mở Lịch sử, chọn phiên RAW 576 đã lưu và nghiệm thu F01/thumbnail.
- G6: normal push của source và checkpoint tài liệu theo owner scope. Receipt local build/v11.2-qa-20261203/G6-push.json ghi kết quả remote. Không tạo HANDOFF.
