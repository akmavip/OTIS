# Source impact map (round2)

PLAN_CONTRACT_ACK=v1.1. Per PLAN-round1 G1; updated per đợt before editing unlisted files.

| File/symbol | Action | Invariant |
|---|---|---|
| performance/perf_planner.py ThroughputWindows/CpuFeedback | EDIT đợt1 | C default identical decisions; D throughput observes only; CPU feedback unchanged thresholds |
| performance/analysis_pool.py OrderedAnalysisPool | EDIT đợt1 | order/cancel/worker lifecycle; experiment env internal, default C; telemetry bounded, no paths |
| workflows/stream_analysis.py | CONDITIONAL đợt1 | only if FRESH_POOL wiring needed (env read in pool avoids it) |
| diagnostics/timing.py | CONDITIONAL | only if JSONL corruption reproduced with cause |
| tests/unit/test_perf_lane_control.py | NEW đợt1 | pure logic, hard negatives |
| culling/lean_pair_v10.py, keep_series.py, face_identity.py | EDIT đợt2 per plan | evidence/order/budget/identity rescue-only |
| keep_budget.py, lean_selector_v10.py, session_factory.py | CONDITIONAL đợt2 | coordinator only |
| perf_planner thread_plan/boost_layout, analysis_pool _serve | EDIT đợt3 per evidence | measurement unchanged |
| GUI/Gu/gallery/core/engine/analysis/models/data | READ_ONLY | no algorithm/threshold change |
