# OTIS CULLING V9 — Master Plan R3 & Export Hotfix

> Contract: [00-START-HERE](../../../engineering-contract/00-START-HERE.md) v1.1 + [01](../../../engineering-contract/01-SOURCE-SAFETY.md), [02](../../../engineering-contract/02-LEAN-QA-LOGS.md), [03](../../../engineering-contract/03-BUILD-HANDOFF.md), [04](../../../engineering-contract/04-PLAN-TEMPLATE.md), [06](../../../engineering-contract/06-DECISION-REGISTRY.md), [07](../../../engineering-contract/07-REVIEW-GATES.md). AGENTS.md bắt buộc. PLAN_CONTRACT_ACK=v1.1; D001–D016.
> Agent: Superpowers writing-plans; khi được duyệt thực thi superpowers:executing-plans inline một agent, TDD có chọn lọc, verification-before-completion. Shared Contract ưu tiên hơn worktree, subagent, review/test rộng mặc định của skill. Trạng thái: PLAN_DRAFT / WAIT_OWNER_APPROVAL.

**Goal:** Thu gọn ảnh đẹp dư trong cùng bối cảnh và cùng nhóm chủ thể; khắc phục 0 drop của R2/R2.1; không làm mất nội dung, đại diện, kết quả chất lượng hoặc Export. Tỷ lệ 25–30% là mục tiêu tham chiếu, không quota.
**Architecture:** giữ Phase 1; giữ nguyên Time Episode; R3 tách Background Context → Subject Group → Content Protection → Editorial Selection → atomic publish/reconcile. Tăng tốc là execution strategy độc lập, diagnostics xuyên tầng.
**Tech stack:** CPython 3.12.10 AMD64 đã pin, PySide6, SQLite, OpenCV/NumPy, MediaPipe, SFace, DINO/ONNX CPU hiện có. Không model/dependency mới.
**Spec:** [02-DECISION-REGISTRY.md](02-DECISION-REGISTRY.md), [03-EVIDENCE.md](03-EVIDENCE.md), [04-SELECTOR-TASKS.md](04-SELECTOR-TASKS.md), [05-PERFORMANCE-TRACE.md](05-PERFORMANCE-TRACE.md).

**Owner scope:** 11 hạng mục R3-01..11 đã sơ duyệt qua trao đổi, xác nhận cùng nền/cùng nhóm chín cặp. Chỉ OTIS mặc định – Ít duyệt, workflow3, policy1, variant0, recipe1 ở đường R3 mới. Giữ Auto/Thận trọng/custom, V1/V2 và lịch sử. Các quyết định kỹ thuật T31–T40 là PENDING_OWNER; plan không tự phê duyệt. Chỉ triển khai sau khi owner duyệt plan/decisions và yêu cầu thực thi.
**Baseline:** repo %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING; v9/update, HEAD = remote 0f70186bda99ead677a6e9353620ecf11124c992, sạch trước authoring. Build source [private-id]; 0f70186 chỉ receipt docs. R2.1 run 08:55, 844 → 451/0/393, 0 drop. Xem 03, không reset về baseline lịch sử.
**Build mode:** DEV_CANDIDATE cho giai đoạn thực thi sau duyệt; authoring hiện NO_BUILD. D002/D003/D008/D009/D015: một build cuối từ clean committed source; normal push đúng v9/update. Owner đã giao quyền quyết định commit/push/build cho các plan được duyệt thực thi; lần này chỉ lập plan, không commit/push/build. Không HANDOFF.
**QA duy nhất:** [06-QA-VA-BAN-GIAO.md](06-QA-VA-BAN-GIAO.md), exact non-Qt selectors có deadline; owner 100% GUI, chạy ảnh thật, COPY, hiệu năng. AI đọc logs/snapshot read-only. [PROGRESS.md](PROGRESS.md) là checkpoint duy nhất.
**Blockers/unknown:** R2.1 có 121 nền DIRECT nhưng 0 content coverage; chưa có log ID cặp; không có classifier vật phẩm/physical type đáng tin cậy; cache DINO chỉ 523/844, SFace mới không đủ 9 cặp; ngưỡng mới và RAM chưa calibrated; chưa có R3 runtime witness. Không xem fixture tổng hợp là chứng minh hiệu quả album. Check-only build hiện PASS; actual G4 vẫn NOT_RUN.

## Phạm vi khóa (đặc biệt Episode)
Không thay đổi dù trước đây đã thảo luận phương án bỏ pose gate: yêu cầu mới nhất loại Episode khỏi R3. Giữ nguyên sources/capture_timeline.py, culling/shoot_timeline_v2.py, shoot_selector_v2._valid, valid/cached_only gate, cùng stream, gap/span hiện có, MAX_EPISODE=64, singleton skip, tie/reset/stale/merge boundaries và thứ tự. Với cấu hình tham chiếu 30s/180s: 841 ảnh, 110 episode, 18 singleton; ba ảnh thiếu pose vẫn bị loại khỏi timeline. Không reconnect, không lookahead xuyên episode, không thay default/validation gap/span, không đưa mô phỏng 108 episode vào acceptance R3. Các ý Episode đã ghi nhận cho plan riêng sau này, không task R3.
Giữ model/raw schema/cache key/quality Phase1, các logic V5–V9 và UI Export đã nghiệm thu. Các thay đổi performance Phase1 chỉ là scheduling/data reuse có equivalence, không sửa ngưỡng/decision. Export Hotfix = regression guard của U01–U08 (đặc biệt U02/U05/U08), không phát sinh redesign/transfer patch khi chưa có lỗi mới.

## Approaches đã cân nhắc
- A: tiếp tục nới từng gate R2.1 — reject: vẫn trộn nền, live, nội dung; hai lần owner run 0 drop.
- B: tăng gap hoặc nối episode — DEFERRED_OWNER, ngoài phạm vi này.
- C: selector phân tầng riêng trong episode bất biến + local cap, proof trực tiếp, trace + perf patches độc lập — hướng đã thống nhất; chi tiết T31–T40 chờ duyệt.
- Không chọn all-pairs, quota toàn album, model mới hoặc rewrite Phase1. Không giữ nguyên strict_frame bắt buộc như R2.1.

## Review focus
(1) Cùng backdrop nhưng người đổi, ảnh in hoặc khách mới: cùng background không đủ quyền drop (Q32/Q33).
(2) Cùng chủ thể SIDE/occluded hoặc zoom khác: pending != khác cảnh; không chain/crop mất nội dung (Q32/Q33/Q34).
(3) Ảnh đẹp nhất bị override, đại diện fallback hoặc spare dependency ngoài context: giữ/suspend, không promote (Q34/Q35).
(4) V1/V2 saved Gu/reopen/cached-only, malformed/unknown R3 metadata: không áp semantics mới (Q31/Q35).
(5) Auto scheduling bị hủy/lỗi/ảnh lớn, log thiếu: kết quả không lệch, bounded resources, một writer (Q36/Q37).

## G0 — preflight (authoring đã đọc; executor phải xác nhận lại)
- [ ] Đọc contract theo AGENTS, master/map/decisions/QA/PROGRESS; kiểm tra Git/remote, drift, owner changes, decisions đã duyệt; ghi ACK/IDs, exact paths, expected source/build.
- [ ] Recheck build.cmd --check, installed.model_directory, package_windows.verify_build_inputs/inspect_archive/verify_shared_model_layout, 12 runtime model assets và pinned environment; nếu regression block D002/D009. Không thực hiện setup.
- [ ] Lock acceptance scope và từng T quyết định. Chỉ khi owner approve execution mới sang G1.

## G1 — impact
- [ ] Lock [01-SOURCE-IMPACT-MAP.md](01-SOURCE-IMPACT-MAP.md); file mới ghi PROPOSED_NEW, path/caller hiện tại đã xác minh. Kiểm tra 07 matrix, raw/legacy/mode/history/manual/transfer/cancel, source freeze.
- [ ] Chụp provenance, hash các file Episode frozen, model/packager; freeze default và settings values; không đo lại album.

## G2 — thực thi theo thứ tự (chi tiết 04/05)
- [ ] A/T31,T39: version route + schema trace / metadata contracts; Q31/Q37. Đường R3 chưa active cho production cho đến G2-D/E.
- [ ] B/T32,T33: background độc lập, cache features/ORB budget + lookahead trong episode; Q32.
- [ ] C/T34,T35: subject roster, observed group / partial / physical proof độc lập, lookahead; Q33.
- [ ] D/T36,T37: content protection + editorial rank/cap + compatibility V1 evidence + publication/reconcile; Q34/Q35. R3-05/06/07/08/09.
- [ ] E/T31,T38: kết nối current factory route, Export regression; hoàn tất Q31/Q35 một lần trên hợp đồng tích hợp. Không đổi UI Export.
- [ ] F/T40: performance patches theo 05, Q36; logs đi cùng từng task. PERF-A,B,D ưu tiên; C/E/F chỉ qua gate evidence/approval cụ thể, không mở scope vì thiếu benchmark. Tách commit logic và perf khi được phép, một build cuối, không test GUI.
- [ ] Hoàn thành các phần độc lập được phép liên tục; ghi HOLD/BLOCKED và lý do cho phần chưa có bằng chứng; D014.

## G3 — lean verification
- [ ] Một scoped self-review + AST changed/new Python + git diff --check. D011/D014; exact receipts trong 06; không rerun node đã pass nếu dependency/hash không đổi, không full suite/Qt/native model replay.
- [ ] Ghi code/targeted logic status riêng. 9 cặp, K4, E42, regression ảnh thật và target ratio chưa được chứng minh bằng fixture.

## G4 — build
- [ ] Freeze exact authorized changes; commit/push normal đúng branch, không add dư. One DEV_CANDIDATE từ build.cmd qua qa_v5.run_child, 1200s + 120s verification; 03 áp dụng. Nếu thiếu quyền approval/clean freeze thì BLOCKED_SOURCE_FREEZE.
- [ ] Actual PE/SHA/embedded lookup/payload/pinned model licenses; root EXE, prior candidates, shared models unchanged; no local models/junction. Record actual receipt/source commit separately from docs commit.

## G5 — owner acceptance
- [ ] Owner mở đúng EXE, test UI/Export và fresh -002/1 cấu hình như R2.1, xác nhận trace exact run. Trước tiên đối chiếu các cặp ORB cùng nền nhưng không gom/không thay thế; kiểm 9 cặp, K4, episode42, old regression.
- [ ] Owner nếu cần đối chứng Auto OFF/ON trên cùng workload, fresh semantics và source; AI đọc logs, không chạy hộ. Đánh giá số Đạt, protected content, dropped/representative links, cache, stage/queue/RSS. Không ép 25–30%; thiếu evidence thì HOLD.
- [ ] G5: GUI_PENDING_OWNER / EFFECTIVENESS_NOT_TESTED / PERFORMANCE_NOT_TESTED đến khi có owner run.

## G6 — delivery
- [ ] HANDOFF_NOT_REQUESTED; không portable/archive/root replacement/cleanup. Receipt-only docs commit/push sau build khi được duyệt thực thi; không rebuild vì docs.
