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
