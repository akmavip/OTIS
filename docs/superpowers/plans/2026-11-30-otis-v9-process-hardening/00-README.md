# V9 process hardening — shared contract v1.1

> Mandatory: read AGENTS.md and docs/engineering-contract/00-START-HERE.md, 01/02/03, 06/07 before new/resumed work; 04 for planning. Baseline read receipt: PLAN_CONTRACT_ACK=v1.0; this owner-approved patch establishes v1.1.

Owner scope: update shared policy after 6b5f7b6, preserve V5 decision registry/review gates with V6-style impact and V7-style lean QA; harden build entrypoints; commit/push the authorized documentation and process patch only.
Repo: %USERPROFILE%/Desktop/mcp-workspace/OTIS_CULLING, branch v9/update; baseline 6b5f7b6, upstream aligned; existing 16 tracked documentation edits and 7 untracked contract files from the preceding authorized task, no staged changes.
Applicable registry decisions: D001/D002/D003/D004/D005/D006/D008/D009/D010/D011/D013/D015/D016. Build mode: NO_BUILD. No handoff, no model migration, no GUI/album/benchmark, no app launch or cache writes. Existing binaries, models, decisions, code under src/, test suites and toolchain pins READ_ONLY.

## G0/G1 — impact and protection

| Editable path / symbol | Expected outcome | Protected invariant / witness |
|---|---|---|
| build.cmd | Unique new DEV candidate through current packager; pinned existing interpreter; check-only mode | Never deletes dist, overwrites root EXE, installs packages, or copies models; verify wrapper without build |
| run_source.cmd | Correct obsolete setup instruction only | Existing source launch semantics unchanged |
| tools/verify_v3_windows_release.py::main | Explicit opt-in for historical full QA, blocked by default | No accidental full pytest, album, Qt, native smoke; no runtime app changes |
| AGENTS.md, engineering-contract 00–07, README, SPEC 01/05, historical entrypoint notices, shared-model plan/progress | Consistent current policy, migration evidence and historical boundaries | Preserve original completed evidence; link V5 rules; no stale build blocker |
| tools/package_windows.py, installed.py, OTIS_CULLING.spec, other historical smoke/release tools | READ_ONLY, audit actual callers | Existing DEV layout enforcement remains intact |

## G2–G6

- [x] G2: update docs and entrypoints in scope; no changes to model/code/old candidate paths.
- [x] G3: AST changed Python, git diff --check, read-only wrapper --help/--check, legacy QA invocation without opt-in returns before side effects; confirm file scope and no new build folder. One final self-review; no pytest suite.
- [x] G4: NO_BUILD; current packager source fixed, next actual build still untested.
- [x] G5: GUI_PENDING_OWNER / EFFECTIVENESS_NOT_TESTED / PERFORMANCE_NOT_TESTED; no new candidate.
- [ ] G6: no portable handoff; stage exact authorized paths, commit and normal push origin/v9/update; verify remote HEAD.

Checkpoint: PROGRESS.md. Failure: preserve receipts; stop only dependent gate, do not widen scope or run a build to prove a wrapper.
