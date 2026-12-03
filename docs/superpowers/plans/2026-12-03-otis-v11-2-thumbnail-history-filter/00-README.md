# V11.2 — RAW Thumbnail & History Performance Hotfix + Filter Default

**Contract** [Shared Execution Contract v1.1](../../../engineering-contract/00-START-HERE.md), 01–07 và AGENTS.md. PLAN_CONTRACT_ACK=v1.1. D001–D016 áp dụng, một agent, không mở rộng QA.
**Phạm vi owner duyệt** T01–T08 và F01 theo [hội thoại Khắc phục lỗi thumbnail RAW]([private-link]) và yêu cầu thực thi 2026-12-03. Nội dung draft trong hội thoại đã đọc. Tệp tải xuống sandbox riêng chưa có trong checkout.
**Baseline** v9/update @ 937c1690e832a46b4ca3d21df034d55e649e3e6f, theo dõi origin/v9/update cùng commit. Có models/research-v12/ untracked từ trước. Giữ nguyên toàn bộ phần ngoài phạm vi.
**Build** DEV_CANDIDATE, build.cmd --gpu-runtime với DirectML đã được pin trong baseline, models dùng chung, thư mục mới dưới dist. Owner cho phép commit đúng scope và normal push sau các gate áp dụng.
**Nghiệm thu** Owner chạy GUI, album và hiệu năng thực tế. AI chạy QA tĩnh và non-Qt trong [QA Manifest](QA-MANIFEST.md). [PROGRESS.md](PROGRESS.md) là checkpoint duy nhất.
**Blocker** Chưa có bằng chứng owner về bản build này. Build check-only tìm được Python/PyInstaller. Gate build sẽ xác minh dependency/model/layout thực tế.

## Phạm vi và quyết định

- T01/T02: RAW/JPG dùng ThumbnailService và ThumbnailCache chung. Thumbnail 450 px đã tạo bằng quy trình phân tích được lưu theo SHA-256 đã xác minh của ảnh chính, cùng phiên bản quy trình. History có thể dùng blob này. Thumbnail nhỏ tạo riêng cho hiển thị có khóa khác, không đi vào embedding hay grouping. Nhánh tái tạo từ checkpoint chỉ dùng lại blob có cùng quy trình từng dùng ở nhánh đó.
- T03: History kiểm đủ RAW/JPG và companion đã lưu. Đọc blob theo SHA đã lưu rồi xác minh SHA của cả bộ một lần trên cache hit, không giải mã nguồn. Cache miss kiểm trước và sau khi đọc/tạo ảnh. Sai metadata đã lưu bị loại sớm. Các đường xác minh trước sửa lựa chọn, refilter, mở detail, merge và COPY giữ nguyên.
- T04–T07: Mỗi đợt xử lý tối đa hai ảnh trong viewport trên một QThread điều phối. Phát kết quả từng ảnh ngay khi xong. Sau mỗi đợt lấy nhu cầu viewport hiện tại, loại kết quả cũ bằng run/generation. Loading, lỗi đọc preview và stale có nhãn riêng. Ảnh stale vẫn qua đường chặn có sẵn.
- T08: Dùng namespace disk mới cho cache RAW/JPG và thumbnail phân tích. Giữ JPG cache cũ ở chế độ đọc tương thích. Giới hạn mặc định 32 MiB RAM/512 MiB disk cho cache đang ghi. Ghi PNG atomically, cache I/O là best effort, giảm số lần quét thư mục, giữ dữ liệu/cache của bản cũ.
- F01: Kéo trạng thái mặc định qua mặt nạ `tag/VARIANT` hiện hữu cho phiên hiển thị mới hoặc mở một run khác. Giữ lựa chọn của owner khi chuyển tab hoặc làm mới cùng run, kể cả cập nhật revision. Đặt lại vẫn xóa mặt nạ theo lệnh của owner. Gallery, số “Mọi ảnh” và “Chuyển ảnh đạt” dùng tập ID của mặt nạ hiện tại. Tab tổng “Đạt” giữ tổng phân loại gốc.
- Bảo toàn Gu, threshold, model, inference, grouping, kết quả thủ công, storage/DB/schema, ảnh nguồn, Qwen và V12 Research. Mọi điều kiện thay đổi thêm phải có call path trong [Source Impact Map](01-SOURCE-IMPACT-MAP.md).

## Checkpoint thực thi

- G0. Đọc contract, source/payload build, master/map/QA/checkpoint V11/V11.1/V12, kiểm Git và build --check.
- G1. Khóa phạm vi và các hard negative trong Source Impact Map, QA Manifest.
- G2. A: ThumbnailService/ThumbnailCache và xác minh hiển thị. B: Tích hợp cache tại điểm đã tạo và xác minh thumbnail phân tích. C: Lịch sử viewport và trạng thái. D: Default F01 và bảo toàn refresh. Cập nhật PROGRESS theo nhóm.
- G3. Chạy selectors trong QA Manifest và một lượt self-review scoped theo 07.
- G4. Commit source + plan/checkpoint, freeze source; build và xác minh EXE, hash, models và thư mục. Ghi receipt vào checkpoint bằng commit tài liệu nếu cần.
- G5. GUI_PENDING_OWNER, EFFECTIVENESS_NOT_TESTED, PERFORMANCE_NOT_TESTED tới khi có run thật của owner.
- G6. Push thường đúng nhánh sau khi qua các gate AI áp dụng. HANDOFF không được yêu cầu.
