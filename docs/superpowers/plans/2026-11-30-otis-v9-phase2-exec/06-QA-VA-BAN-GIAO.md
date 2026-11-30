# 06 — LEAN QA and handoff (owner-approved limits)

> **SHARED_EXECUTION_CONTRACT_v1.1 (mandatory for NEW/RESUMED work):** Before using this historical plan/prompt, read repository AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01-SOURCE-SAFETY.md, 02-LEAN-QA-LOGS.md, 03-BUILD-HANDOFF.md, 06-DECISION-REGISTRY.md and 07-REVIEW-GATES.md (04 for new plans). Record PLAN_CONTRACT_ACK=v1.1 and applicable D IDs. Historical feature scope/evidence stays unchanged; current contract overrides automatic GUI/full-album QA, model copies and auto-handoff. DEV packager fixed in 6b5f7b6; recheck actual layout, block on regression.

This phase is implementation and build verification, NOT product effectiveness/accuracy acceptance. Do not run K4, T1, replay, real-image pilot, album analysis, threshold sweep, benchmark, GUI or Qt. Do not invoke the app/EXE for GUI smoke. User tests product output later.

## Allowed checks

- Preflight git status/log/upstream, source call graph and model asset integrity/license; verify paths only, not live AppData/album contents.
- One bounded focused non-Qt command per gate (batch related assertions). Prefer existing unit tests and one compact new unit module for deterministic fabricated record contracts. No actual album/image model inference; stubs/fake vectors/metadata are sufficient for algorithmic branch tests. No full suite or repeated historical test suites. Set PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 and -p no:cacheprovider; no Qt tests even indirectly. Use a finite timeout (e.g. 60–120 s). On timeout stop own test process, record it, inspect once and use a narrower non-Qt command only if appropriate. No hours-long loop.
- Validate schema, deterministic selection/caps, unknown abstention, closed-eye fallback, source protection, manual overrides, transaction/transfer final states, profile persistence; not measured real-world effectiveness. Do not rewrite expected results to force pass. If legacy fixture failure outside footprint, document NOT_VERIFIED with evidence; fix only attributable regression.
- AST/compile for changed Python files (avoid writing pycache into repo if using compile), git diff --check, one self-review against acceptance checklist. Verify GUI wiring by code review only; no Qt process.
- Build from committed clean source with existing pinned package_windows.py workflow. Preserve owner workspace and previous candidate; use dist/v9-phase2-candidate-<build_commit12>/ (or existing candidate naming convention if explicit). Verify exit code, file exists/size/hash, manifest, portable model resolution/license and required dependencies. No launch. Do not use build.cmd path that overwrites root EXE. Bounded retry only for diagnosed build failure; do not reinstall working dependencies.
- Each gate commits only its changes plus own checkpoint (initial plan docs can be included in first plan/implementation commit); ordinary push to origin/v9/update, no push other branch. If push blocked, continue safe local implementation and document status; do not force or alter remote history. No new repo/worktree.

## Gate completion matrix (deterministic code contracts only)

| Gate | Minimum acceptance |
|---|---|
| G0 | Scope, actual HEAD, paths, assets and packaging understood; conflicts/blockers logged |
| G1 | Validated defaults/editability/snapshot, time stream trust, model adapter error handling, separate cache keys |
| G2 | Selected roster and occlusion/background/static state, unknown abstains; old edge/eye fallback protected |
| G3 | Existing duplicate sets unchanged by selector, minor pose one rep, three independent caps, meaningful boundaries, no forced budget, kept replacement, source/technical/manual precedence |
| G4 | Profile save factory Less Review, history snapshot, transaction closure, refilter cached-only, final counters/transfer; UI diff limited to form and reason mappings |
| G5 | AST/diff and focused checks PASS or honest NOT_VERIFIED/BLOCKED; build receipt, artifact/hash, model asset and handoff |

## Handoff deliverables

- PROGRESS.md: actual gate statuses, commands/exit, commit IDs, modified files, disabled legacy branches and V9_PHASE2 comments, unresolved limitations. Avoid logging photos/crops/identity vectors.
- Candidate path + exact build source commit, EXE SHA256 and size, build-report.json, README.md/REPORT.md/MANUAL_REVIEW.md/SHA256SUMS.txt (reuse packaging convention); asset model/license manifest or explicit missing asset blocker.
- Concise checklist for owner: select OTIS mặc định -> Ít duyệt, enable personal Gu, confirm settings 5/3/1 30s/180s target 25–30%, select own album and judge output and GUI independently. No instructions to agent to perform owner acceptance.
- Final report: CODE_COMPLETE or BLOCKED; LOGIC_CHECKS_PASS/PARTIAL/NOT_VERIFIED; BUILD_PASS/FAIL; EFFECTIVENESS_NOT_TESTED; GUI_NOT_TESTED; READY_FOR_OWNER_TEST only if applicable. 25–30% is an unverified design goal, not PASS, and do not claim face identity/static-object accuracy or UI runtime verified.
