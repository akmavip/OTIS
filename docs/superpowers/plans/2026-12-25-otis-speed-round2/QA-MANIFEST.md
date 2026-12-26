# QA manifest (round2)

PLAN_CONTRACT_ACK=v1.1. Per PLAN-round1 G3/G5; targeted non-Qt only, no full suite.
Đợt1: AST+LF+git diff --check; test_raw_review boost/cpu/auto-boost selectors; test_v11_20 plan_lanes selector if planner touched; new test_perf_lane_control.
1A: 192 manifest, C, telemetry old->new->new->old, overhead <=1%, intermediate decisions unchanged.
1B: C1->D1->D2->C2 fresh 576 RAW boost on isolated; gates plan 4.6; diff 0/576 counts 172/152/239/13.
Đợt2/3/4: per plan 4.12/4.19/4.26 + JPG 1689 when shared JPG path touched.
