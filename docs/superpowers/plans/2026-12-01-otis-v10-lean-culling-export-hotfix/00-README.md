# OTIS V10 — Lean Culling Engine & Export Hotfix

> Contract: [00-START-HERE](../../../engineering-contract/00-START-HERE.md) v1.1 + [01](../../../engineering-contract/01-SOURCE-SAFETY.md), [02](../../../engineering-contract/02-LEAN-QA-LOGS.md), [03](../../../engineering-contract/03-BUILD-HANDOFF.md), [04](../../../engineering-contract/04-PLAN-TEMPLATE.md), [06](../../../engineering-contract/06-DECISION-REGISTRY.md), [07](../../../engineering-contract/07-REVIEW-GATES.md). [05](../../../engineering-contract/05-V5-V9-AUDIT.md) consulted. AGENTS.md mandatory. PLAN_CONTRACT_ACK=v1.1; D001–D016 apply.
> Status: PLAN_DRAFT / WAIT_OWNER_APPROVAL. One main agent, LEAN EXECUTION. No worktree, subagent, broad QA or changes during authoring.

**Goal:** Đúng Gu Ít duyệt: tự chọn ảnh đẹp nhất trong nhóm thực sự thay thế được; bỏ ảnh dư, không tạo thêm việc duyệt cho owner; bảo toàn critical chất lượng hiện tại và nội dung quan trọng. 0 ảnh Duyệt tự động là hard gate, 25–30% Đạt là mục tiêu tham chiếu, không quota. Owner đánh giá baseline critical đã đúng khoảng 90% theo ý mình (nhận xét, không phải metric accuracy).
**Architecture:** preserve Phase 1 quality and base decisions; V10 bounded candidate retrieval -> adaptive direct pair verification (background/subjects/content) -> rank representative -> atomic publish/reconcile. No hard Episode, no rigid intermediate context partition; reuse useful time and cached evidence. Media compatibility and performance are independent, guarded changes.
**Stack:** existing pinned CPython 3.12.10 AMD64, NumPy/OpenCV/SQLite/PySide6/MediaPipe/ONNX/SFace/rawpy; no new model or dependency.
**Owner scope:** source discussions [Episode]([private-link]), [R3 report]([private-link]), current conversation: merged A–E, approved 0 automatic Review, focus exclusively on factory OTIS mặc định Ít duyệt/workflow3/policy1/variant0/recipe1. Auto/Cautious/Standard/custom and V1–V3 saved history unchanged; shared media fixes only where guarded or decision-equivalent, broader behavior needs approval. Do not change existing critical rules/thresholds/fallbacks. New defects in critical are proposal-only pending owner approval. Export Hotfix means preserve latest unified filter and exact Export contract; no redesign or speculative transfer patch.
**Baseline:** %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING; branch v9/update, HEAD=upstream 171ac4a6687f295338b9ebe4c4265dbfe9198ec4; clean before authoring; latest implementation b35a35bf5c287469ee7fe82d299c799e64ca9484 (UI); real R3 build 078ca9d4dcbdd4b39a9843ceb03dfeb89d4c9f6a, run [private-id]. Do not reset to older hashes. Evidence [03](03-EVIDENCE.md).
**Build mode:** NO_BUILD for authoring; planned DEV_CANDIDATE for approved implementation and explicit execution/build authorization only. One clean committed source build using shared repo/models, no overwrite, no HANDOFF. No commit/push in authoring. Check-only build wrapper PASS; actual V10 build NOT_RUN.
**QA:** [06-QA-VA-BAN-GIAO](06-QA-VA-BAN-GIAO.md) sole manifest; [PROGRESS](PROGRESS.md) sole mutable checkpoint. Owner 100% GUI, real album, COPY, performance; AI reads exact linked logs. No new owner-album run or benchmark by AI.
**Known blockers:** no calibrated V10 pair thresholds, no labeled global negative set or actual V10 result; DINO 523/844 (267/451 Keep), SFace collected on 61; MPO optimizer bypass, RAW clock loss, unverified real RAW decoder compatibility; no reliable static/ritual classifier. 0 review proven on reference R3 only, not all future inputs. Candidate-only simulation cannot prove equivalence or speed. Critical tilt currently warning/disabled by factory; do not invent auto-reject. Current UI build receipts are not owner GUI acceptance.

## Documents / decision precedence
- [01-SOURCE-IMPACT-MAP](01-SOURCE-IMPACT-MAP.md): allowed files/symbols, callers, state, protection.
- [02-DECISION-REGISTRY](02-DECISION-REGISTRY.md): approved owner direction vs proposed technical decisions; owner approval of master needed before execution.
- [03-EVIDENCE](03-EVIDENCE.md): actual linked baseline, critical fence, acceptance corpus.
- [04-ENGINE-TASKS](04-ENGINE-TASKS.md): A/B/C + X Export and publish; phase 0 simulation gate.
- [05-MEDIA-PERFORMANCE](05-MEDIA-PERFORMANCE.md): D + E telemetry, controlled ablation/HOLD.
- [06-QA-VA-BAN-GIAO](06-QA-VA-BAN-GIAO.md): exact nodes, deadlines, owner acceptance.
- [PROGRESS](PROGRESS.md), [PROMPT-CODEX](PROMPT-CODEX.md): resume and execution.

R3 E-FREEZE remains immutable for old selectors/history; V10 explicitly supersedes hard Episode only in new guarded route. Earlier 10% review target and sample_075 Review fallback are superseded by 0 auto review. R3 UI/Export U01–U08 + later Unified Filter R2 corrections take precedence over old UI specs. Do not resurrect old selector or run R3 and V10 consecutively for same final decision. No duplicate source or vector DB.

## G0 — preflight
- [ ] Re-read AGENTS + contract 00,01,02,03,06,07,04/05, master/map/decisions/QA/checkpoint. Record explicit approval, exact Git branch/HEAD/upstream/status, D IDs, allowed paths and build mode. Check latest owner changes, no reset/stash/rebase.
- [ ] Verify actual pinned model resolver/packager, build.cmd --check, model provenance, current source/cache/log paths, owner run IDs. No installation/deletion. Conflicting code/worktree/model layout => PREFLIGHT_BLOCKED or BUILD_BLOCKED_CONTRACT.
- [ ] Capture hashes of frozen critical/legacy/UI/transfer paths and reference actual R3 base action/critical measurements from read-only snapshot/trace; flag later refilter on same run. Distinguish evidence from owner judgment; no old snapshot mutation.

## G1 — impact / phase 0 evidence
- [ ] Lock exact symbols in 01 and feature decisions in 02, source-version and cache boundaries. Record hard negatives, no new threshold implied by evidence.
- [ ] After plan approval, bounded read-only retrieval simulation (04 S0–S3) on cached R3 16:18; no native inference or whole-album run. Compare candidate recall against owner pair labels, known negatives, cost/caps and missing evidence. No claim of full keep/reject outcome or actual speed. Pick simplest justified source; if not proven, HOLD affected route; continue independent D and diagnostic work.
- [ ] Freeze regression cases and choose exact QA nodes. New critical defect outside C01 expression => write evidence/proposed patch in PROGRESS, request owner approval, do not change critical code. No threshold guessing or special-casing filenames.

## G2 — implement sequentially after approval
- [ ] A1: guarded marker4 and version contract (inactive until gate); bounded retrieval with soft time, no episode constraint, deterministic candidate priority and budgets.
- [ ] A2: direct evidence adapter for background (zoom, crop, orientation, agreement None vs conflict) and subject roster (face+body, independent physical type/role/identity), no pose admission gate, no new models. Preserve old APIs.
- [ ] B: equivalent content + local cap, direct replacement only, preserve quality gates and legacy dependencies, atomic publish and manual reconciliation. C: separate expression rank/quality proposal, no unapproved critical thresholds; 0 automatic Review. Versioned route activated only after affected logic gates pass.
- [ ] D: RAW metadata + supported media capability checks; PERF-A/B/D with exact pixel/orientation/source equivalence; conditional model ablation, Face Detail/SQLite diagnostics only until evidence/approval. Shared cross-mode paths frozen unless decision-equivalent verified and approved.
- [ ] E/X: bounded trace, cache compatibility, legacy/history/manual/Unified Filter/Export regression. No new transfer code unless a specific defect is found and mapped/approved; keep all prior accepted actions.
- [ ] Checkpoint per task; independent work continues if a gate blocks. One agent and one scoped review; do not reimplement old algorithms wholesale.

## G3 — lean verification
- [ ] 06 exact targeted non-Qt nodes only, AST/diff/exact allowlist, relevant frozen hashes and old receipts. D014 initial witness + at most two meaningful attempts. No full suite, native model benchmark, GUI or album. Ensure critical base decisions cannot be promoted, source/technical/manual preserved, no automatic Review generated by new route; no GUI hiding. All prior accepted conditions remain.
- [ ] Record CODE / TARGETED_CHECKS separately; fail critical/mode/export/version guard => no active V10 release. Missing evidence => NOT_VERIFIED, no simulated product PASS.

## G4 — build DEV (conditional)
- [ ] After explicit approved execution, exact stage/commit/normal push only v9/update, clean frozen source+plan, no other edits during build. Existing bounded supervisor build.cmd 1200s + 120s verify; pinned dependencies/models, actual PE/SHA/embedded V10 resolver/modules, no models sidecar/link, root EXE/old candidate/model unchanged. One build; receipt-only docs not cause rebuild. No HANDOFF. If authorization absent, NO_BUILD.

## G5 — owner run / acceptance
- [ ] Owner tests GUI/export and actual fresh 844 album with exact Gu/source/version/fresh/model/provider/Auto state; optionally RAW 576 reference set if available, other old case sets if needed. AI reads exact run IDs, per-photo results/critical labels, direct replacement closure, candidate/stage/budget metrics. 0 automatic Review hard; technical errors/explicit user choices separate. Target ratio only if safe. Diagnose deviations; no new unapproved patch.
- [ ] GUI_PENDING_OWNER, EFFECTIVENESS_NOT_TESTED, PERFORMANCE_NOT_TESTED until observed. Separate product acceptance vs code and build.

## G6 — delivery boundary
- [ ] HANDOFF_NOT_REQUESTED. No portable/archive/root replacement/cleanup. No deleting legacy implementation/model/cache/history. Record final separate statuses, exact artifact path/hash only if built, actual blockers and pending owner decisions.
