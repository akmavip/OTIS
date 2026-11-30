# OTIS CULLING V9 — Master Plan R2 & Export Hotfix

> PLAN_ONLY · PRODUCT_SCOPE_APPROVED · TECHNICAL_DECISIONS_PENDING · NOT_EXECUTED
> Contract: [00-START-HERE](../../../engineering-contract/00-START-HERE.md) v1.1 + AGENTS.md, 01/02/03/04/06/07; 05 audit. D001–D016 apply. PLAN_CONTRACT_ACK=v1.1 authoring receipt in PROGRESS.md.
> For agentic workers: use superpowers:executing-plans inline only after approval; one primary agent. The owner contract overrides generic worktree, subagent fan-out, broad testing and handoff defaults.

**Goal:** Select wedding photographs as the owner does before PS/LR: preserve meaningful content, choose the best few frames per verified shooting setup, and reduce redundant representatives. 25–30% is a customary expectation, NEVER a quota or a PASS threshold.
**Architecture:** Time-first bounded candidate episodes → physical/semantic subject roles (live, printed, statue, object, unknown) → participant roster and static object identity → background/geometry → shooting context and protected content → editorial ranking → local configurable cap, direct replacement closure and atomic publication. Keep existing raw analysis, legacy scene/set and accepted UI/Export behavior available.
**Tech stack:** pinned Python 3.12.10 AMD64, SQLite, NumPy/OpenCV, MediaPipe, ONNX Runtime, PySide6, PyInstaller. No unapproved new model/dependency/provider.
**Spec:** 02-REQUIREMENTS-DECISIONS.md (R01–R19 and T01–T16), 03-EVIDENCE.md, 05-MODEL-PERFORMANCE.md. This R2 supersedes the unexecuted C/D/E R1 proposal, not the completed V9 UI/Export commits.
**Baseline:** %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING; v9/update; HEAD and origin/v9/update tracking 0a327ea309a7a2a86aeba2341a835944b6afd794, clean before authoring, observed 01/12/2026 VN. Current DEV receipt source [private-id], shared checkout models, no sidecar. Do not reset to historical hashes.
**Build mode:** NO_BUILD for authoring. Proposed execution DEV_CANDIDATE only on owner authorization, after frozen source and QA. No HANDOFF_PORTABLE.
**GUI/real-run:** owner 100% GUI, COPY, real album and speed. AI read-only exact-run logs/snapshots. **QA:** only 06-QA-VA-BAN-GIAO.md. No real-image inference/replay/benchmark by AI under this approval.
**Owner scope:** product direction approved in chat (“Ok chốt. Triển khai đủ các ý trên vào plan nhé.”); technical proposals still need approval. Export Hotfix is a protected completed baseline, not a new rewrite: only scoped integration of new reason/Gu and exact ID consistency if needed. No code/build/test/commit/push authorized now.
**Known blockers:** no ground-truth coverage for live vs static on all photos; E05/E02 accuracy not established; existing DINO spatial descriptors cannot verify certain zooms; no exact EXE-run trace ID in old logs; source D03/cache-scaling cost unmeasured; new proof and ranking not implemented. 01:09 -001 run is Automatic, not a latest -002 comparison. Gate HOLD means abstain/retain, not assume success.

## Documents and review focus
- 01-SOURCE-IMPACT-MAP.md: locked files/callers, conditional changes and rollback.
- 02-REQUIREMENTS-DECISIONS.md: requirement trace matrix, alternatives, exact interfaces and technical decisions for owner approval.
- 03-EVIDENCE.md: historical and current cache/log facts, case provenance and limitations.
- 05-MODEL-PERFORMANCE.md: all D01–D08/E01–E07 + PERF-01; early conditional gates, not blanket model approval.
- 06-QA-VA-BAN-GIAO.md: sole QA manifest, precise selectors and owner witnesses.
- PROGRESS.md: sole checkpoint; PROMPT-CODEX.md: future execution prompt.
Review focus: (1) clock ties/multiple cameras/time-only chain; (2) real person in still pose vs framed portrait/statue and static-only object; (3) missing body/occluded face vs new guest; (4) same background, different ceremony or person; zoom/orientation and unique crop detail; (5) fallback/legacy spare/manual/merge/stale and export mask after edits. Witness Q1–Q5 and owner checks.

## G0 — PREFLIGHT (execution NOT_RUN)
- [ ] Read AGENTS and contract 00/01/02/03/06/07/04/05, current plan and completed UI/Export master/map/QA/checkpoint. Record ACK and approval T01–T16, explicit edit/commit/push/build permissions. If absent, PREFLIGHT_BLOCKED.
- [ ] Revalidate canonical path, branch, HEAD/upstream/status, concurrent changes, pinned interpreter and model store/resolver/packager; actual paths, cache and trace sources. Do not rerun old gates. No build until G4 authorized.
- [ ] Lock owner acceptance datasets and separate -001 historical Automatic from -002 fresh Less Review; no new run by AI. Record R1 supersession, baseline drift and current approved options.

## G1 — IMPACT LOCK (NOT_RUN)
- [ ] Confirm exact file/symbol/caller map and decision contract; proposed new symbols only where explicitly marked. Lock allowed EDIT/CONDITIONAL paths; anything else READ_ONLY.
- [ ] Record approvals and hard negatives, cache compatibility and UI/export policy. If E/model gate or quality promotion semantics not approved, do not implement that branch. Preserve R1 and old source path; do not change existing thresholds or mode semantics outside R2.

## G2 — sequential implementation (NOT_STARTED)
P0 is G0/G1, P9 is G5. Every task records one checkpoint and relevant Q receipt; no task-by-task redundant builds or full suites. All new modules/functions named in 02 are proposed. Steps below are the ordered execution plan; exact tests in 06.

### P1 — Versioned policy, time-first windows, diagnostics foundation (C01/C07/C08/D08)
Files: otis_profiles.py, domain/settings.py, culling/decision_policy.py, new culling/shoot_timeline_v2.py, culling/delivery_context.py dispatcher; profile_editor.py controls; app.py/diagnostics linkage per map. Q1, Q5 linkage part.
- [ ] Q1 RED only when new contract absent; fixtures for options 1/1/1, old snapshots/modes, timelines/clock conflict. Implement version marker and new separate options storage; preserve V1 defaults and frozen snapshots.
- [ ] Implement build_time_episodes(records, options, validated_ids, should_cancel) per T03: all outcomes as timeline evidence; no membership based on gap alone. Keep capture_clock and old burst_gap=2 intact.
- [ ] Add minimal run-linked diagnostics D08 foundation before selector so later evidence comparable; instrument worker start/end, post-commit ID, stage and counters. No extra model calls. Preserve failure/cancel semantics.
- [ ] GREEN Q1 after guard/settings/timeline wired; Q5 after integration if shared dependency. Checkpoint P1.

### P2 — Static & subject role resolver (C03/C09/E05)
Files: new models/shoot_roles_v2.py; read-only static_pair.py, scene_subjects.py, subject_context.py, edge evidence. Q2.
- [ ] Define immutable role view with independent physical type and editorial importance (T04). Identify static regions with verified temporal/geometry evidence and semantic corroboration; do not assume still face or missing body is printed.
- [ ] Implement static-only/live/mixed/unknown routing. Static-only subject can be a pictured face, statue or object; do not run human ranking on verified static content. Use existing raw/model evidence; budgeted on-demand analysis only if separately approved.
- [ ] E05 gate: report actual evidence sufficiency. If not enough, mark role UNKNOWN and protect; research candidate model in 05, require owner approval for model/weights/license/cache/QA. Continue independent work, not silently mark E05 solved.
- [ ] Q2 assertions in combination with P3; checkpoint P2.

### P3 — Subject group matching and occlusion (C03/C04/E02)
Files: new models/shoot_roster_v2.py, models/face_identity.py optional scoped adapter, new culling/shoot_evidence_v2.py; read existing delivery_roster.py. Q2/Q5.
- [ ] Implement observed participant sets incl unresolved competitors, direct one-to-one SFace .64/.09, independently verified background/static exclusions, participant change vs detector mismatch. No raw role mutation.
- [ ] Construct bounded roster anchors (up to 3 direct witnesses); certify individual missing identities by spatial/occlusion/crop corroboration; no union-of-all faces or chain. Missing body alone does not split context.
- [ ] E02/E04 gate at P3: if person boxes or identity evidence actually insufficient, propose smallest fallback per 05. Do not add person detector for every photo without approval. UNKNOWN participant remains protected.
- [ ] GREEN Q2 once after P2/P3; checkpoint.

### P4 — Background, zoom and orientation (C05/D05/D06)
Files: new culling/shoot_evidence_v2.py; read v9_source.py, geometric_match.py, variants.py, models/embeddings.py. Q3/Q5.
- [ ] Implement cheap-first visual evidence independent of human pose; compare background/common visible region using bounded ORB alignment with masks derived from current face/body boxes. Geometry checks use approved T06, not global relaxation of pHash/DINO.
- [ ] Reuse existing verified DINO and per-pair cache. If full-frame spatial descriptors fail for crop, geometry may corroborate context; unique object/guest/action outside overlap still protected. Conditional new DINO-region measurement with separate key only after gate, no cached-only inference.
- [ ] Memoize canonical unordered pair evidence and explicit missing/contradictory states in episode; bound calls and reset on epoch/cancellation. Q3/Q5 integrated later.

### P5 — Shooting context + protected content (C01/C02/C05)
Files: new culling/shoot_context_v2.py; new culling/shoot_evidence_v2.py; legacy scene/set unchanged. Q3.
- [ ] Implement build_shoot_contexts(episode, evidence, options, should_cancel). Direct background AND roster/object evidence, independent anchor and last verified member, boundaries for genuine new participant, setup, object, ceremony/action.
- [ ] Use all timeline photos incl rejected frames for corroboration only, never make hard-rejected photo a selected replacement. Multiple scene_id/set_id permitted. Do not require MINOR pose for membership. Partial pose informs action distinction; unknown cannot be fabricated equal.
- [ ] Keep content coverage units (ceremony action, unique group/object or materially different story). Pose/expression/prop/framing changes in posed setup are alternatives, not automatic mandatory units. Q3 GREEN after P4/P5. Checkpoint.

### P6 — Editorial ranking and quality guard (C02/C09/C10)
Files: new culling/shoot_rank_v2.py; READ_ONLY ranker.py, portrait_rank.py, subject_quality.py, face/eye/blur rules. Conditional narrow quality branch only after T12 gate. Q4.
- [ ] rank_shoot_members(context, candidates, settings, evidence): compare real intended subjects vs secondary/background, group completeness, actual defect evidence, meaningful expression and posture, focus by intended plane, composition and detail. Use existing measures; never compare incompatible focus scales or invent numeric scores for missing data.
- [ ] For verified static-only content, compare focal object/region detail and exposure; no blink/face expression penalty from depicted face. For mixed content use both live group and relevant object coverage. Prefer true quality over minor variants. Keep deterministic ties.
- [ ] P6b CONDITIONAL: if owner-labelled evidence confirms Phase1 wrong reject due solely to printed face or intended focus, propose exact version-gated reevaluation (02/T12), impact map + separate approval and Q4b. Without approval protect legacy rejects and report missed recovery; do not promote via context selection.

### P7 — Cross-set representative/fallback, caps and Export integration (C06/C07/C08)
Files: new culling/shoot_selector_v2.py, delivery_context.py dispatcher/reconcile/closure, core.py versioned reason/fallback branch; workflows/reclassify.py derived metadata cleanup; desktop review_filters.py, detail_decision.py, issue_presentation.py, profile_editor.py; conditional UI/export adapters per map. Q4/Q5.
- [ ] Compute local selection in verified context using rank and coverage. Cap 1–10 per Solo/Duo/Group/Static independent; preserve protected content/unknown/locks even above cap. No global budget trimming in V2.
- [ ] Verify all directly affected legacy spares and fallback dependency against final kept peer(s), same coverage/context; no dangling, chain or cross-context replacement. Store bounded proof including legacy signatures. Never classify a quality reject as duplicate to meet ratio.
- [ ] Publish only after cancellation check, new SHOOT_CONTEXT_REDUNDANT reason; core remains single final disposition. Reconcile manual/structural changes and Undo via stored proof; suspend/restore without inference; explicit refilter only.
- [ ] U08 accepted Export: map new reason to consistent tag membership/alias and detail. Verify base counts vs mask counts, exact frozen IDs, stale/revision/RAW+JPG safeguards; no change to transfer engine. Existing UI/Export code stays as baseline unless concrete integration mismatch.
- [ ] GREEN Q4/Q5 as mapped; static consumer inspection. Checkpoint.

### P8 — Performance and conditional model follow-up (D01–D08/E01–E07)
Files: approved adapters and diagnostics; conditional measurement/optimization files per 01/05 only. Q5 and optional Q6.
- [ ] Complete D01/D05/D06/D08 on new path; count unique pairs/attempts, identity and visual cache hits, boundary/protected reasons, stage wall times. Use evidence from 03; no inference benchmark.
- [ ] D02/D03/D04/D07 and PERF-01: instrument narrow missing measurements first; use actual owner-run evidence to decide GO/ADJUST/HOLD. No broad rewrite; avoid simultaneously changing model, thresholds and cache. Conditional model E05/E02 early gates remain active at P2/P3, other E gates per 05.
- [ ] If approved performance change has sufficient evidence, implement exact conditional map and optional Q6; otherwise HOLD with reason, not silent expansion. Model addition requires independent approval and actual runtime provenance. One checkpoint, no automatic extra build.

## G3 — VERIFY_LEAN (NOT_RUN)
- [ ] Execute only 06 exact nodes for changed contracts and AST/diff. Single scoped self-review: R01–R19, C01–C10, D/E roadmap, UI/Export protected, hard negatives. No fake count-based pass.
- [ ] Report CODE_COMPLETE/PARTIAL/BLOCKED, TARGETED_LOGIC_PASS/FAIL/NOT_TESTED. Commit only if separately authorized, stage exact owned paths, normal push on verified branch if approved. Freeze source.

## G4 — DEV_CANDIDATE (NOT_REQUESTED)
- [ ] If owner authorizes build, follow 03 and manifest; one new candidate using build.cmd and actual embedded repo/models resolver, pinned hashes, report/PE/SHA. Preserve root EXE and previous candidates. Build failure follows D014. No app launch by AI.

## G5 / P9 — OWNER RUN and acceptance (PENDING)
- [ ] Owner runs verified DEV with actual Gu, fresh/cache protocol, preferably -002 then -001 as needed. Compare H1/H2/H3 and cases only with correct source/settings provenance. Owner labels coverage/quality, static/printed, focus, true guest/action changes and cap exceptions. Verify accepted UI/Export with new reasons and mask, only owner copies files.
- [ ] AI reads exact linked logs/snapshots, reports measured outcome, stage timing and blockers. If >30% but no safe further selection, report truthfully; if output in range but lost content, FAIL quality. Decide conditional DE gate based on evidence; do not automatically widen scope. Owner can choose 1–N per context without changing 25–30% reference.

## G6 — DELIVERY / HANDOFF (NOT_REQUESTED)
- [ ] No portable handoff, source clone, model duplication, cleanup, root release or extra archive. Only explicitly authorized commit/push/build; checkpoint records actual evidence.
