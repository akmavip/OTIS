# Prompt thực thi V7 R1 — dán vào Codex

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

Chọn Codex 6.2 Sol, reasoning High và Full Access trước khi gửi. Toàn bộ khối dưới là lệnh thực thi; không cần dán lại từng brief.

---

Bạn hãy THỰC THI plan OTIS V7 R1 đã chốt, từ đầu đến khi có candidate để tôi nghiệm thu GUI.

Repo duy nhất:
%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING

Điểm vào:
docs/superpowers/plans/2026-11-29-otis-v7-exec/00-README.md
Checkpoint duy nhất:
docs/V7_EXECUTION_PROGRESS.md

Dùng Superpowers executing-plans, systematic-debugging khi có lỗi thật và verification-before-completion trước kết luận. Đọc master/checkpoint/impact map một lần, rồi chỉ đọc brief và phần manifest06 của task hiện tại. Không phân tích lại toàn repo hoặc lịch sử V5/V6. Nếu skill không khả dụng, thực hiện trực tiếp theo tài liệu đã chốt; không dừng chỉ để cài skill.

Tôi duyệt R1 và cho phép thực hiện tất cả thay đổi trong scope, tạo/tiếp nối nhánh v7/update trong repo này, commit theo nhóm và normal push origin/v7/update, build candidate theo plan. Giữ nguyên việc của tôi, không reset/stash/force-push/main/merge. Không tạo worktree, clone hay bản source thứ hai.

Chỉ một agent chính, không subagent. Giữ model đã chọn. Quy tắc owner trong plan ưu tiên hơn workflow mặc định của skill. Không hỏi lại giải pháp đã chốt, không dừng sau từng nhóm để xin tiếp tục hoặc chờ tôi test GUI.

Bắt buộc đạt đủ V7.01–V7.06:
1. Startup default Tự động bằng migration một lần, bảo toàn default người dùng lưu về sau.
2. Giữ nguyên cấu hình/hành vi Tự động, Thận trọng, gu OFF và semantics gu/history cũ.
3. Chỉ Ít duyệt recipe mới thay đổi: không tự bổ sung quota review, tự chọn đại diện có guard như02, giữ cảnh báo và manual precedence.
4. Nhóm chưa đại diện: giữ1 thì peers còn lại rời Duyệt sang Bỏ; không ghi manual reject giả.
5. Queue/counter/Undo/Redo/reopen/transaction đúng; vẫn giữ thêm ảnh thủ công được.
6. MỤC RIÊNG: ảnh BÊN PHẢI trong cả hai màn so sánh phải hiện ĐẠT/DUYỆT/BỎ và nguồn quyết định, cập nhật theo trạng thái hiện tại.

Không tối ưu hiệu năng/GPU/decode/model/threshold/grouping; việc đó dành plan sau. Không sửa live AppData hoặc ảnh thật. Dùng immutable subset5 ảnh + control đã ghi trong spec/06. Replay baseline và prototype chưa chứng minh production V7; final R phải gọi policy thật, không overlay desired result.

QA chỉ theo06: U1/U2/U3/R/S/B,0 Qt tests,0 GUI automation, không full suite kể cả cuối, không chạy lại6 Qt/7 FAIL V5 đã PASS ở V6. Test đúng phần thay đổi và giữ receipt còn hợp lệ; không test lại chỉ để có evidence mới. Owner tự nghiệm thu GUI.

Dùng runtime/watchdog sẵn có theo06. Non-Qt/replay/S30s, build600s, cleanup15s. Một issue có một tái hiện + tối đa hai lượt xử lý tiếp, hai TIMEOUT thì BLOCKED; ngân sách giữ qua resume. Không tăng timeout, sửa runner/pins hoặc lặp vô hạn để né lỗi.

Chạy liên tục qua G1→G2→G3, tự giải quyết chi tiết triển khai trong phạm vi. Cập nhật checkpoint, commit/push nhóm đã đạt rồi đi tiếp. Nếu một phần bị chặn thật, hoàn tất phần độc lập trước khi báo rõ blocker; không giả PASS, không hỏi quyền đã cấp.

Cuối cùng giao một dist/v7-candidate-<build_commit12> với EXE, build-report.json, README/REPORT/MANUAL_REVIEW; nêu commit, SHA256, receipts, trạng thái CODE/DATA/BUILD/UI. Không launch app, không ghi đè root EXE. Hoàn thành kỹ thuật là READY_FOR_OWNER_UI_TEST với UI_PENDING_OWNER; chỉ gọi PRODUCT_PASS sau khi tôi nghiệm thu GUI.
