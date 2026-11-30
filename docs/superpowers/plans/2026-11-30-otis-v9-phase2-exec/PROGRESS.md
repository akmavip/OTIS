# V9 Phase 2 execution checkpoint

Status: G2_PARTIAL / CODE_IN_PROGRESS / G2_LOGIC_PASS / BUILD_NOT_STARTED / EFFECTIVENESS_NOT_TESTED / GUI_NOT_TESTED.

Baseline observed: v9/update e01f7c3, aligned tracking, clean before plan docs. Owner authorized plan only at creation. Do not execute until coding agent receives prompt.

| Gate | Status | Commit / evidence |
|---|---|---|
| G0 Preflight | PASS | Baseline e01f7c3; upstream and remote match; only new plan docs untracked; source and build paths inspected |
| G1 Settings/timeline/model/cache | PASS | G1 commit; 3 synthetic unittest checks + AST/import/diff; SFace initialization PASS |
| G2 Roster/occlusion/static roles | PARTIAL / NOT_VERIFIED | 2 fixture tests PASS; positive static/printed-role evidence unavailable; conservative abstention |
| G3 Two-stage delivery | PENDING | |
| G4 Integration/minimal GUI | PENDING | |
| G5 QA/build/handoff | PENDING | |

Update only this checkpoint per gate: code changes, rationale, targeted commands/exit, normal push result, disabled legacy callsites and blockers. No repeated plan rewrite or long activity narration. No album efficacy/GUI/performance tests. No product PASS without owner acceptance.

## G0 evidence
- Actual HEAD e01f7c3d669e33eb9bc1ba491d9fa0e0f8e87704; branch v9/update, upstream origin/v9/update, rev-list 0/0 and ls-remote same SHA. Only untracked authoritative plan folder. No other owner edit touched.
- Build Python 3.12.10 AMD64, OpenCV 5.1.0 with FaceRecognizerSF, existing .venv-build site-packages. tools/package_windows.py requires committed inputs and new dist path. No build.cmd, no GUI.
- Audited engine/streaming/reclassifier, scanner/EXIF/compat, profile/store/settings, scene and role evaluation, selector and core precedence, checkpoint/session serialization, model lookup and package archive. Preserve legacy raw schema, group vectors, P1/P2 and closed-eye rescue; separate identity data and final selection.
- Local SFace asset SHA256 [private-id] matches official OpenCV Zoo Git LFS pointer (38696353 bytes): https://raw.githubusercontent.com/opencv/opencv_zoo/main/models/face_recognition_sface/face_recognition_sface_[private-id].onnx ; model directory LICENSE and README publish Apache-2.0. Upstream training-data provenance clarification issue #313 remains open; do not claim independent training data clearance. Model runtime/alignment check in G1; retain license/provenance alongside model; do not push binary/private data.
- No album, cache, real AppData, Qt or effectiveness test used.
## G1 evidence
- Defaults only for new factory Less Review snapshot: 5/3/1, gap 30, span 180, target 25?30%, enabled. Dedicated factory-options persistence, validates ranges and order; old snapshots without version unchanged. GUI wiring deferred to G4.
- Capture clock from DateTimeOriginal/subseconds/offset and verified camera serial; RAW-only, missing serial and ambiguous order abstain. No mtime-derived timeline. Legacy captured_at and history identity preserved.
- Separate bounded face_identity_v9_v1 cache, SHA/model/preprocess/scope/face/ROI keys; source fingerprint rechecked before/after decode. No vectors in result/history or Git. SFace local official weight ignored by Git, pinned manifest/provenance/license committed. OpenCV model initialization PASS (no real-image inference). Independent training-data provenance NOT_VERIFIED.
- Bounded direct unittest G1Contracts: 3 PASS, exit 0. AST and git diff --check PASS. No real cache/AppData/album/Qt accessed. Adapter/selector integration follows G2/G3.
- Normal push to origin/v9/update required for this checkpoint; verify upstream after commit.

## G2 evidence
- G1 push confirmed 1e67c4f0aca025bdf42350ab2ba2e3c27156a095. Roster annotated from existing selected role/body/face context before quality warnings. Keep raw evidence and quality policy; unknown participant prevents roster match. Actual vs visible count separate. One-to-one mutual cosine >= .64 with margin .09, no named identity or transitive identity. Occlusion only with two complete matching anchors and independently similar missing-body region; new guest blocks bridge. Integrate context/identity run in G3.
- Static/printed roles NOT_VERIFIED: no independent positive print/statue evidence is available from current measured schema; do not infer from blur, stationary position or missing pose. Preserve existing quality rules rather than suppress real defects. Continue independent gates.
- G2Contracts direct unittest 2 PASS, exit 0; AST and git diff --check PASS. No image inference or efficacy test.
