# OTIS CULLING V9 — Master Plan R2.1 & Export Hotfix

> Contract: [00-START-HERE](../../../engineering-contract/00-START-HERE.md) v1.1, AGENTS.md, 01/02/03/04/06/07 và 05 audit. PLAN_CONTRACT_ACK=v1.1. D001–D016 áp dụng; không sao chép lại quy chuẩn.
> Scope P0–P6 đã được owner chốt và yêu cầu thực thi code ngày 01/12/2026. Các quyết định chi tiết mới ngoài hướng đã duyệt ở 02-DECISIONS-EVIDENCE.md là PENDING_OWNER, không tự kích hoạt. Một agent, Superpowers inline + Desktop Commander.

**Mục tiêu:** khôi phục khả năng thu gọn của NATURAL, tạo cụm dựa trên bằng chứng riêng biệt với quyền loại ảnh, sử dụng lại chứng cứ live theo episode, giảm công việc vô ích khi finalize; bảo toàn nội dung, chất lượng Phase1 và Export. 25–30% là tham chiếu; tuyệt đối không ép quota.
**Baseline thực tế:** repo %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING; branch v9/update, HEAD = origin/v9/update (remote ls-remote) 8fd48558bc1712311a86b63bbf2c4fb438c8118c, sạch trước khi lập plan. R2 code/build commit 03c47f69815e00f664c2f28c8795e302a74b7579, owner-run 07:17 liên kết exact. V1 run 23:46 trước đó là đối chứng; không reset lịch sử. Tech: pinned CPython 3.12.10 AMD64, SQLite, OpenCV/NumPy, MediaPipe, ONNX Runtime, PySide6, PyInstaller hiện có.
**Build mode:** DEV_CANDIDATE, chỉ khi source freeze/QA và quyền commit riêng được xác nhận (D015/03/07); check-only preflight đã đạt. Không push ngầm, không HANDOFF. Nếu quyền commit chưa rõ, G4 BLOCKED_SOURCE_FREEZE, không bypass packager.
**Owner:** 100% GUI, album thật, COPY, performance. AI chỉ đọc dữ liệu/logs. QA duy nhất 06-QA-VA-BAN-GIAO.md, không suite/Qt/album/benchmark.
**Known blockers:** NATURAL 844/844 không có positive content branch R2; static/occlusion thiếu positive production provider; 821/822 context unverified; source I/O chưa tách timing; 9 quyết định cũ chưa có owner ground truth để auto phục hồi; không có bằng chứng mới cho model/threshold relax. Export Hotfix là baseline đã nghiệm thu, chỉ regression guard.

## Tài liệu
- 01-SOURCE-IMPACT-MAP.md: file/symbol/caller được phép, cache, rollback.
- 02-DECISIONS-EVIDENCE.md: số liệu run thật, T21–T28, 9 cặp witness và K4.
- 06-QA-VA-BAN-GIAO.md: QA duy nhất, hard negatives, owner checklist.
- PROGRESS.md: checkpoint duy nhất; PROMPT-CODEX.md: resume.
- Review focus: NATURAL qua provider thực, unknown != same; role witness không lan truyền theo chain; bảo vệ crop/prop/guest/action, thiếu pose; giới hạn ORB/source/identity; giữ direct final representative/spare closure, mask Export và saved snapshots.

## G0/G1 — preflight và impact
- [x] Đọc AGENTS/contract theo thứ tự; đọc R2 master/map/QA/checkpoint, UI Export master/map/QA/corrections; kiểm tra Git thực, nguồn/trace/cache, build.cmd --check và resolver/packager. ACK/provenance tại PROGRESS.
- [x] Khóa map và quyết định theo T21–T28. Chỉ sửa đường V2 và adapter đo riêng, không đổi V1/Automatic/Cautious/custom, legacy grouping, raw, defaults hoặc dữ liệu thật.
- [x] Ghi các gate HOLD và phạm vi thi hành. Nếu drift/overlap dừng phần bị ảnh hưởng, không reset.

## G2 — thực hiện tuần tự P0–P6
### P0 — NATURAL (T21)
- Q21 RED trước sửa: production ShootEpisodeEvidence -> build_shoot_contexts -> select_shoot_context/apply_shoot_selector, NATURAL với synthetic measured pose, texture thumbnail và SFace stub tại biên inference (không fake PairEvidence); xác minh positive drop và hard negative.
- Sửa _content_proof: NATURAL có đường chứng minh SAME_SETUP_ALTERNATIVE riêng; giữ DIRECT roster/count/geometry, matched đầy đủ, dữ liệu pose đo được. Dùng strict_frame, _visual, minor pose bounds V1 hiện có, whole-frame pixel agreement và known hand/edge/action veto; thiếu bằng chứng giữ. REPORTAGE và intent khác không tự mở quyền drop. Không chỉ thêm NATURAL vào set GROUP/PORTRAIT.
### P1 — tách context và content (T22)
- ShootEpisodeEvidence: cache direct observed-face match + independent background, chưa kết luận physical roster. Nếu tất cả observed faces match nhưng role chưa chứng minh, PARTIAL/OBSERVED, count UNKNOWN và no cap/replacement. build_shoot_contexts giữ membership trực tiếp anchor+last, không union/chain; content units vẫn riêng. Không biến ảnh UNKNOWN thành đủ điều kiện chọn.
### P2 — bằng chứng live nhiều ảnh (T23)
- Reuse RoleProof đã verified cho đúng asset + face_id trong cùng episode; không copy proof từ mặt tương tự sang ảnh mới, không kéo qua episode. Tách cache base pair khỏi đánh giá content/role; khi có thêm proof của chính row, re-evaluate cheap, giữ canonical order và bounded cache.
- Preflight adjacent + skip-one tối đa O(N), ưu tiên cặp có KEEP và visual support, giữ một phần MAX_ORB cho chứng minh trực tiếp khi select. Witness IDs gồm nguồn liveness thực, chỉ publish nếu mọi witness thuộc context và được revalidate/signed; conflict -> HOLD. Không nới FRONT/pose liveness hoặc giả định người thật từ body link. E05/E02 vẫn HOLD.
### P3 — zoom/crop (T24)
- Ghi overlap hai hướng; common region xác minh context độc lập. Không yêu cầu full coverage để membership. Cho phép chứng minh content coverage khi toàn bộ pixel ngoài vùng warp có đối chứng chính xác cùng tọa độ (cùng shape), cộng whole-frame independent agreement. Giữ full_coverage hình học riêng. Crop thực sự thiếu nội dung/edge/mask/region -> no replacement; không dùng tỷ lệ overlap làm giấy phép bỏ ảnh.
- Phương án coverage có hướng (wide có thể thay close nếu không mất chi tiết nội dung) và relaxed masked spatial distribution là T27 PENDING_OWNER; không triển khai ngưỡng mới khi chưa có owner labels.
### P4 — ORB candidate priority (T25)
- Trước hash/decode/inference: reject cheap known different intent, unresolved/duplicate face IDs, unequal observed face counts (chỉ HOLD, không loại), no observations. Candidate shortlist có visual support + at least one base KEEP, không all-pairs. Geometry trước SFace trên mọi probe; descriptor chỉ priority, không thay proof. MAX_ORB=6/episode, MAX_PAIRS=2016, max64 giữ nguyên. Cache base evidence cả negative ổn định; budget exhaustion transient. Không tăng budget để ép kết quả.
### P5 — SFace và đo chi phí (T26)
- Reuse episode-local collected vectors, kể cả miss; tránh inference khi cheap/geometry gate fail; tránh cached_visual_pair model init chỉ để chọn thứ tự. Phase1 DINO không đổi. Giữ full family SHA checks trước/sau source decode và trước publish; không skip bằng mtime. Bổ sung timing source verify / preview decode / full JPEG fallback chỉ khi requested_face_ids != None, riêng selector V2; thêm summary counters/selector revision R2.1. Không đổi model/key/preprocessing/fallback, cache-only không native decode/inference/write.
### P6 — regression + Export (T28)
- Chín cặp V1 ở evidence là owner witnesses, không hardcode trong production, không replay lịch sử. Local cap 1/2/1/1, direct final KEEP/spare closure, manual/technical/fallback/source protection. Không gọi lại global DELIVERY_BUDGET. PENDING_OWNER: nếu 9 cặp vẫn không được thu gọn, đối chiếu actual proof, owner label và chọn local compatibility rule riêng; không bypass R2 guards.
- Export U08 read-only code: COMPACT_SHOOT alias, base Đạt vs masked Mọi ảnh/COPY, exact logical IDs, stale/revision/family, no change to transfer. UI không chỉnh lại.
- Run GREEN Q21/Q22 + liên quan Q3/Q4/Q5 theo manifest; một review scoped; AST/diff.

## G3/G4 — code verification & DEV

**Execution status:** bounded code complete; targeted checks PASS; see PROGRESS for exact receipts and limitations. T27/T28 expansion HOLD; G4 BUILD_PASS after owner delegation (source [private-id], see PROGRESS for verified DEV EXE and SHA256). G5 pending owner.
- [x] G3 report CODE_COMPLETE/PARTIAL/BLOCKED; chỉ các node manifest, D014, receipts exact; không suy diễn hiệu quả thật.
- [x] G4: commit exact owned scope khi được phép (D015); clean tracked inputs, build.cmd một lần theo 03; no candidate/models (kể cả link), embedded repo/models, PE/SHA, pinned dependency/model/hash, root/old EXE unchanged. Không build từ dirty source. Push riêng khi owner cho phép; no source freeze workaround.
## G5 — owner acceptance
- [ ] Owner chạy đúng EXE R2.1 fresh -002/1 cùng cấu hình 1/2/1/1 gap30/span180 natural, test mask/COPY, UI accepted. AI đọc exact RUN_COMMITTED/run_id và logs. So H3/V1 vs H5/R2, K4 và 9 cặp, old regression witnesses. Quan sát target K4 1–2 khi đủ chứng cứ; giảm final KEEP nếu an toàn, 25–30% chỉ reference. Quan sát finalize <=259s tham chiếu cùng workload, số source/hash/decode/ORB/SFace và first/mid/last; không cam kết từ fixture.
## G6 — delivery
- [ ] HANDOFF_NOT_REQUESTED. Không thay root EXE, không xóa candidate cũ, không auto release. Nếu thiếu quyền build/commit hoặc proof, ghi blocker và tiếp tục phần độc lập được phép.
