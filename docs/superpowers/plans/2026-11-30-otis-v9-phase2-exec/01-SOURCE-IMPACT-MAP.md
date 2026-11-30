# 01 — Source impact map / measurement and cache ruling

Baseline inspected: v9/update e01f7c3. All relative paths below are in src/otis_culling/ unless stated otherwise. The file list is an impact map, not authorization to edit every file. Add only essential helpers; use existing conventions. Record actual changed files per gate.

## 1. Measurement audit (retain / bypass)

| Source / evidence | Live consumers | Phase 2 decision |
|---|---|---|
| engine.py::analyze_asset, _rebuild_raw_classification; face.py, models/face_detail.py, face_observations.py, face_locator.py | Subject/eye/blur/detail, scene matching, raw cache, fallback | KEEP face/YuNet/refinement/BlinkCNN and measured raw fields. Don't alter thresholds or pose-closed logic. |
| models/variant_landmarks.py::measure_variants / VariantAnalyzer | pose/body linkage, hand regions, edge, burst/moments, UI and raw schema | KEEP pose + hands + wrist data; do not use minor wrist/hand changes as independent delivery entitlement. Don't skip hand inference without proving all consumers/schema; no separate optimization in this plan. |
| models/body_edge_mask.py, models/edge_evidence.py, models/face_parsing.py, selfie_multiclass.onnx | EDGE_INTRUDER, semantic occlusion | KEEP conditional mask/parser; do not promote background from blur or suppress intruder evidence. |
| media/quality_metrics.py, media/subject_quality.py, media/global_blur.py, media/motion_blur.py, media/exposure.py, pose_warning.py | Technical gates, rank, detail, cache projection | KEEP. Fix derived subject roles only where required. |
| models/embeddings.py::CandidateVerifier, pilot_assets.py; DINOv2 spatial/PCA; phash, color_signature | scene similarity and context, no-person objects | KEEP and reuse compatible vectors. DINO currently default, CLIP optional; no CLIP enablement by default. |
| culling/v9_source.py, geometric_match.py, pixel_identity.py | P1/P2, source/ROI verification | KEEP; use bounded ORB for ambiguous cases. No unrestricted global pair comparisons or lower thresholds. |
| culling/moments.py, variants.py, burst.py, static_pair.py, variant_policy.py | set_id, duplicate/variant reasons, detail | KEEP legacy grouping. In NEW delivery stage don't treat small pose/hand/smile/frame changes as automatic extra output. Don't globally edit variant tags/thresholds. |
| culling/compact_shoot.py::apply_compact_shoots, resolve_compact_choices | Old cap 1/2, detail, transaction | BYPASS on Phase 2; keep implementation intact and usable for old path. Comment at dispatcher. |
| culling/less_review.py::select_best_available, fallback_keep_allowed; scene_subjects.py::mark_posed_closed | Intentional closed eyes / V7 guarded rescue | KEEP semantics exactly. Never blanket exclude EYES_CLOSED in delivery selector if existing final policy permits it. |
| learning/, studio preferences, portrait_preference.py, portrait_rank.py | photographer ranking/preferences | KEEP and reuse existing quality/ranker; no training/new learning features. |

Decision: retain raw observations; bypass superseded delivery logic not the measurements. No benchmark or efficacy work to justify stripping additional analyses. If an implementation audit establishes a genuinely unused block, preserve old code, guard/comment at call site with V9_PHASE2 and record reasoning; do not delete logic. Required old schema fields stay complete. No commented-out broken source or fake placeholder measurements.

## 2. Core call paths and edit footprint

| Existing file/symbol | Planned change / guard |
|---|---|
| otis_profiles.py::factory_snapshot, ProfileStore.snapshot/save, snapshot_settings | Validate/store new factory+less_review overrides separately; default ON for fresh factory Less Review runs, no forced mode change on launch. Existing store protects factory and currently prompts custom save: allow only new option persistence via dedicated accessor. |
| domain/settings.py::validate_decision_policy | Enforce types/ranges, recipe gate/precedence, optional fields for historical reads. No new expensive migration. |
| sources/exif.py::inspect_jpeg, scanner.py, compat.py, core.py::PhotoAsset | Preserve current UTC/mtime semantics; add local capture evidence/timeline separately if necessary. Do not compare local clocks across distinct streams; avoid changing source IDs/RAW pairing. |
| engine.py::analyze_asset/finalize_groups, workflows/stream_analysis.py | Supply model/cache context on finalized runs, not provisional live updates. Avoid unnecessary decode/worker reload, preserve cancellation and failure modes. |
| models/installed.py, models/manifest.py, models/health.py, pilot_assets.py | Integrate optional/versioned SFace runtime path and identity if authorized; keep old model health for other modes. |
| storage/observation_cache.py, raw_observation.py | Audit only: raw schema V1 and production_measurement_signature pin legacy provider models. Do not insert SFace into this signature or drop hands/pose required fields. |
| storage/analysis_checkpoints.py::get_vector/put_vector | Existing group_vectors keyed source_sha+model and accepts 128/512/1536 floats; not a per-face roster store. Do not reuse without distinct namespace/shape/face ID; prefer small separate bounded identity cache/table. Transaction and source fingerprint checks. |
| models/scene_subjects.py::analyze_scene_subjects, assign_auto_roles, models/subject_context.py::select_context, models/subject_roles_v5.py::classify_subject_roles | Apply derived roster/role evidence before final quality evaluation; raw fields untouched. Recompute on manual roles and refilter. Reuse existing background/outsider/edge protections. |
| media/subject_quality.py::measure_subject_quality/measured_blur_faces, culling/decision_policy.py::evaluate | Correct selected participants, not blanket suppress background blur. Preserve hard defects, policy outcome, new snapshot metadata. |
| culling/groups.py::DuplicateService.apply_groups/build_groups | Finalized central dispatcher after legacy scene/set + policy/quota, invoke NEW delivery once; provisional never applies selection. build_groups(deepcopy) and direct scene refresh need parity/no partial contexts. |
| culling/scenes.py::apply_scenes, refresh_scene_variants, resolve_set, resolve_manual_choices, stage_related_choices, relation_label | Keep scene/set IDs and grouping contracts; reconcile affected context/pose/set closure in manual transaction; avoid partial-scene selector. Preserve old compact resolver when using old path. |
| culling/v9_source.py::enabled | Separate P1/P2 evidence gates from old P3 cap; enable P1/P2 on new recipe when applicable, not both selectors. |
| culling/ranker.py::rank_group, portrait_preference.py | Reuse quality and comparable metric units; add derived diversity in new helper; no global ranking retune. |
| core.py::policy_disposition/disposition | New final metadata with precedence technical/stale/source/merge/manual; preserve current closed-eye fallback. Ensure only authorized delivery rejection with valid replacement; no new file operation. |
| workflows/reclassify.py::CachedReclassifier.reclassify | Clear stale derived delivery metadata, rebuild from valid cache without inference, never retain stale source identity. Cap-only recompute using saved context/rank when available; full cached reclassify if needed. |
| app.py manual transactions (resolve_manual_choices and stage_related_choices callers), storage/session_catalog.py | Verify history reload/undo/redo/restore snapshots and transaction closure; amend only needed call sites. No live DB migration in QA. |
| desktop/subject_controls.py, culling/merge_review.py | Existing local refresh_scene_variants calls can update only part of a cross-scene context. Reconcile full affected context or safely invalidate/abstain. Never compact merge sources. |
| desktop/profile_editor.py::fill/draft/persist/reset/describe_diff/show_snapshot | ONLY existing Gu form controls and necessary save/snapshot glue; no new dialog, layout redesign, or gallery changes. |
| desktop/detail_decision.py, issue_presentation.py, review_filters.py | Existing reason/tag/peer mapping only; reuse COMPACT_SHOOT display category; no new visible layout/tags unless necessary to prevent false reasons/counts. |
| desktop/reclassification_worker.py, desktop/photo_actions.py, transfers/plan.py, transfers/preflight.py | Audit cancellation/final decision consumers. Edit only if bug in integration; preserve copy/move, paired source and permissions. |

## 3. New modules (suggested names, not mandatory)

- sources/capture_timeline.py: deterministic trusted sequence + local camera time.
- models/face_identity.py: SFace adapter, normalized evidence, validated alignment.
- storage/identity_cache.py: bounded fingerprint+model+preprocess+ROI namespace, separate from legacy group vectors. Local only; do not store in history/debug exports as biometrics.
- models/subject_roster.py and optionally models/static_subject.py: participants, missing/occluded/printed/background evidence and confidence.
- culling/shoot_context.py: chronological segmentation; contexts use ALL observations as boundaries.
- culling/pose_groups.py: verified small-variant classes (may combine with shoot_context).
- culling/delivery_selection.py: quality-first ranks/caps/budget/metadata/manual re-resolution; deterministic, pure where practical.

## 4. Model shipping / rollback

Current source models folder: YuNet, BlinkCNN, Pose/Hand, DINOv2+PCA, optional CLIP and parser. Face Landmarker bundle at assets/models/. Existing model_directory() resolves repo/models, dist repo or adjacent portable models. OTIS_CULLING.spec bundles face task+manifest only; don't assume all models embedded in exe. Inspect tools/package_windows.py and actual handoff layout before adding SFace. Verified local research candidate path OTIS_QA_V6/v9-full-original-prototype-20261130/face_recognition_sface_[private-id].onnx; prior SHA-256 [private-digest]. Verify file and distribution license/notice independently; pin asset, preprocessing and version, include in release artifact/models as appropriate. Do not push unapproved binaries or private evidence. No training, no other models, no cloud.

Do not overwrite root EXE, existing V9 candidate or owner cache. Preserve existing implementations, separate commits with ordinary pushes; owner may roll back source manually. No artificial backwards compatibility project. New schema must not corrupt existing DB/history or make old cached measurements unreadable; unsupported/new metadata should abstain rather than invent.
