# PROGRESS — OTIS v11.6 (per-photo table rescue)

- Branch: `v9/update`. Baseline HEAD `e4b55a1` (verified live 2026-12-07, clean tree).
- Build mode: DEV_CANDIDATE. No HANDOFF. Local commits only, no push.
- Owner auto-approval: 2026-12-07 16:44 +07 (option A), PD-01..PD-08 + EX-01/EX-02.

## Gates

- [x] G0 Preflight — contract + AGENTS read; baseline verified. DONE 2026-12-07.
- [x] G1 Impact + calibration — impact map verified; CAL-1..CAL-5 done (see 00-README.md). DONE 2026-12-07.
- [x] G2 Implementation: DONE 2026-12-07 — `culling/table_coverage.py` (per-photo rescue, `_edge_stable`, group-edge pass, `_compensated`/`_defect_counts` removed as provably unused); `core.policy_disposition` wrapper extended for the group marker; `tests/test_table_coverage_logic.py` extended. Commit `7f779f2`. `decision_policy.py` untouched.
- [x] G3 Lean verification: DONE 2026-12-07 — py_compile exit 0 (via pytest import); `git diff --check` exit 0 (one line-ending correction: HEAD files are LF-only, the first edit pass wrongly wrote CRLF; fixed, diff now 112+/83-); pytest `tests/test_table_coverage_logic.py` + `tests/test_core.py`: 22 passed (after two test-assertion fixes: unmarked records carry no `final_action` key — assertions now use `policy_disposition` directly; no production code change).
- [x] G4 Build: DONE 2026-12-07 — candidate `dist/dev-candidate-3a338aabc849-16747-16013`, build-report PACKAGE_CONTENTS_VERIFIED, SHARED_CHECKOUT (`../../models`), source commit `3a338aa` (code identical to `7f779f2` + docs), EXE 170,309,954 bytes sha256 `86a6a690ab1430ca1d5b279c0a934f2c16517a02242dcfba9eebc6e54c7d54a4`, no models beside EXE, native_gui_smoke NOT_RUN (owner GUI).
- [ ] G5 Owner acceptance + effectiveness: IN PROGRESS — fresh 576 run launched 2026-12-07 ~17:01 +07 (PID 17884, run dir `run576-v116`, driver = real MainWindow path, RAW mode, 576 ARW); history/checkpoints backed up first to `backup-20261207-v116` (0.65 GB: sessions-v3.db 273 MB + analysis-checkpoints.db 374 MB). Expected diff vs run `[private-id]`: exactly the 10 flips of PD-06 (KEEP 419 / REJECT 146 / REVIEW 11). Owner GUI acceptance pending.
- [ ] G6 Delivery — local commits only. NOT_RUN.

## Receipts

- (G1) CAL-1 geometry distances; CAL-2 vector coverage 0/26 table photos; CAL-3 interleave none; CAL-4 stability deltas; CAL-5 rescue cost +7 REVIEWs. Scripts in `%USERPROFILE%\Desktop\mcp-workspace\` (`calib116_tmp.py`, `vec_cov_tmp.py`, `interleave_tmp.py`, `count_rescue_tmp.py`); outputs in chat 2026-12-07.
- (G2/G3) Implementation commit `7f779f2`; pytest 22 passed (portable Python 3.12.10 + .venv-build site-packages).
- (G4) DEV candidate `dev-candidate-3a338aabc849-16747-16013` verified (see gate line).
- (G5) Fresh 576 run launched 2026-12-07 ~17:01 +07, PID 17884, run dir `run576-v116`; backup `backup-20261207-v116` (0.65 GB).

## G5 - Fresh 576 evaluation run (receipt, 2026-12-07 ~17:49 +07)

- Run: [private-id], PASS, 576/576, 2658.7s (~44.3 min, ~4.6 s/photo), fresh measurement (history backed up to backup-20261207-v116, then reset).
- Catalog: KEEP 418 / REJECT 146 / REVIEW 12. Payload recount matches catalog.
- Baseline: [private-id] (v11.5), KEEP 418 / REJECT 156 / REVIEW 2.
- Flips: exactly 10, all patch-caused, 0 non-patch flips, 0 new rejects.
  - 8x TABLE_COVERAGE_REVIEW: sample_204 (BLUR), sample_233/sample_235/sample_236/sample_203/sample_202 (EYES_CLOSED), sample_234 (BLUR), sample_205 (EDGE_INTRUDER).
  - 2x GROUP_EDGE_REVIEW: sample_237, sample_238 (EDGE_INTRUDER, >=3 faces).
- Deviation vs acceptance target (9/10 exact): sample_205 went to REVIEW, not KEEP. Mechanism verified: its edge face face-10 (CONFIRMED, box [0.90, 0.64, 0.096, 0.177], 153px) has validity UNKNOWN, so face_geometry() drops it, _edge_face_box() returns None, _edge_stable() abstains, SFace fallback abstains (0 vectors for table photos). Same data in the baseline run. Design gap: CAL-4 used unfiltered face_regions boxes; the code filters VALID. Safe outcome (REVIEW). Fix direction for a future patch (NOT implemented, needs owner approval): resolve the edge-face box from edge_regions directly or relax the validity filter for this check only.
- Guards hold: sample_228 reject (BLUR+SAME_MOMENT), sample_232 reject (2 faces), sample_227/sample_229 still review.
- Markers: table_coverage 28 (member 18, rescued 10, guest_edge 0); group_edge_review 2. Baseline: 28 (member 26, rescued 2), group 0.
- Performance: fresh 2658.7s vs v11.5 fresh 2861.5s; reuse run 903.6s not comparable. Parallel pool (bd43134, OrderedAnalysisPool, up to 7 lanes) did NOT engage: driver calls start_analysis() with no args, so fresh=False and force_cold=False, failing the pool gate. Evidence: 0 V11_WORKER_RESULT marks in newest traces, no lane processes mid-run, serial ~4.6 s/photo pace. Machine: Xeon E5-2680 v4 14C/28T @ 2.40 GHz, 16 GB RAM, RX 580 4GB VRAM. No saved fresh 576 run at ~20 min exists; fastest saved is the 903.6s reuse run.
- Report: mcp-workspace/run576-v116/REPORT-576-V116.md
- G5 status: evaluation DONE; owner GUI acceptance still PENDING.
