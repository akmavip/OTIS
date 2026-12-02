# V11 QA manifest (D005/D009 explicit bounded exception)
- Q1: tests/unit/test_v11_performance_raw.py exact nodes for TIFF parser, invalid offset/clock, dimensions, RAW lease reuse/fallback and planner; pinned Python; 120s each bounded combined changed group.
- Q2: read-only header scan actual 576 files; no full album inference. Confirm exact UTC/unique timestamps/dimensions, old source untouched.
- Q3: bounded provider probe, isolated overlay/cache; CPU/GPU actual providers, per-model shapes/equivalence/timing; fail safe when unavailable. No model download. RX580 result not proof for deployment GPU.
- Q4: owner-authorized subset up to 50 assets total selected RAW/JPG, same manifest fresh independent namespaces, baseline vs RAW-corrected CPU vs adaptive CPU/GPU; compare per-asset final disposition/critical reasons/representatives, wall clock, worker/peak memory. If time or runtime gate blocked mark NOT_TESTED, do not activate unverified decision-changing path. No full album/GUI/COPY.
- Q5: changed/new AST + git diff --check, frozen critical paths and allowlist, existing non-Qt targeted V10 media test if affected. No full suite.
- G4: build.cmd existing pinned environment, isolated approved DML alternative only if validated; bounded supervisor 1200s, inspect build report PE/hash/shared models/no sidecar, existing EXEs preserved.
- G5 OWNER: GUI, Auto off/on, real 576/844 fresh; then 64GB/12GB machine; actual provider/worker/resource and quality log diff. G6 no HANDOFF.
