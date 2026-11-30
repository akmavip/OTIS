# OTIS V9 — Execution Progress (Phase 1: P1/P2/P3)

**Status:** EXECUTING / G1_G2_CODE_DATA_PASS / BUILD_NOT_STARTED / UI_PENDING_OWNER.

- Ngày lập plan: 2026-11-30. Plan: `docs/superpowers/plans/2026-11-30-otis-v9-exec/00-README.md`.
- Source đang quan sát: `v8/update`, HEAD `2b44693`. Chưa tạo `v9/update`, chưa code, chưa commit/push/build.
- Chỉ trong Phase 1: P1 zoom/crop scene, P2 nhiễu body-count, P3 chọn gọn xuyên set_id với cap2 khi Gu bật.
- Trace read-only có sẵn: `%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\v8-three-pairs-trace-20261130`. Run ID `[private-id]`.
- Dữ liệu thật V8: 845 ảnh JPG, `407 Đạt / 377 Bỏ / 61 Duyệt`. Mốc 326/289 từ mô phỏng KHÔNG phải persisted output.

| Gate | Status | Evidence/Commit |
|---|---|---|
| G1 — P1 zoom/crop, sample_024–sample_029 | PASS (targeted replay) | G1 commit; replay_g1.log; 12 passed |
| G2 — P2 body-count, sample_025–sample_030 | PASS (targeted replay) | G2 commit; replay_g2.log; 11 focused passed |
| G3 — P3 Gu cap2 xuyên set_id, sample_019–sample_022 | PLANNED | — |
| G4 — QA non-Qt trọng điểm, build + bàn giao | PLANNED | — |
| Owner GUI | UI_PENDING_OWNER | Owner kiểm tra 100% sau khi build |

## Khi tiếp tục

1. Đọc plan master và Git/status, giữ nguyên mọi thay đổi owner.
2. Tạo/checkout `v9/update` ngay trong repo sau khi được owner cho thực thi; nếu branch đã có, kiểm tra tiến độ, không làm lại commit cũ.
3. Thực thi lần lượt G1 → G2 → G3 → G4; chỉ targeted tests, không Qt GUI/full suite/845-image repeated inference.
4. Mỗi nhóm cập nhật status, commit, push bình thường lên `origin/v9/update` khi code/data đạt.
5. Bàn giao candidate `dist/v9-candidate-<build_commit12>/`, commit/build hash, checklist, blockers; trạng thái kết thúc tối đa `READY_FOR_OWNER_UI_TEST` trước owner GUI.

**Không ghi PASS hoặc PRODUCT_PASS nếu chưa thực thi/kiểm chứng.**

## Execution — G1
- Baseline local/origin V8 both 2b446934580b4a0f811852286a5602f8b51dea08; created v9/update in place, preserved owner untracked plan/checkpoint.
- Ruling: one opt-in v9_recipe_version=1 marker enables P1/P2/P3 (variant v0 only); absent/off retains V8. Gu persistence/UI in G3. No new worktree or full suite as owner explicitly forbids.
- Ruling: broken .venv-build launcher references missing Python312; use existing pinned 3.12.10 build/eta-python interpreter and existing .venv-build site-packages (no dependency installation).
- P1: bounded nearest six AMBIGUOUS neighbors, max 5s, no global DINO/hash threshold change. Original fingerprint + ORB affine, overlap, bidirectional face/body region pixels and actual body-associated face correspondence; portrait detection alone cannot prove live subjects.
- Targeted RED observed on zoom opt-in; GREEN 12 passed (test_v9_phase1.py, test_burst_rule.py, test_v3_scene_duplicates.py; plugin auto-load disabled).
- Source proof direct replay sample_024/sample_029 true both orders. Pair-only pipeline OFF distinct scene, ON shared scene S-[private-id]; existing moment logic produces shared set (not forced by P1). Four real negative pairs false in both directions: sample_031/sample_032, sample_033/sample_034, sample_034/sample_035, sample_036/sample_037. Real negatives are outside short time window; synthetic same-background changed-subject and stale source also abstain.
- Evidence stored under OTIS_QA_V6/v9-phase1-20261130 (probe.log, replay_g1.log, g1-tests.log). Pair-only IDs differ from full session IDs. Full album not rerun.

## Execution — G2
- Added opt-in body-count recovery on the existing burst count-mismatch branch only. Requires same scene, trusted gap <=2s and configured burst gap, close hash/color, fingerprint, bidirectional source affine, tiles, one-to-one face matching, body/hand and suspect-edge ROI proof. Confirmed/unknown edge, stale/companion/merge, manual override, new people/action abstain. No thresholds changed globally.
- Real JPG sample_025/sample_030: 7 faces each, raw bodies 2/4, selected 2/3, 1.352s; source agreement .9798/.9332, near-unit affine; proof true both orders. OFF: two VARIANT/body keep; ON: shared M-[private-id], sample_025 representative keep, sample_030 spare reject by SAME_MOMENT, EDGE_INTRUDER SUSPECT evidence unchanged. Pair-only replay, not full album. DINO agreement is existing V8 trace, not newly inferred; runtime relies on same scene + close hash and independent original proof.
- RED reproduced; 11 focused tests in test_v9_phase1.py and test_burst_rule.py green (included in 13 passing combined). Broader planned editorial integration file: 30 fail at pre-existing invalid fixture burst_gap_s=0 vs baseline validation 1..4; git show 2b44693 confirms same fixture and validation, no threshold/fixture changes. 2 editorial tests passed. Mark remaining editorial assertions NOT_VERIFIED, not a V9 regression claim. Logs: g2-tests.log, replay_g2.log, probe_faces.log, probe_body.py.
