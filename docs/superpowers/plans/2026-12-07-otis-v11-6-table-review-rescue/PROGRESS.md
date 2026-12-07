# PROGRESS — OTIS v11.6 (per-photo table rescue)

- Branch: `v9/update`. Baseline HEAD `e4b55a1` (verified live 2026-12-07, clean tree).
- Build mode: DEV_CANDIDATE. No HANDOFF. Local commits only, no push.
- Owner auto-approval: 2026-12-07 16:44 +07 (option A), PD-01..PD-08 + EX-01/EX-02.

## Gates

- [x] G0 Preflight — contract + AGENTS read; baseline verified. DONE 2026-12-07.
- [x] G1 Impact + calibration — impact map verified; CAL-1..CAL-5 done (see 00-README.md). DONE 2026-12-07.
- [x] G2 Implementation: DONE 2026-12-07 — `culling/table_coverage.py` (per-photo rescue, `_edge_stable`, group-edge pass, `_compensated`/`_defect_counts` removed as provably unused); `core.policy_disposition` wrapper extended for the group marker; `tests/test_table_coverage_logic.py` extended. Commit `7f779f2`. `decision_policy.py` untouched.
- [x] G3 Lean verification: DONE 2026-12-07 — py_compile exit 0 (via pytest import); `git diff --check` exit 0 (one line-ending correction: HEAD files are LF-only, the first edit pass wrongly wrote CRLF; fixed, diff now 112+/83-); pytest `tests/test_table_coverage_logic.py` + `tests/test_core.py`: 22 passed (after two test-assertion fixes: unmarked records carry no `final_action` key — assertions now use `policy_disposition` directly; no production code change).
- [ ] G4 Build — DEV_CANDIDATE, build-report readback. NOT_RUN.
- [ ] G5 Owner acceptance + effectiveness — owner GUI checklist; AI fresh 576 run + diff vs `[private-id]`. NOT_RUN.
- [ ] G6 Delivery — local commits only. NOT_RUN.

## Receipts

- (G1) CAL-1 geometry distances; CAL-2 vector coverage 0/26 table photos; CAL-3 interleave none; CAL-4 stability deltas; CAL-5 rescue cost +7 REVIEWs. Scripts in `%USERPROFILE%\Desktop\mcp-workspace\` (`calib116_tmp.py`, `vec_cov_tmp.py`, `interleave_tmp.py`, `count_rescue_tmp.py`); outputs in chat 2026-12-07.
- (G2/G3) Implementation commit `7f779f2`; pytest 22 passed (portable Python 3.12.10 + .venv-build site-packages).
