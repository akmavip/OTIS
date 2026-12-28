# 04 — Mandatory lean plan template (V6 discipline, V7 QA volume)

This is a **plan authoring checklist**, not an instruction to repeat old V6 test counts. Prefer a concise master plan with focused supporting appendices, a single checkpoint and no duplicate approval loops. Every new V-next/hotfix plan, including one-file patches, MUST link to this shared contract in its first lines and contain the fields below.

Xem [danh mục kế hoạch](../plans/README.md) để tra cứu hồ sơ hiện hành. Không tạo bản sao thứ hai của một kế hoạch.

## Files to create or reuse

- `docs/superpowers/plans/<date>-otis-<version>-<scope>/00-README.md`: one master; goal, scope, impact, gates, owners, decisions and resumability. A hotfix may keep impact/QA as sections of this master.
- `01-SOURCE-IMPACT-MAP.md`: only if multi-file/risky. Verified files, symbols, protected invariants, callers and conditional edits. No speculative symbols.
- `06-QA-VA-BAN-GIAO.md` (or `QA-MANIFEST.md` for short fixes): one source of truth for allowed commands, selectors, deadlines, retries, GUI owner tasks, build mode and log evidence. The filename "bàn giao" here **does not authorize an automatic HANDOFF_PORTABLE**.
- One progress/checkpoint file (e.g. `docs/VNEXT_EXECUTION_PROGRESS.md` or `PROGRESS.md`), never two competing sources of completion truth.
- Optional brief(s) only where interface/algorithm decision genuinely needs detail. No repeated copies of the same restrictions in every task. One small execution prompt links to master and mandatory contract.

## Required plan master structure

### Header (must be present before Task 1)

**Contract:** `docs/engineering-contract/00-START-HERE.md` v2.1 + 01,02,03,06,07,08,09,10; agent must read before work. Cite applicable D IDs from 06.
**Privacy and documentation:** D017 and D018. Identify sensitive inputs, approved aggregate output, affected SPEC and state updates. Do not include real identifiers in this template.
**D019–D032:** State affected layers and callers, current behavior witness, expected deltas, stored compatibility and rollback. Name exact checks for changed code, linked ADR if applicable, documentation type, deferred risk IDs and completion criteria. Mark unaffected areas with reasons.
**D033–D035:** Read [AI development](../architecture/AI-DEVELOPMENT.md). Answer its six questions in the existing impact map and QA manifest. Record the next permitted step and unverified assumptions in the checkpoint.
**Owner scope:** exact approved request and explicit out-of-scope.
**Baseline:** verified branch, HEAD, upstream and current status (historical hashes are references, never forced reset).
**Build mode:** one of `NO_BUILD` / `DEV_CANDIDATE` / `HANDOFF_PORTABLE` (portable only by owner's explicit request).
**GUI/real-run:** owner does GUI and runs the app for functional/performance observation. AI analyzes actual logs after run.
**QA:** named targeted non-Qt nodes only for changed logic; no Qt/native GUI/full suite/album/benchmark by default.
**Known blockers:** check actual current environment, tools and prior receipts. DEV packager fixed at fcc9c3a; actual new build remains unverified. Block if layout regresses.

### Gates / tasks

**G0 Preflight**
- [ ] Read `AGENTS.md` and contract 00/01/02/03/06/07/08/09/10 and AI development; read plan, impact map, QA manifest and checkpoint. Record `PLAN_CONTRACT_ACK=v2.1`, applicable D IDs, file list and build mode.
- [ ] Verify Git status/branch/HEAD, owner changes, model layout/resolution, data/cache and diagnostics paths. Resolve conflicting old rules by explicit stricter scope and record differences.

**G1 Impact/contract**
- [ ] Map each changed symbol and consumers; use 07 regression matrix, mark unaffected rows READ_ONLY/NOT_APPLICABLE, and preserve legacy/mode/cache/settings/decision/transfer protections. Add one or more observable acceptance facts and hard negatives; don't set a target percentage as a synthetic test result.

**G2 Implementation**
- [ ] Work only in approved scope, serial, one agent; note code bypass/legacy version; commit/checkpoint by meaningful group only when permitted, normal push only to approved branch.

**G3 Lean code verification**
- [ ] AST + diff, one minimal bounded non-Qt check per changed contract group; reuse existing receipts where valid. No GUI/Qt tests or benchmark; no repeated full test campaigns. UI remains owner pending.

- [ ] Apply [D030–D032](10-DELIVERY.md), compare before and after results, update [risks](../RISKS.md) without duplicating the register.
- [ ] Before an authorized commit, run the staged privacy check in 08 and review the diff, message and Git identity. Verify affected links and status.

**G4 Build (conditional)**
- [ ] If NO_BUILD, skip. If DEV_CANDIDATE, verify **no copied model sidecar** and resolved `repo/models`. If incompatible packager, `BUILD_BLOCKED_CONTRACT`. If HANDOFF_PORTABLE, follow explicit request and formal layout.

**G5 Owner acceptance / log diagnosis**
- [ ] Provide owner concise manual GUI checklist and run-capture instructions; do not auto-run GUI. When owner completes a run, read exact linked new run, logs and read-only data. Report observed results and performance vs goals with provenance, unresolved evidence and any targeted patch.

**G6 Handoff (conditional only)**
- [ ] Export *one* independent folder only after explicit handoff request. Otherwise no handoff. Keep source/checkpoint and prior builds.

## QA-manifest minimal fields

| Selector/evidence | Trigger | Time budget | Status | Why it is needed |
| --- | --- | --- | --- | --- |
| Changed Python AST + git diff --check | Each changed batch | bounded | NOT_RUN | Syntax/whitespace only |
| Exact non-Qt node(s) | Changed decision or persistence rule | bounded (usually 30–120s, justified) | NOT_RUN | One observable invariant |
| Owner GUI checklist | After suitable EXE available | OWNER | UI_PENDING_OWNER | Layout/action/UX |
| Owner real-run logs | Owner runs fresh/cached filter | OWNER | EFFECTIVENESS_NOT_TESTED | Real grouping/outputs |
| Owner performance logs | Owner runs actual workload | OWNER | PERFORMANCE_NOT_TESTED | Stage throughput/late slowdown |
| Dev build gate | Only when requested | bounded | NOT_REQUESTED | Model reuse and EXE integrity |

Keep the full command, receipt path, source/build hash and data identity privately outside Git. Commit only sanitized selectors, exit status, source revision and non-identifying conclusions. A mock/fabricated record proves deterministic logic only, not model accuracy or output on a real album.

## Hand-off to another AI session / minimal execution prompt

"Open the existing OTIS_CULLING repo. First read AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md, 07-REVIEW-GATES.md, 08-PRIVACY-GIT.md, 09-PYTHON.md, 10-DELIVERY.md and docs/architecture/AI-DEVELOPMENT.md; acknowledge contract v2.1 and applicable D IDs in the checkpoint. Then read PROJECT_BRIEF.md, CURRENT_STATE.md and the relevant SPEC. Follow the CURRENT approved plan master + QA manifest and resume its next unfinished gate. Do not revive legacy plans' automatic handoff, heavy Qt tests or model-sidecar copies. Only owner runs GUI/real album; inspect their run logs later. Do not perform HANDOFF_PORTABLE unless explicitly requested."
