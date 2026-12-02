# Source impact map
All unlisted paths READ_ONLY. Critical thresholds, grouping, selector, transfer, profiles, manual/history, models and root EXE frozen.
| Path/symbol | Scope | Protection / witness |
|---|---|---|
| sources/exif.py inspect_raw_capture; new sources/raw_header.py | A | bounded offsets, source untouched, original clock; invalid returns unknown; true upright sizes; no fake serial |
| engine.py _refresh_source_metadata, analyze_asset (only media, scheduling and trace), finalize_groups conditional provider | A/B/C/D | marker4 only for RAW change; same critical evaluation, final verify and checkpoint writer; metadata and frame separate |
| workflows/reclassify.py CachedReclassifier.reclassify | A | verified explicit missing metadata recovery only; old history untouched |
| analysis.py _decode_raw_preview/load_rgb; media/analysis_frame_v3.py FrameLease; models/face_detail.py _source/refine_face_detail; models/variant_landmarks.py _source_rgb/measure | B | baseline preview/sensor pixels unchanged; shared read-only sensor frame if compatible, orientation checks retained; trace decode/pre/post |
| workflows/adaptive_prefetch.py RunStrategy, media_dimensions, prepare_input, choose_worker_plan, OrderedPrefetch; workflows/stream_analysis.py analyze_stream; new performance/analysis_pool.py conditional | B/C | bounded bytes, no duplicate writes, family fingerprints, canonical order, cancellation, cached path fallback |
| performance/perf_probe.py, perf_verify.py, perf_profile.py, perf_planner.py, session_factory.py, gpu_service.py (proposed new) | C/D/E | adapter/provider proof, CPU fallback, no permanent OOM disable; no unchecked GPU decisions |
| face.py LocalFaceAnalyzer._ensure; models/embeddings.py EmbeddingAdapter, CandidateVerifier; models/face_parsing.py FaceParser; models/health.py _probe_model; models/isolated_face.py _serve_face | D | only session factory, actual identity and CPU-safe default; no model/threshold change |
| storage/observation_cache.py production_measurement_signature, models/face_identity.py cached_visual_pair, culling/lean_retrieval_v10.py cached accessor conditional | D/B | new measurement identity if pixels/provider change; do not mutate historical cache; no mixed vector identity |
| core.py CullingSettings; app.py AnalysisWorker.run/_run_analysis, start_analysis; desktop/general_settings.py Auto checkbox tooltip | C/D/E | runtime flag, user preference, no Gu change, CPU off path safe; no GUI action elsewhere |
| diagnostics/shoot_trace_v3.py RunTraceV3, timing.py | A-E | bounded actual stage/worker/resource provenance; no private paths/vectors; unique completed counts |
| requirements-windows-build.txt, build.cmd, tools/package_windows.py verify_build_inputs/inspect_archive, OTIS_CULLING.spec | D/G4 conditional | isolated approved GPU wheel, verified pinned dependency+DLL, CPU fallback and shared models; no root overwrite |
| tests/unit/test_v11_performance_raw.py; tools/v11_probe.py (if needed) | QA | isolated non-Qt, read-only source; no production DB writes |
| docs/superpowers/plans/2026-12-02-otis-v11-adaptive-performance-raw/* | plan | one checkpoint |
