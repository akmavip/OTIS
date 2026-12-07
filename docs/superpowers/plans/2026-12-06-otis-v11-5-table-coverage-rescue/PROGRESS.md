# PROGRESS — v11.5 table coverage rescue

PLAN_CONTRACT_ACK=v1.1 · Build mode: DEV_CANDIDATE · Baseline: `v9/update` @ `6ea72e8` (clean, verified 2026-12-06 23:36 +07)
Owner decisions PD-01..PD-09: APPROVED (auto-approval for this feature, owner message 2026-12-06 23:35 +07). Exceptions EX-01/EX-02 recorded in 00-README.

## Gates

- G0 Preflight: DONE — AGENTS.md + contract 00/04/06/07 read; live Git verified (branch v9/update, HEAD 6ea72e8, status clean); source paths for the impact map read live (core.policy_disposition, groups.apply_groups, decision_policy.evaluate tail, table_toast, face_identity.IdentityRun, reclassify).
- G1 Impact + calibration: DONE 2026-12-06 — detector calibrated on run `[private-id]` payloads (576 photos). Findings: standing groups separate cleanly (face-width ratio 1.15-1.31, center-y spread <= 0.15); banquet tables show ratio >= 1.39 and center-y spread >= 0.24. `table_toast._lined_up` is NOT a valid table exclusion (far-side table guests form a row: sample_224/sample_225/sample_226 are lined). Final constants (PD-02 amended): >= 6 faces, ratio >= 1.35, center-y spread >= 0.20, center-x spread >= 0.40. Detector passes 28/576; 21 low-ratio group photos excluded.
  - Clustering calibration (PD-03 amended): a plain 120 s run merges the whole banquet segment into one 25-photo cluster, so runs are recursively split at the largest internal gap while size > 6 or span > 180 s. Clusters of 1-2 photos are rescue-eligible on the same all-rejected + rescuable-only condition (a lone rejected table photo is a lost table). On the old run this yields rescues for sample_227 (EYES_CLOSED), sample_228 (BLUR), sample_229 (BLUR) and leaves covered clusters untouched. Known limitation: time-only clustering can under-rescue when distinct tables interleave inside one time run; identity bridging (PD-04) merges but does not split in v1.
- G2 Implementation: DONE 2026-12-06 — new `culling/table_coverage.py`; `core.policy_disposition` wrapper over `_policy_disposition_base`; one hook at the end of `DuplicateService.apply_groups` (v3, non-provisional). decision_policy.py untouched.
- G3 Lean verification: DONE 2026-12-06 — py_compile exit 0 on all 3 changed source files; `git diff --check` exit 0; pytest `tests/test_table_coverage_logic.py` + `tests/test_core.py`: 16 passed (after one test-data fix: capture_clock requires seconds > 0, test helper now offsets to epoch-like values; no production code change was needed).
- G4 DEV build: DONE 2026-12-06 — candidate `dist/dev-candidate-52ee6880bebb-13152-27943`, build-report PACKAGE_CONTENTS_VERIFIED, SHARED_CHECKOUT, source commit 52ee6880bebb, EXE 170,310,318 bytes sha256 [private-digest], no models beside EXE, native_gui_smoke NOT_RUN (owner GUI).
- G5 Owner acceptance + fresh-run effectiveness: IN PROGRESS — fresh 576 run per EX-01/EX-02 (backup at mcp-workspace/backup-20261206-v115, DBs reset, real MainWindow path); owner GUI acceptance still pending after the run.
- G6 Delivery: local commits only; no push; no handoff.

## Receipts

- 2026-12-06 23:36 +07 — plan created at docs/superpowers/plans/2026-12-06-otis-v11-5-table-coverage-rescue/ (00-README, 01-SOURCE-IMPACT-MAP, QA-MANIFEST, PROGRESS).
- 2026-12-06 — G1 calibration scripts run against sessions-v3.db run [private-id] (read-only); detector/cluster constants fixed as above.
- 2026-12-06 — G3: py_compile 3/3 exit 0; git diff --check exit 0 (core.py +34 lines wrapper, groups.py +3 lines hook, no unrelated churn); pytest 16 passed in 0.56 s (portable Python 3.12.10 + .venv-build site-packages).

- 2026-12-06 23:53 +07 — G4 DEV build verified (see gate line); build launched detached after two earlier v11.4-style session-teardown lessons, completed normally.

- 2026-12-07 00:49 +07 — Fresh 576 run PASS: run [private-id], 576 snapshots, catalog KEEP 418 / REJECT 156 / REVIEW 2, elapsed 2861.5 s (fresh measurement; old reuse run was 903.6 s — not comparable). Before/after diff vs backup run [private-id]: exactly 2 patch-caused flips (sample_227 EYES_CLOSED reject -> review TABLE_COVERAGE_REVIEW; sample_229 BLUR reject -> review TABLE_COVERAGE_REVIEW), 28 table markers in 10 clusters, 0 new rejects, 0 out-of-scope changes from the patch. Two non-patch flips (sample_230/sample_231 representative swap) traced to a manual override (override=true) present only in the old history. Full report: mcp-workspace/run576-v115/REPORT-576.md. Owner then ordered three more fresh sets (845 + 844 + 1291 JPG) run sequentially with the same protocol and per-set comparison; G5 remains open until those finish and the owner GUI-accepts.

- 2026-12-07 07:25 +07 — Set 2 (844 JPG) fresh run PASS: run [private-id], 844 snapshots, KEEP 446 / REJECT 397 / REVIEW 1, elapsed 2085.0 s (~2.5 s/photo). Diff vs latest old run [private-id] (2026-12-02): exactly 1 patch-caused flip (asset [private-id]..., reject/BLUR -> review TABLE_COVERAGE_REVIEW, cluster tc-[private-id]), 26 table markers in 9 clusters, 0 new rejects. Two non-patch flips are a SAME_MOMENT representative re-pick (assets [private-id].../[private-id]...), same pattern as the 576 set. Report: mcp-workspace/run-set2-844/REPORT-SET2.md. Set 1 had no prior app run (REPORT-SET1.md, 0 flips). Set 3 (1291 JPG) launched immediately after set 2, baseline old run [private-id] (425/866).
