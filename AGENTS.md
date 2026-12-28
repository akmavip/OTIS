# OTIS CULLING — Mandatory agent instructions · v2.1

Applies to **every AI coding agent, every new plan, every resume, and every build** in this repository. This file is an entrypoint, not a replacement for reading the actual rules.

## Mandatory preflight, in order

1. Read `docs/engineering-contract/00-START-HERE.md` in full, then `01-SOURCE-SAFETY.md`, `02-LEAN-QA-LOGS.md`, `03-BUILD-HANDOFF.md`, `06-DECISION-REGISTRY.md`, `07-REVIEW-GATES.md`, `08-PRIVACY-GIT.md`, [09](docs/engineering-contract/09-PYTHON.md) and [10](docs/engineering-contract/10-DELIVERY.md). Read `04-PLAN-TEMPLATE.md` before creating/revising a plan. Read `05-V5-V9-AUDIT.md` when handling migration/build/process regressions.
2. Read [AI development](docs/architecture/AI-DEVELOPMENT.md) for D033–D035. Read [PROJECT_BRIEF](PROJECT_BRIEF.md), [CURRENT_STATE](CURRENT_STATE.md), the relevant [SPEC](docs/README.md), then the owner-approved plan master, impact map, QA manifest and checkpoint. If no plan is active, use the new request and 04 to define scope. Never resume a historical task on the strength of its old header. Inspect actual Git branch, HEAD, status and code paths; never assume the historical plan baseline is still current.
3. In the plan/checkpoint, record: `PLAN_CONTRACT_ACK=v2.1`, applicable D IDs, build mode (DEV_CANDIDATE / HANDOFF_PORTABLE / NO_BUILD), allowed files, regression risks, targeted checks, owner GUI/log acceptance and blockers.
4. If a plan or prompt conflicts with the shared contract, **do not silently follow the weaker rule**. Apply the stricter safe rule and report the conflict; only an explicit newer owner instruction can approve an exception. Missing contract/read receipt means PREFLIGHT_BLOCKED.
5. Follow the execution gates. Do not claim PASS based only on code edits or an old test receipt.
6. Before each authorized commit, run `python -B tools/check_staged_privacy.py` and `python -B tools/check_quality.py --staged`, inspect staged changes and check author, committer and message for private information. Keep real evidence outside Git. Follow [D017 and D018](docs/engineering-contract/08-PRIVACY-GIT.md) for privacy and documentation updates. This is an explicit check, not an installed hook.
7. Apply D019–D035 to new work. Read [CONTRIBUTING](CONTRIBUTING.md) for commands. Check changed Python with Ruff and targeted tests. Preserve old behavior, module paths and stored formats unless approved. Do not mass-format legacy files.
8. Record unrelated findings once in [docs/RISKS.md](docs/RISKS.md) with impact, evidence and the next decision. Do not fix them without scope. Complete the checks in 10 and identify any unverified areas before delivery.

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
