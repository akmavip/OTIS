# OTIS CULLING — Shared execution contract v2.1
Contract 2.1 adopted 2026-12-28. Application versions are independent. Original policy 2026-11-30. Owner policy. Baseline methodology: V6 Revision 4, with V5's safety gates and V7's lean targeted QA; NOT V5/V6's expensive test volume or automatic handoff.

## Purpose and authority

This is the **mandatory shared contract**, not a new feature plan. It applies when writing, reviewing, executing or resuming every V-next plan, hotfix, build and investigation. The specific approved feature plan defines WHAT may change; this contract defines HOW to change safely. Owner's newest explicit instruction prevails only for an explicitly approved exception; record any exception and impact.

Read order before any action: `AGENTS.md` -> this file -> `01-SOURCE-SAFETY.md` -> `02-LEAN-QA-LOGS.md` -> `03-BUILD-HANDOFF.md` -> `06-DECISION-REGISTRY.md` -> `07-REVIEW-GATES.md` -> [08-PRIVACY-GIT.md](08-PRIVACY-GIT.md) -> [09 · Python](09-PYTHON.md) -> [10 · Delivery](10-DELIVERY.md) -> [AI development](../architecture/AI-DEVELOPMENT.md) -> [PROJECT_BRIEF](../../PROJECT_BRIEF.md) -> [CURRENT_STATE](../../CURRENT_STATE.md) -> [relevant SPEC](../README.md) -> approved plan/checkpoint; add `04-PLAN-TEMPLATE.md` for planning. Consult `05-V5-V9-AUDIT.md` for historical drift. Read the relevant source before asserting a technical fact.

Historical acknowledgements remain valid for their original scope only. For a new or resumed task record a fresh v2.1 read receipt. If there is no active plan, define the new approved scope before implementation. D017 governs evidence in every gate. D018 governs documentation and branch alignment.

## Scope of version 2.1

D001–D018 remain binding. [D019–D032](06-DECISION-REGISTRY.md) cover Python, architecture, compatibility, documentation, quality checks and completion. D033–D035 require the six questions in the AI guide at G1, evidence at the consumer at G3 and a verified resume point. Use [the documentation map](../README.md) by reader need. Record deferred issues in [one register](../RISKS.md). Keep the exact history and approval boundaries of earlier plans. These rules do not initiate a product refactor, rebuild, installation or publication.

## Default decisions locked by owner

| Concern | Default |
| --- | --- |
| Source | One repo at `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING`; inspect current Git; same approved branch |
| Scope | Only approved features and documented symbol/caller impact; protect existing behavior and decisions |
| Agent | One primary coding agent; one final scoped self-review; no automatically spawned teams |
| GUI | 100% manual acceptance by owner; AI does not operate or automatically test native/Qt GUI |
| Functional QA | Static + targeted deterministic non-Qt checks for changed decision/data contracts only; no full suite |
| Performance QA | Owner runs the real app; AI reads genuine timing/stage/process evidence; no synthetic benchmark unless asked |
| Real data | Source images, owner's AppData, catalog, snapshots, cache and historical runs read-only for AI |
| Models | Shared checkout `models/` for all development candidates; model hashes and license verified, never duplicated |
| Builds | DEV_CANDIDATE is optional per plan; no portable package by default |
| Handoff | HANDOFF_PORTABLE only when owner explicitly says to hand off/package a deliverable |
| Privacy | Exact evidence stays local outside Git. Run the staged check and review metadata before committing. |
| Documentation | Check the changed behavior against the brief, SPEC and current state before delivery. |
| Delivery status | Separate CODE, TARGETED_CHECKS, BUILD, GUI_OWNER, REAL_RUN_EFFECTIVENESS, PERFORMANCE_EVIDENCE |

## Gates (must appear in every new plan)

Use 07-REVIEW-GATES as the shared review matrix, not as an instruction to run tests for all rows. Do not rerun unaffected QA.

**G0 PREFLIGHT:** Read all shared docs; verify branch/HEAD/upstream/working changes; inventory current model resolution and build workflow; identify source/cache/log pathways; record `PLAN_CONTRACT_ACK=v2.1` and applicable D IDs from 06. If absent or ambiguous, mark PREFLIGHT_BLOCKED. Do not silently proceed.

**G1 IMPACT:** Map exact changed symbols, consumers, defaults, legacy/history, cache, model, file transfers and UI. Record READ_ONLY/EDITABLE/CONDITIONAL; don't change unlisted locations without updating impact map and justification.

**G2 IMPLEMENT:** Implement sequentially, preserve owner changes. Maintain checkpoint/receipts. Avoid new feature work, tools/frameworks and model downloads without owner scope approval. Explicitly comment any bypassed old algorithm and leave legacy behavior available if required by plan.

**G3 VERIFY_LEAN:** Apply the checks in [10](10-DELIVERY.md) for changed scope. Run only gates from one QA manifest; static syntax/diff plus minimum changed-logic checks. Set GUI_PENDING_OWNER. Do not rerun tests for task done/resume/docs changes. Use results with real source/commit/footprint provenance.

**G4 BUILD:** If needed, declare build mode and pass `03-BUILD-HANDOFF.md`. Verify model lookup and EXE/hash/provenance. If existing tools violate shared models, stop at BUILD_BLOCKED_CONTRACT; no hidden sidecar copying.

**G5 OWNER RUN:** Owner opens app, tests GUI and filtering. AI investigates the exact new run with logs and snapshots using `02-LEAN-QA-LOGS.md`. Never manufacture observed outcome or performance.

**G6 HANDOFF (CONDITIONAL):** Only with explicit owner request, produce one self-contained folder per `03-BUILD-HANDOFF.md`. No automatic source clone/zip/extra model copy elsewhere.

## Stop or resume semantics

- One checkpoint per plan; after compaction/resume, read checkpoint+Git, use existing valid receipts, do not re-execute completed gates.
- Normal implementation problems are handled independently and in scope. New semantics, possible data loss, missing model/proof or conflicting owner changes => record BLOCKED for that gate and continue independent safe work.
- Distinguish NOT_RUN, NOT_VERIFIED, BLOCKED, PASS. Missing logs or `live_unlinked` do not establish whether an analysis truly ran.
- Complete AI development != product acceptance. Only owner can confirm GUI and real-world quality; logs can quantify observed output/latency, not prove aesthetic quality without references.
