# V9 Phase 2 execution checkpoint

Status: G0_PREFLIGHT_PASS / CODE_NOT_STARTED / LOGIC_TEST_NOT_RUN / BUILD_NOT_STARTED / EFFECTIVENESS_NOT_TESTED / GUI_NOT_TESTED.

Baseline observed: v9/update e01f7c3, aligned tracking, clean before plan docs. Owner authorized plan only at creation. Do not execute until coding agent receives prompt.

| Gate | Status | Commit / evidence |
|---|---|---|
| G0 Preflight | PASS | Baseline e01f7c3; upstream and remote match; only new plan docs untracked; source and build paths inspected |
| G1 Settings/timeline/model/cache | PENDING | |
| G2 Roster/occlusion/static roles | PENDING | |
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