# OTIS V9 Patch 1 progress

Baseline 5934be7, clean v9/update, local/origin match. Plan: docs/superpowers/plans/2026-11-30-otis-v9-compact-cap-patch.md.

Status: READY_FOR_OWNER_UI_TEST / CODE_COMPLETE / TARGETED_DATA_PASS / BUILD_PASS / UI_PENDING_OWNER.

## G1 — code and targeted QA PASS
- RED: 3 intended new tests fail on V9 (cap1 ignored; setting not persisted).
- GREEN: 3 new tests pass. Final selected regression command: 29 passed in 3.92s, exit 0. AST 7 files and git diff --check pass.
- Optional top-level compact_shoot_cap stores 1; absent or 2 means 2. OFF retains selected cap for future enable; marker remains independent of cap.
- Persist per-episode cap; old metadata defaults to 2. Mixed/invalid episode caps abstain; manual choices retain priority. No P1/P2, set/scene/episode IDs or source thresholds changed.
- Real read-only V8 post-set replay (OFF/cap2/cap1): sample_019–sample_022 2/2/1 (sample_019 retained); sample_020/36/37/38 4/3/2 (sample_020 outside clique, sample_023 retained); sample_021/09/11/13 4/4/4 (not eligible). No set changes; new rejections have a valid retained replacement. Not a fresh album-wide run.
- Logs: OTIS_QA_V6/v9-cap-patch-20261130/red.log, green.log, qa.log, replay.log. No Qt automation or full inference; prior editorial fixture NOT_VERIFIED remains out of scope.

## G2 — build/handoff PASS
- Source commit 06e4cd8d89bda095d13376d1e7af53cd1f7f68c5, normal push, build from clean checkout.
- Candidate dist/v9-candidate-06e4cd8d89bd/OTIS_CULLING.exe, exit 0, 135.72s, 169920391 bytes, SHA-256 c377f1786d230149cb50116fdd8d14e1dec149fa9b236060d0a287555d5e0a24.
- AMD64 PE32+, manifest verified, required V9 Python modules present. Previous V8/V9 hashes unchanged.
- README, REPORT, MANUAL_REVIEW, SHA256SUMS and build-report delivered. UI_PENDING_OWNER; no PRODUCT_PASS.
