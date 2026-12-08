# PROGRESS - OTIS v11.7 (pool optimization)

- Branch: `v9/update`. Baseline HEAD `7a44fcc` (verified live 2026-12-07, clean tree).
- Build mode: DEV_CANDIDATE. No HANDOFF. Local commits only, no push.
- Owner approval: AUTO-APPROVED 2026-12-08 ~06:57 +07 - chu tu dong duyet toan bo PD-01..PD-09 + EX-01 (fresh 576, D005 exception) + EX-02 (backup-then-reset, D006 exception) vi optimize hieu nang khong anh huong tinh nang. Plan requested 2026-12-07 23:28 +07; baseline re-verified 2026-12-08 ~07:00 +07 (HEAD 7a44fcc, clean).

## Gates

- [x] G0 Preflight - contract + AGENTS read; baseline verified. DONE 2026-12-07.
- [x] G1 Impact - impact map verified against live source; G1-1..G1-5 in 00-README.md (wave barrier + 8-asset batches + first-lanes-first proven as the imbalance cause; ramp-up corrected to ~10-22s minor; tail split 96.2 + 150.7 (86.8 delivery + ~64 scenes) + 2.7; delivery selection proven global/atomic, final pass excluded by design). DONE 2026-12-07.
- [ ] G2 Implementation: DEFINITIONS_LOCKED 2026-12-08 - only files in the impact map; scene-reuse mechanism + hook shape + K=3 + buffer cap 24 + test name defined in 01-SOURCE-IMPACT-MAP.md (G2-1..G2-6) BEFORE coding; groups.py + engine.py moved CONDITIONAL -> EDIT (pass-through), perf_planner.py stays READ_ONLY. Code implementation in progress.
- [ ] G3 Lean verification: NOT_RUN - py_compile, `git diff --check`, new non-Qt pool + scene-streaming tests, related existing tests only if present.
- [ ] G4 Build: NOT_RUN - DEV_CANDIDATE per 03-BUILD-HANDOFF.
- [ ] G5 Owner acceptance + effectiveness: NOT_RUN - fresh 576 run per EX-01/EX-02 (0 flips vs [private-id], 418/146/12) + owner GUI checklist.
- [ ] G6 Delivery - local commits only. NOT_RUN.

## Receipts

- (G1) Trace analysis script `%USERPROFILE%\Desktop\mcp-workspace\g1g_tmp.py` output (wave distribution, per-lane first/last, PLAN marks trajectory, FINALIZE_START/END, DELIVERY_SELECTION_SUMMARY 86.8s); code reads `analysis_pool.py:175-221`, `perf_planner.py:16-23`, `scanner.py:82,218`, `stream_analysis.py:213,215-222,274-284`, `scenes.py:498-595`, `groups.py:145-174`, `lean_selector_v10.py:162-301`, `review_quota.py:161-196`. Outputs in chat 2026-12-07.
- (Plan) This plan directory, commit pending (see below).
- (Contract re-check 2026-12-08) AGENTS.md + contract 00/01/02/03/04/06/07 re-read; contract v1.1 confirmed current; D008+D014 added to applicable decisions; owner auto-approval recorded (PD-01..PD-09 + EX-01/EX-02); no other deviation found.
- (G2 definitions 2026-12-08) 01-SOURCE-IMPACT-MAP.md G2-1..G2-6 locked before code: scene-reuse via streamed_scenes + final-pass reconciliation; hook shape in stream_analysis.py (pool branch only); SceneStream API + closure rule (watermark max_time+10s, undated band/digest block, discard blocks); finalize_scene_members shared helper; K=3 hysteresis + SERIAL_MEMORY immediate pop; REORDER_CAP=24; V11_COORDINATOR_ASSET mark; test file tests/test_scene_streaming_logic.py confirmed. groups.py + engine.py CONDITIONAL -> EDIT (pass-through only); perf_planner.py stays READ_ONLY.
