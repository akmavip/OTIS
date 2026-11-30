# OTIS CULLING — Mandatory agent instructions

Applies to **every AI coding agent, every new plan, every resume, and every build** in this repository. This file is an entrypoint, not a replacement for reading the actual rules.

## Mandatory preflight, in order

1. Read `docs/engineering-contract/00-START-HERE.md` in full, then `01-SOURCE-SAFETY.md`, `02-LEAN-QA-LOGS.md`, `03-BUILD-HANDOFF.md`, `06-DECISION-REGISTRY.md` and `07-REVIEW-GATES.md`. Read `04-PLAN-TEMPLATE.md` before creating/revising a plan. Read `05-V5-V9-AUDIT.md` when handling migration/build/process regressions.
2. Read the current plan master, its impact map/QA manifest and checkpoint. Inspect actual Git branch, HEAD, status and code paths; never assume the historical plan baseline is still current.
3. In the plan/checkpoint, record: `PLAN_CONTRACT_ACK=v1.1`, applicable D IDs, build mode (DEV_CANDIDATE / HANDOFF_PORTABLE / NO_BUILD), allowed files, regression risks, targeted checks, owner GUI/log acceptance and blockers.
4. If a plan or prompt conflicts with the shared contract, **do not silently follow the weaker rule**. Apply the stricter safe rule and report the conflict; only an explicit newer owner instruction can approve an exception. Missing contract/read receipt means PREFLIGHT_BLOCKED.
5. Follow the execution gates. Do not claim PASS based only on code edits or an old test receipt.

## Non-negotiable defaults

- The only source repo is `%USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING`. Do not clone, create a parallel handoff source/worktree, reset, stash, rebase, force-push, or overwrite owner files by default.
- One main agent; scoped changes; preserve source photos, old catalog, old cache and history. No algorithm/model/threshold/mode change outside the approved plan.
- Owner performs **100% GUI acceptance**. AI performs bounded static/focused non-Qt checks, then diagnoses owner's actual runs from logs/evidence. Do not run GUI/Qt automation, full suites, whole-album reruns or benchmarks by default.
- **DEV_CANDIDATE:** model files are shared from repository `models/`. Never copy a new `models/` directory beside a development EXE. Do not generate a separate handoff.
- **HANDOFF_PORTABLE:** only when owner explicitly requests a handoff; see formal definition in `03-BUILD-HANDOFF.md`. An ordinary request to build/test an EXE is NOT a handoff request.
- DEV packaging was fixed in `6b5f7b6`. `tools/package_windows.py` validates the embedded resolver, pinned shared hashes and absence of a local models directory; `build.cmd` uses a new DEV path only, never installs packages or replaces the root EXE. Recheck actual tools and block with BUILD_BLOCKED_CONTRACT if they regress. Do not automatically clean historical candidates. No new EXE was built by the process-hardening patch.
- Distinguish CODE / TARGETED_CHECKS / BUILD / GUI_OWNER / REAL_RUN_EFFECTIVENESS / PERFORMANCE_EVIDENCE. A check not run is NOT_TESTED, not PASS.
- Do not automatically create commits/push/hand-off archives unless consistent with the approved plan or user instruction. If permitted, stage only owned files and use normal pushes on the current approved branch.

Historical V5–V9 plans are references for their specific requirements. This contract overrides their old defaults for future or resumed work; it does not retroactively change their completed evidence.
