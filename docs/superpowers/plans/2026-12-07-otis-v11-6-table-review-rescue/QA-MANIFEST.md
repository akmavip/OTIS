# QA Manifest — v11.6 per-photo table rescue

Per `docs/engineering-contract/02-LEAN-QA-LOGS.md` and `04-PLAN-TEMPLATE.md`. Targeted non-Qt checks only; no full suite, no Qt/GUI automation, no benchmark.

| Selector / evidence | Trigger | Budget | Status | Why |
| --- | --- | --- | --- | --- |
| G1 calibration CAL-1..CAL-5 over run `[private-id]` payloads + identity cache (geometry distances, vector coverage, interleave, stability boxes, rescue cost) | Before fixing design constants | one-off | DONE 2026-12-07 | PD-01/PD-02/PD-07 constants must rest on real data; geometry/identity verification proven impossible |
| `py_compile` on changed Python files | Each implementation batch | bounded | NOT_RUN | Syntax only |
| `git diff --check` | Each implementation batch | bounded | NOT_RUN | Whitespace/CRLF discipline (new lines LF) |
| `pytest tests/test_table_coverage_logic.py` (extended, non-Qt) | After implementation | <= 120 s | NOT_RUN | Per-photo rescue despite sibling keep; non-rescuable combo stays reject; stability guest confirms with >= 2 siblings / abstains with 1; group edge demotion fires at >= 3 faces / not at 2; no-marker transparency; override protection |
| `pytest` existing nodes for `table_toast` and `core` disposition (only if present) | After implementation | <= 180 s | NOT_RUN | Regression fence for the touched disposition path |
| DEV build (`build.cmd`, detached) + build-report readback | After G3 PASS | bounded | NOT_RUN | D002/D003: shared models, new candidate folder, hashes |
| Fresh 576 run via real MainWindow path (EX-01/EX-02) + before/after diff vs backup of run `[private-id]` | After G4 | owner-ordered run | NOT_RUN | Effectiveness evidence: exactly the 10 flips of PD-06, 0 others |
| Owner GUI checklist | After candidate + fresh run | OWNER | UI_PENDING_OWNER | See below |

## Owner GUI checklist (G5)

1. Open the DEV candidate; open the newest 576 history entry (the fresh run).
2. Confirm sample_204, sample_233, sample_235, sample_234, sample_236, sample_203, sample_202 appear under "Can duyet" (review) with reason `TABLE_COVERAGE_REVIEW`, and sample_237 + sample_238 with reason `GROUP_EDGE_REVIEW`.
3. Confirm sample_205 shows KEEP with reason `TABLE_COVERAGE_GUEST_EDGE`.
4. Confirm sample_228 stays rejected (BLUR + SAME_MOMENT) and sample_232 stays rejected (2 faces).
5. Spot-check non-table photos (portraits, couple, scenery): outcomes unchanged vs the previous run.
6. Optional: set `OTIS_CULLING_TIMING_LOG` and report any slowdown; AI reads the run's timing marks afterwards.

## Evidence recording

Every executed check records command, exit code and receipt location in PROGRESS.md. A check not run is NOT_RUN / NOT_VERIFIED, never PASS.
