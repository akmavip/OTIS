# OTIS CULLING — Mandatory agent instructions

## Bước đầu bắt buộc cho mọi tác vụ OTIS

Áp dụng trước khi tạo hoặc sửa kế hoạch, trước khi thực hiện và mỗi lần tiếp tục công việc, kể cả sửa nhỏ.

1. **Xác định yêu cầu.** Phân biệt câu hỏi, rà soát, lập kế hoạch và triển khai. Thực hiện preflight bên dưới theo thứ tự. Đọc các quyết định đã khóa, kiểm tra nguồn và bằng chứng trước khi hỏi. Khi tiếp tục, đối chiếu checkpoint, nhánh, HEAD, diff, tệp mới và phạm vi đã duyệt.
2. **Làm rõ trước khi lập kế hoạch.** Kiểm tra vấn đề, mục tiêu, điều phải bảo toàn và cách nghiệm thu. Nếu còn điểm chưa rõ, dùng `grill-me` theo R2. Skill này gọi `grilling`. Khi không có công cụ gọi skill, đọc trực tiếp `~/.agents/skills/grill-me/SKILL.md` và `~/.agents/skills/grilling/SKILL.md`. Giữ quy tắc OTIS nếu hướng dẫn khác nhau. Một agent chính tự tra cứu, hỏi từng quyết định theo thứ tự phụ thuộc bằng giao diện chọn có ô nhập tự do. Chốt cách hiểu với chủ dự án trước khi lập kế hoạch. Nếu đã rõ, không hỏi lại.
3. **Kiểm tra quyền trước khi làm.** Chỉ hỏi hoặc rà soát thì dừng ở báo cáo. Khi cần thay đổi, trình kế hoạch và dừng ở G1. Chỉ triển khai sau khi kiểm tra bằng chứng duyệt đúng phiên bản và phạm vi trong checkpoint. Xác nhận cách hiểu không cấp quyền triển khai. Nếu phạm vi thay đổi, dừng phần phát sinh và trình lại.

**Mandatory owner lock** - Read [QC01–QC13](docs/superpowers/plans/2026-12-29-otis-studio-qc1/02-OWNER.md) alongside ST01–ST08 at every preflight. Only explicit owner requests may change these decisions or their protection. Preserve them through refactors, merges and rollbacks. Stop affected work and ask if unclear.

**Mandatory for OTIS Studio and successors.** Read [ST01–ST08](docs/superpowers/plans/2026-12-29-otis-v9-ui-studio/03-OWNER-DECISIONS.md) during preflight. Only an explicit project owner request may change these decisions or this protection. Preserve them across refactors, merges and rollbacks. Stop affected work and ask the owner if scope conflicts or is unclear.

Applies to **every AI coding agent, every new plan, every resume, and every build** in this repository. This file is an entrypoint, not a replacement for reading the actual rules.

## Cách hỏi và xin duyệt trong mọi tác vụ

- Trước khi lập kế hoạch, tự kiểm tra nguồn và các quyết định đã chốt. Nếu còn mơ hồ về vấn đề, mục tiêu, hành vi cần giữ hoặc tiêu chí nghiệm thu, dùng `grill-me` để làm rõ từng điểm theo thứ tự phụ thuộc. Nếu thiếu skill, báo rõ và hỏi từng điểm theo cách dưới đây, không tự cài. Đã đủ rõ thì lập kế hoạch ngay.
- Mọi câu hỏi cho chủ dự án đều dùng giao diện chọn có ô nhập tự do, ưu tiên `request_user_input_async`. Quy tắc này áp dụng cả khi gặp lỗi, xin duyệt và đổi phạm vi. Không hỏi bằng văn bản thuần hoặc lặp lựa chọn Khác khi đã có ô nhập. Thiếu giao diện phù hợp thì báo giới hạn và dừng phần phụ thuộc.
- Khi xin duyệt, ghi rõ phiên bản và phạm vi, đặt **Duyệt** đầu tiên và dùng ô nhập cho **Ý kiến khác**. Tách riêng các phần duyệt độc lập. Chỉ phản hồi duyệt rõ ràng đã gửi mới có hiệu lực. Có góp ý thì cập nhật và trình lại phần đó.

## Bắt buộc trình kế hoạch và bảo vệ chức năng hiện có

Đọc [Làm việc với AI trong OTIS](docs/LAM_VIEC_VOI_AI.md) tại mỗi preflight, sau bộ hợp đồng ở bước 1. Áp dụng cả sửa nhỏ, hotfix một tệp, tối ưu, refactor và tiếp tục sau khi mất ngữ cảnh.

1. **Hỏi hoặc yêu cầu rà soát chỉ cho phép đọc và báo cáo.** Trước khi thay đổi, lập hoặc cập nhật một kế hoạch theo [04](docs/engineering-contract/04-PLAN-TEMPLATE.md). Trước duyệt chỉ khảo sát đọc và viết hồ sơ kế hoạch. Không tự mở rộng từ rà soát sang sửa.
2. **Trình kế hoạch cho chủ dự án rồi dừng ở G1.** Gửi đường dẫn, mục tiêu, phạm vi, giả định, hành vi phải giữ, rủi ro, kiểm tra và cách quay lui. Ghi `PENDING_OWNER`. Chỉ sang G2 khi chủ dự án duyệt rõ kế hoạch và phạm vi đó. Chọn nhánh, trả lời kỹ thuật, im lặng hoặc duyệt demo không phải duyệt triển khai. Ghi căn cứ duyệt vào checkpoint. Không hỏi lại phần đã duyệt còn hiệu lực.
3. **Phải có bằng chứng về ảnh hưởng.** Trước sửa, lần theo nơi gọi và nơi dùng kết quả, lập bản đồ theo [01](docs/engineering-contract/01-SOURCE-SAFETY.md) và ma trận [07](docs/engineering-contract/07-REVIEW-GATES.md). Sau sửa, đối chiếu diff và kết quả trước–sau với từng hành vi phải giữ. Thiếu bằng chứng ghi NOT_VERIFIED, không kết luận “không ảnh hưởng”.
4. **Phát sinh ngoài phạm vi thì dừng phần đó.** Nêu lý do, cập nhật bản đồ và QA, trình phần thay đổi để chủ dự án duyệt. Tự sửa kế hoạch không cấp quyền triển khai. Giữ nguyên thay đổi chưa được duyệt, không tự hoàn tác, commit, push hay build.

## Default development branch

- The owner-selected default development branch is `v9/update`. Start new development, investigation, testing and builds from `v9/update`.
- At preflight, verify the actual branch. If no other branch is named by the owner, use `v9/update` and keep `main` unchanged.
- An explicit owner request for another branch takes precedence for that scoped task. Do not switch away from a dirty checkout without preserving or resolving its changes first.
- Treat `main` as a release or comparison branch. Do not commit, push or build a release from `main` unless the owner explicitly asks for it.

## Mandatory preflight, in order

1. Read `docs/engineering-contract/00-START-HERE.md` in full, then `01-SOURCE-SAFETY.md`, `02-LEAN-QA-LOGS.md`, `03-BUILD-HANDOFF.md`, `06-DECISION-REGISTRY.md`, `07-REVIEW-GATES.md` and `08-PRIVACY-GIT.md`. Read `04-PLAN-TEMPLATE.md` before creating/revising a plan. Read `05-V5-V9-AUDIT.md` when handling migration/build/process regressions.
2. Read [PROJECT_BRIEF](PROJECT_BRIEF.md), [CURRENT_STATE](CURRENT_STATE.md), the relevant [SPEC](docs/README.md), then the owner-approved plan master, impact map, QA manifest and checkpoint. If no plan is active, use the new request and 04 to define scope. Never resume a historical task on the strength of its old header. Inspect actual Git branch, HEAD, status and code paths; never assume the historical plan baseline is still current.
3. In the plan/checkpoint, record: `PLAN_CONTRACT_ACK=v1.2`, applicable D IDs, build mode (DEV_CANDIDATE / HANDOFF_PORTABLE / NO_BUILD), allowed files, regression risks, targeted checks, owner GUI/log acceptance and blockers.
4. If a plan or prompt conflicts with the shared contract, **do not silently follow the weaker rule**. Apply the stricter safe rule and report the conflict; only an explicit newer owner instruction can approve an exception. Missing contract/read receipt means PREFLIGHT_BLOCKED.
5. Follow the execution gates. Do not claim PASS based only on code edits or an old test receipt.
6. Before each authorized commit, run `python -B tools/check_staged_privacy.py`, inspect staged changes and check author, committer and message for private information. Keep real evidence outside Git. Follow [D017 and D018](docs/engineering-contract/08-PRIVACY-GIT.md) for privacy and documentation updates. This is an explicit check, not an installed hook.

## Non-negotiable defaults

- The only source repo is `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING`. Do not clone, create a parallel handoff source/worktree, reset, stash, rebase, force-push, or overwrite owner files by default.
- One main agent; scoped changes; preserve source photos, old catalog, old cache and history. No algorithm/model/threshold/mode change outside the approved plan.
- Owner performs **100% GUI acceptance**. AI performs bounded static/focused non-Qt checks, then diagnoses owner's actual runs from logs/evidence. Do not run GUI/Qt automation, full suites, whole-album reruns or benchmarks by default.
- **DEV_CANDIDATE:** model files are shared from repository `models/`. Never copy a new `models/` directory beside a development EXE. Do not generate a separate handoff.
- **HANDOFF_PORTABLE:** only when owner explicitly requests a handoff; see formal definition in `03-BUILD-HANDOFF.md`. An ordinary request to build/test an EXE is NOT a handoff request.
- DEV packaging was fixed in `fcc9c3a`. `tools/package_windows.py` validates the embedded resolver, pinned shared hashes and absence of a local models directory; `build.cmd` uses a new DEV path only, never installs packages or replaces the root EXE. Recheck actual tools and block with BUILD_BLOCKED_CONTRACT if they regress. Do not automatically clean historical candidates.
- Distinguish CODE / TARGETED_CHECKS / BUILD / GUI_OWNER / REAL_RUN_EFFECTIVENESS / PERFORMANCE_EVIDENCE. A check not run is NOT_TESTED, not PASS.
- Do not automatically create commits/push/hand-off archives unless consistent with the approved plan or user instruction. If permitted, stage only owned files and use normal pushes on the current approved branch.

Historical plans and briefs are references for their specific requirements. This contract overrides their old defaults for future or resumed work; it does not retroactively change their completed evidence.


## Commit, push and dependency evidence

After the owner explicitly approves a plan and its scope, commit and push that approved scope immediately before starting another task. Stage only the approved files. Keep unrelated dirty or untracked files untouched. Record the commit SHA, pushed branch and verification result in the plan checkpoint. If push fails, report the blocker and do not broaden the commit.

Every build-affecting task must record the dependency manifest, Python/runtime version, machine identity needed for reproducibility, missing or mismatched packages and the exact check result. A success on one machine does not prove another machine is ready. Use the repository dependency checker and fail the build when a required package, native module, font or runtime asset is missing or differs from the lock.
