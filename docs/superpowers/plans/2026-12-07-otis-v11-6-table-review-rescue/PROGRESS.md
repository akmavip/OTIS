# PROGRESS — OTIS v11.6 (per-photo table rescue)

- Branch: `v9/update`. Baseline HEAD `e4b55a1` (verified live 2026-12-07, clean tree).
- Build mode: DEV_CANDIDATE. No HANDOFF. Local commits only, no push.
- Owner auto-approval: 2026-12-07 16:44 +07 (option A), PD-01..PD-08 + EX-01/EX-02.

## Gates

- [x] G0 Preflight — contract + AGENTS read; baseline verified. DONE 2026-12-07.
- [x] G1 Impact + calibration — impact map verified; CAL-1..CAL-5 done (see 00-README.md). DONE 2026-12-07.
- [ ] G2 Implementation — only files in the impact map. NOT_RUN.
- [ ] G3 Lean verification — py_compile, diff --check, extended non-Qt tests, related existing tests. NOT_RUN.
- [ ] G4 Build — DEV_CANDIDATE, build-report readback. NOT_RUN.
- [ ] G5 Owner acceptance + effectiveness — owner GUI checklist; AI fresh 576 run + diff vs `[private-id]`. NOT_RUN.
- [ ] G6 Delivery — local commits only. NOT_RUN.

## Receipts

- (G1) CAL-1 geometry distances; CAL-2 vector coverage 0/26 table photos; CAL-3 interleave none; CAL-4 stability deltas; CAL-5 rescue cost +7 REVIEWs. Scripts in `%USERPROFILE%\Desktop\mcp-workspace\` (`calib116_tmp.py`, `vec_cov_tmp.py`, `interleave_tmp.py`, `count_rescue_tmp.py`); outputs in chat 2026-12-07.
