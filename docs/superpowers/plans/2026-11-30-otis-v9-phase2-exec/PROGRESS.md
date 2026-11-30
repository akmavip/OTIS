# V9 Phase 2 execution checkpoint

Status: G5_BUILD_READY / CODE_PARTIAL / LOGIC_CHECKS_PARTIAL / G2_STATIC_NOT_VERIFIED / BUILD_PENDING / EFFECTIVENESS_NOT_TESTED / GUI_NOT_TESTED.

Baseline observed: v9/update e01f7c3, aligned tracking, clean before plan docs. Owner authorized plan only at creation. Do not execute until coding agent receives prompt.

| Gate | Status | Commit / evidence |
|---|---|---|
| G0 Preflight | PASS | Baseline e01f7c3; upstream and remote match; only new plan docs untracked; source and build paths inspected |
| G1 Settings/timeline/model/cache | PASS | G1 commit; 3 synthetic unittest checks + AST/import/diff; SFace initialization PASS |
| G2 Roster/occlusion/static roles | PARTIAL / NOT_VERIFIED | 2 fixture tests PASS; positive static/printed-role evidence unavailable; conservative abstention |
| G3 Two-stage delivery | PASS | 3 small deterministic contracts PASS; selector/legacy dispatcher/precedence |
| G4 Integration/minimal GUI | PASS (code/fixtures only) | 3 focused contracts; GUI code inspection only |
| G5 QA/build/handoff | BUILD_READY | 2 focused contracts, AST 32 Python files, pinned package inputs verified |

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

## G3 evidence
- G2 push confirmed b271b0838317b595a1cd271d5a054ea4f5be28e9. New delivery_context selector runs after scene/set and review policy on finalized runs only. Retain old compact_shoot code, guard dispatcher/old disposition V9_PHASE2; P1/P2 enabled independently. Separate roster/pose/context metadata, original set IDs/reasons untouched.
- Context: trusted streams and gap/span, max 64 observations per episode; all usable observations incl rejected/review boundaries. Independent SFace roster, existing DINO/color/frame/pose, up to 6 ambiguous ORB preview checks per episode (no new full resolution read for geometry). Unknown/unsafe action/identity splits. Complete-link small pose groups, rank_group, 5/3/1 configurable caps; manual/fallback/source protections, optional budget extra only and never fill to minimum. Direct kept peer required including legacy duplicate spare dependencies, no chained replacement. Summary counts logical assets and achievable final rate; not a real-album outcome.
- G3Contracts direct unittest 3 PASS, exit 0; AST, imports, diff --check PASS. Synthetic scene/roster/guest boundary, unknown, manual, technical/merge priority, budget and direct replacement contracts. No image efficacy test. Actual action/framing diversity and thresholds NOT_VERIFIED; conservative abstention can exceed target. G4 must wire closure/UI and refilter.

## G4 evidence
- G3 push confirmed 018c6224aa93fa02ec5ed5567ba96bfdc7c275ca.
- Factory Less Review saves only its new options directly; other rules retain existing custom-save behavior. Optimistic settings revision check, history uses saved snapshot. Added only the existing Gu form fields and existing reason/compact-tag/peer mappings.
- CachedReclassifier clears derived metadata and uses readonly face cache with verified current source/model contexts; no SFace initialization/inference or cache writes. Missing/unverified evidence abstains. Existing legacy grouping evidence path preserved.
- Manual transaction closure indexes context + original set + replacement, stages peers and aggregate summary, suspends unsafe links (undo can restore unchanged direct proof), invalidates the full affected old context after role/scene/merge changes. Technical/manual/merge/RAW/source outcomes still resolved by core; transfer consumers not modified. No photo moves or deletes.
- Bounded G4Contracts: cache read-only and factory persistence PASS, history/manual/undo fixture initially lacked physical placeholder path and used invalid SourceMode; corrected fixture setup only (non-image bytes in isolated temporary dir, valid enum). Narrow history/manual/undo recheck PASS, exit 0. AST/import/diff --check PASS. No Qt, no real cache or AppData DB. GUI wiring, transfer integration, closed-eye rescue verified by source inspection only, not native/runtime acceptance.
- Original CRLF files edited by Python were normalized to LF; review substantive diff with --ignore-space-at-eol. No scope changes from line ending normalization.

## G5 code and build readiness
- G4 normal push confirmed e9f5b264e1aa27cd9c2c75f5f96f5d5d2bbf8f35.
- Two G5Contracts pass (independent 5/3/1 caps with stubbed verified relations; closed-eye fallback remains protected and hard fault prevents rescue), exit 0; all 32 changed Python files AST parse; git diff --check pass. Total 13 focused contracts across gates, no full suite.
- Source review: legacy compact path guarded by V9_PHASE2; P1/P2 and closed-eye/posed-closed rules retained. New context requires trustworthy temporal and identity/content evidence. Static printed role detection remains unverified/unimplemented beyond conservative UNKNOWN (G2 partial); no model accuracy claim. Production behavior, actual output and GUI NOT_TESTED.
- Build preflight PASS: 37 pinned dependencies, five bundled assets, 12 existing/pinned runtime files incl SFace license/manifest/provenance. New isolated candidate copies exactly those local runtime assets and pins checksums; packaged executable prefers its adjacent manifest-marked models folder. No extra model binaries committed or pushed. SFace published model Apache-2.0 verified; underlying training-data clearance NOT_VERIFIED. Build from next clean source commit; separate documentation receipt commit after verification.
