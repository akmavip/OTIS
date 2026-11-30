# PROMPT-CODEX — V9 UI & Export Hotfix (owner-approved)

Thực hiện toàn bộ plan V9 UI & Export Hotfix đã được owner duyệt U01–U08 và T01–T07 ngày 30/11/2026. Đây là lệnh thực thi, không phải yêu cầu lập lại plan.

Repo duy nhất: %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING
Nhánh triển khai: v9/update; upstream origin/v9/update.
Plan: docs/superpowers/plans/2026-11-30-otis-v9-ui-export-hotfix/

## 1. Mandatory preflight
- Đọc đầy đủ AGENTS.md, tất cả tài liệu Shared Execution Contract trong docs/engineering-contract/ (00–07, theo thứ tự AGENTS.md), và cả 5 file của plan: 00-README.md, 01-SOURCE-IMPACT-MAP.md, QA-MANIFEST.md, PROGRESS.md, PROMPT-CODEX.md.
- Tuân thủ Decision Registry D001–D016, Review Gates G0–G6, Source Impact Map và QA manifest. Xác minh Git thực tế, source, môi trường và build tools; không reset về baseline lịch sử. Ghi PLAN_CONTRACT_ACK=v1.1, owner approval, HEAD/branch/upstream/status và receipts vào PROGRESS.md.
- Nếu có xung đột, áp dụng contract và phạm vi owner đã duyệt; báo blocker thực tế, bảo toàn thay đổi của owner. Không tự mở rộng scope.

## 2. Execute continuously — LEAN
- Dùng superpowers:executing-plans inline, một agent chính, không subagent/team/worktree. Thực hiện tuần tự A1 → A2 → A3 → B → C, theo G0–G6. Tự giải quyết vấn đề kỹ thuật trong phạm vi đã duyệt; không hỏi lại các quyết định đã chốt.
- PROGRESS.md là checkpoint duy nhất. Cập nhật sau mỗi nhóm/gate; nếu resume, đọc lại checkpoint và Git, tiếp tục từ gate chưa hoàn tất; không replay receipt hợp lệ, không lập plan mới hay mở rộng chức năng.
- Chỉ sửa file/symbol trong impact map. Bảo toàn thuật toán V9, A/B, threshold, policy/Gu payload, model/cache/history, manual override, RAW+JPG family và cơ chế an toàn COPY. Exclusion theo tag chỉ là UI/export mask, không đổi kết quả AI.
- QA chỉ theo đúng selectors/deadlines trong QA-MANIFEST.md: 3 node non-Qt trọng điểm, AST/diff, một scoped self-review; không test thừa, không full suite, không Qt/native GUI, benchmark, synthetic performance hay chạy album. D014: witness ban đầu + tối đa hai lần xử lý có căn cứ, hai timeout hoặc chưa giải quyết được thì đánh dấu BLOCKED, tiếp tục các việc độc lập an toàn. Không ép PASS hay bypass guard.

## 3. Commit, push, DEV build
- Chỉ stage chính xác file được phép và do mình sửa; không git add . hoặc stage thay đổi owner. Commit theo nhóm hợp lý, normal push đúng origin/v9/update. Không reset/stash/rebase/force-push/merge main/clone.
- Khi code và kiểm tra bắt buộc đạt, freeze commit, build đúng một DEV_CANDIDATE mới qua build.cmd (trừ retry có căn cứ theo D014/QA manifest), dùng pinned environment hiện có và models chung tại repo/models. Xác minh report, PE, EXE SHA256, actual embedded resolver và không có models cạnh EXE. Không ghi đè EXE gốc, xóa candidate cũ, tải/copy models, tự cài dependency hoặc tạo HANDOFF_PORTABLE.
- Nếu build không đạt điều kiện, báo BUILD_BLOCKED_CONTRACT/BLOCKED_ENV hay blocker chính xác; không giả thành công. Không tự chạy EXE hay GUI. Commit/push checkpoint/receipt đúng phạm vi sau build nếu cần; không rebuild vì docs-only.

## 4. Kết thúc
- Hoàn thành mọi phần việc được phép trước khi kết thúc. Không dừng giữa chừng để xin duyệt lại U01–U08/T01–T07. Nếu blocker vượt scope hoặc rủi ro dữ liệu, ghi rõ bằng chứng và dừng phần phụ thuộc, không tự phá rào an toàn.
- Báo cáo ngắn: checklist U01–U08, commits/push, test receipts và blocker; EXE path/build commit/hash/report nếu build thành công. Tách CODE / TARGETED_CHECKS / BUILD / GUI_OWNER / REAL_RUN_EFFECTIVENESS / PERFORMANCE_EVIDENCE. Owner tự nghiệm thu GUI và chạy thực tế/hiệu năng; AI chỉ phân tích đúng logs/run sau khi có dữ liệu. GUI_PENDING_OWNER, EFFECTIVENESS_NOT_TESTED, PERFORMANCE_NOT_TESTED cho đến khi có chứng cứ.
- Không HANDOFF, không archive/source clone, không xóa ảnh/cache/lịch sử. Không claim PASS nếu chưa có evidence.
