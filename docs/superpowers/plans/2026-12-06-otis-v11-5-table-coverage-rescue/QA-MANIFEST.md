# QA Manifest — v11.5 table coverage rescue

Per `docs/engineering-contract/02-LEAN-QA-LOGS.md` and `04-PLAN-TEMPLATE.md`. Targeted non-Qt checks only; no full suite, no Qt/GUI automation, no benchmark.

| Selector / evidence | Trigger | Budget | Status | Why |
| --- | --- | --- | --- | --- |
| G1 calibration script over run `[private-id]` payloads (detector precision on known table sequences + hard negatives) | Before fixing detector constants | one-off, <= 120 s | NOT_RUN | PD-02 constants must separate table vs standing-group geometry on real data |
| `py_compile` on changed Python files | Each implementation batch | bounded | NOT_RUN | Syntax only |
| `git diff --check` | Each implementation batch | bounded | NOT_RUN | Whitespace/CRLF discipline (new lines LF) |
| `pytest tests/test_table_coverage_logic.py` (new, non-Qt) | After implementation | <= 120 s | NOT_RUN | Detector/cluster/rescue/wrapper invariants incl. no-marker transparency and override protection |
| `pytest` existing nodes for `table_toast` and `core` disposition (only if present) | After implementation | <= 180 s | NOT_RUN | Regression fence for the touched disposition path |
| DEV build (`build.cmd`, detached) + build-report readback | After G3 PASS | bounded | NOT_RUN | D002/D003: shared models, new candidate folder, hashes |
| Fresh 576 run via real MainWindow path (EX-01/EX-02) + before/after diff vs backup of run `[private-id]` | After G4 | owner-ordered run | NOT_RUN | Effectiveness evidence: flips listed per photo with mechanism (PD-09) |
| Owner GUI checklist | After candidate + fresh run | OWNER | UI_PENDING_OWNER | See below |

## Owner GUI checklist (G5)

1. Open the DEV candidate; open the newest 576 history entry (the fresh run).
2. Confirm photos marked with reason `TABLE_COVERAGE_REVIEW` appear under "Can duyet" (review), one per rescued table cluster, and read as the least-defective variant of their table sequence.
3. Confirm a table photo previously rejected only for a guest at the frame edge now shows KEEP with reason `TABLE_COVERAGE_GUEST_EDGE` (if any such case exists in the set).
4. Spot-check 2-3 table sequences (e.g. the sample_202-sample_203 range): no table cluster is left with zero keep/review photos.
5. Spot-check non-table photos (portraits, couple, scenery): outcomes unchanged vs the previous run.
6. Optional: set `OTIS_CULLING_TIMING_LOG` and report any slowdown; AI reads the run's timing marks afterwards.

## Evidence recording

Every executed check records command, exit code and receipt location in PROGRESS.md. A check not run is NOT_RUN / NOT_VERIFIED, never PASS.
