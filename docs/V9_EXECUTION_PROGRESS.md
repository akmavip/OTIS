# OTIS V9 — Execution Progress (Phase 1: P1/P2/P3)

**Status:** READY_FOR_OWNER_UI_TEST / CODE_COMPLETE / DATA_CHECKS_PASS (targeted) / BUILD_PASS / UI_PENDING_OWNER.

- Ngày lập plan: 2026-11-30. Plan: `docs/superpowers/plans/2026-11-30-otis-v9-exec/00-README.md`.
- Source đang quan sát: `v8/update`, HEAD `2b44693`. Nhánh thực thi v9/update.
- Chỉ trong Phase 1: P1 zoom/crop scene, P2 nhiễu body-count, P3 chọn gọn xuyên set_id với cap2 khi Gu bật.
- Trace read-only có sẵn: `%USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\v8-three-pairs-trace-20261130`. Run ID `[private-id]`.
- Dữ liệu thật V8: 845 ảnh JPG, `407 Đạt / 377 Bỏ / 61 Duyệt`. Mốc 326/289 từ mô phỏng KHÔNG phải persisted output.

| Gate | Status | Evidence/Commit |
|---|---|---|
| G1 — P1 zoom/crop, sample_024–sample_029 | PASS (targeted replay) | 2238364; replay_g1.log; 12 passed |
| G2 — P2 body-count, sample_025–sample_030 | PASS (targeted replay) | 2e86273; replay_g2.log; 11 focused passed |
| G3 — P3 Gu cap2 xuyên set_id, sample_019–sample_022 | PASS (targeted replay) | 0c825d7; replay_g3-final.log; sample_027/37/38: 3→2 |
| G4 — QA non-Qt trọng điểm, build + bàn giao | QA PASS (focused); BUILD_PASS | 25 + 1 tests; G2 legacy fixture NOT_VERIFIED |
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

## Execution — G3
- Gu checkbox "Thu gọn cùng lượt chụp / Tối đa 2 ảnh/lượt" uses opt-in v9_recipe_version=1; existing Gu/snapshot absent marker OFF, cap fixed 2, variant v0. The marker gates P1/P2/P3 together. No default changes or migration of historical settings.
- Post-set selector after review quota: trusted <=8s, up to 8 forward neighbors, same scene and matched subjects, source fingerprint, canonical affine plus bilateral ROI/tile verification; measured wrist region independently verified for detector-only body motion. No joining through an intermediate frame. Largest verified clique first; quality winner and another comparable diverse frame. Preserve set_id; independent compact_shoot_id, COMPACT_SHOOT reason, replacement_asset_id/name. Manual Keep/Reject priority, manual >2 permitted; unknown promoted spare abstains instead of transitive inference.
- Actual V8 post-set replay (read-only source): sample_019/sample_038/sample_039 and sample_026/sample_022 retain original sets M-[private-id] and M-[private-id], one compact ID C-[private-id]; keep sample_019/sample_022, 2→2 (PASS, grouping not reduction).
- sample_021/sample_040/sample_041/sample_042: 4→4, all pair proofs false; real different poses/hand positions; NOT_ELIGIBLE, correct abstention, no forced cap.
- sample_020/sample_027/sample_023/sample_028: 4→3, verified complete-link subset sample_027/sample_023/sample_028 C-[private-id]: 3→2. sample_027 singleton becomes COMPACT_SHOOT reject, replacement sample_023; sample_023 and sample_028 kept, original M-[private-id]/M-[private-id] unchanged; sample_020 retained outside clique (no proof with 37/38). This is real subset replay with saved V8 records, not a fresh whole-album run.
- Tests: targeted combined non-Qt 25 passed (test_v9_phase1.py, test_burst_rule.py, test_v3_scene_duplicates.py, test_decision_profiles032.py, test_transfer_plan_preflight.py); additional direct copy-plan + filter-count test 1 passed. Initial G3 snapshot fixture used invalid source_mode="JPG"; corrected fixture to supported JPG_PLUS_RAW; no production thresholds changed. Old editorial fixture failure remains NOT_VERIFIED (G2).
- Evidence: OTIS_QA_V6/v9-phase1-20261130/replay_g3-final.log, g3-g4-final-tests.log, probe_g3.log, g3-contact.jpg, g3-geometry.log, wrist_probe.py. Source image and original AppData/DB read-only. No Qt/GUI/whole-album inference; owner verifies visual flow and full album output.

## G4 — Handoff
- Build source [private-id] on clean checkout pushed origin/v9/update. No product changes after build commit; subsequent handoff commit documentation only.
- First supervisor interrupted before receipt/EXE; bounded retry (same source and candidate path) succeeded, exit 0, duration 159.09s, cleanup COMPLETE.
- Candidate dist/v9-candidate-0c825d7151ff/OTIS_CULLING.exe, 169918953 bytes, SHA-256 aa360d66ace54e5718dbde47dad15860e841e84beda8444a8c5a2c78573686ed. AMD64 PE32+, 37 pins, 5 model assets, 4 native groups, V9 Python modules present. V8 candidate SHA-256 unchanged. No native GUI smoke/launch.
- Files: build-report.json, README.md, REPORT.md, MANUAL_REVIEW.md, SHA256SUMS.txt; verification JSON and receipt in %USERPROFILE%\Desktop\mcp-workspace\OTIS_QA_V6\v9-phase1-20261130.
- 26 focused non-Qt tests pass; 30 editorial assertions NOT_VERIFIED due baseline fixture validation failure; no full-album rerun. Owner UI pending.
