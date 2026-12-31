"""Single-folder policy and result preparation. No UI or catalog writes."""
from dataclasses import replace
import json
import sqlite3
from threading import Lock

from ..otis_profiles import enable_raw_quality_revision


def prepare_settings(run_settings, preferences, *, configure, studio, fresh, resume_cached):
    """Apply the selected profile before computing learning and measurement settings."""
    run_settings = replace(run_settings, learn_preferences=preferences.learn_preferences,
                           destination_root=preferences.destination_root)
    run_settings = configure(run_settings)
    if fresh:
        run_settings = replace(run_settings, learn_preferences=False, studio_pitch_deg=None)
    run_settings = studio(run_settings)
    if not resume_cached:
        run_settings = enable_raw_quality_revision(run_settings)
        run_settings = replace(run_settings, use_gpu=preferences.use_gpu)
    return run_settings


def restore_choices(results, *, choice, lookup):
    """The caller supplies its scoped ledger and any live records for this run."""
    for item in results:
        existing = lookup(item.asset.asset_id)
        if not item.thumbnail_png and existing is not None:
            item.thumbnail_png = existing.thumbnail_png
        saved = choice(item)
        if saved is not None:
            item.decision.set_manual(saved, restored=(
                existing is None or existing.decision.override is not saved or existing.decision.restored_override
            ))
        if existing is not None and saved == existing.decision.override:
            item.decision.revision = max(item.decision.revision, existing.decision.revision)


def mark_fresh_results(results, fresh_token):
    if fresh_token:
        for item in results:
            item.quality_evidence["fresh_cache_token_v9"] = fresh_token


def finalize_results(results, run_settings):
    """Reconcile after manual choices and before the caller persists a run."""
    from ..culling.scenes import resolve_manual_choices
    from ..culling.merge_review import stage_review_plans

    locked = {r.asset.asset_id for r in results if r.decision.override is not None}
    updated, _ = stage_review_plans(results, [], locked, run_settings)
    if updated:
        by_id = {r.asset.asset_id: r for r in updated}
        results = [by_id.get(r.asset.asset_id, r) for r in results]
    resolve_manual_choices(results)
    if any(r.quality_evidence.get("delivery_v9", {}).get("selector_version") in (2, 3, 4) for r in results):
        from ..culling.delivery_context import reconcile_delivery
        reconcile_delivery(results)
    return results


# Shared by the direct AnalysisWorker and the opt-in FIFO. No waiting on Qt.
analysis_slot = Lock()


class TeardownError(RuntimeError):
    """A resource owner did not confirm closure."""


def probe_hardware(worker):
    from ..diagnostics import timing
    if worker.strategy and worker.strategy.auto:
        try:
            from ..performance.perf_probe import probe
            hardware=probe()
            timing.mark("V11_HARDWARE_PROBE",**hardware)
            if (worker.settings.use_gpu and not worker.cpu_fallback
                    and worker.checkpoint_path is not None and not worker._cancel_requested()):
                from ..performance.gpu_service import calibrate_once
                profile=calibrate_once(hardware,worker.checkpoint_path.parent/"perf-profile.json",
                                       cancel=worker._cancel_requested)
                timing.mark("V11_GPU_CALIBRATION", **profile, purpose="CALIBRATION_ONLY")
        except Exception as exc:
            timing.mark("V11_HARDWARE_PROBE_FAILED",reason=type(exc).__name__)


def measure_folder(worker, analyze, *, check_identity=None):
    """Single native lifecycle. The adapter owns only stream callbacks."""
    analyzer = None
    checkpoint = None
    raw_signature = None
    try:
        # The bounded child process owns native inference. Both parent and
        # child verify the model manifest before loading external weights.
        from ..face import default_model_paths
        from ..models.isolated_face import IsolatedFaceAnalyzer
        face_path, blink_path = default_model_paths()
        from ..models.manifest import verify_model_manifest
        def signature(path):
            authorization = verify_model_manifest(path) if path else None
            if authorization and authorization.approved:
                manifest = authorization.manifest
                return manifest.sha256 + ":" + manifest.preprocess_version
            return "unavailable:" + str(path or "")
        # Retry preserves valid per-photo evidence from the configured
        # providers. The fallback identity remains in each new observation.
        from ..models.pilot_assets import blink_signature, pilot_path, verified_pilot_file, REFERENCE_FILES
        locator = REFERENCE_FILES["yunet"][1] if verified_pilot_file(pilot_path("yunet"), "yunet") else None
        face_identity = signature(face_path)
        blink_identity = blink_signature(blink_path)
        provider_id = json.dumps((face_identity, blink_identity, locator))
        if worker.cpu_fallback:
            from ..models.bundled import bundled_face_model
            face_path, blink_path = bundled_face_model(), None
            if face_path is None:
                raise RuntimeError("CPU_FALLBACK_UNAVAILABLE: không có mô hình CPU đã xác minh")
        # The analysis worker owns the preflight phase and all native
        # resources. No discovery, checkpoint or image inference starts
        # until the required models have passed.
        from ..models.health import (worker_health_provider, blocking_problems, runtime_problems,
                                    check_model_health, identity_problems)
        provider = worker.model_health_provider or worker_health_provider
        worker.model_health = provider(worker.settings, cpu_fallback=worker.cpu_fallback,
                                     should_cancel=worker.should_cancel)
        from ..diagnostics import timing
        trace=timing.current_shoot_trace()
        if trace is not None:
            trace.model_health(worker.model_health)
        failures = blocking_problems(worker.model_health)
        if failures:
            raise RuntimeError("MODEL_HEALTH_BLOCKED:" + json.dumps(failures, ensure_ascii=False))
        if worker.should_cancel():
            return
        if check_identity is not None:
            check_identity(worker.model_health)
        if worker.checkpoint_path is not None:
            from ..storage.analysis_checkpoints import AnalysisCheckpointStore
            from ..storage.observation_cache import SAVED_MEASUREMENT_SIGNATURE, production_measurement_signature

            roots = worker.source_roots or (worker.folder, None)
            raw_signature = (
                production_measurement_signature(worker.model_health, face_identity=face_identity,
                                                 blink_identity=blink_identity)
                if worker.settings.workflow_version == 3 and not worker.cpu_fallback else None
            )
            checkpoint = AnalysisCheckpointStore(
                worker.checkpoint_path, *roots, worker.settings, provider_id,
                measurement_signature=raw_signature, defer_observations=raw_signature is not None)
        analyzer = IsolatedFaceAnalyzer(
            face_path, blink_path, worker.settings,
            # Its native child can still be measuring. Cooperatively pause
            # at the pipeline gates once that measurement has returned.
            should_cancel=worker._cancel_requested,
        )
        from ..diagnostics.parser_activity import ParserActivity
        activity = ParserActivity(worker.settings.use_gpu and not worker.cpu_fallback)
        worker.parser_activity = analyzer.parser_activity = activity
        try:
            results = analyze(analyzer, checkpoint)
        finally:
            timing.mark("PARSER_SUMMARY", **activity.snapshot())
        worker.runtime_model_problems = runtime_problems(results, worker.model_health)
        if worker.model_health and not worker.should_cancel():
            current = check_model_health(worker.settings, probe=False, cpu_fallback=worker.cpu_fallback)
            worker.runtime_model_problems.extend(identity_problems(worker.model_health, current))
            if check_identity is not None:
                check_identity(current)
            if raw_signature is not None:
                current_signature = production_measurement_signature(
                    current, face_identity=face_identity, blink_identity=blink_identity, require_probe=False,
                )
                if current_signature != raw_signature:
                    worker.runtime_model_problems.append({"reason": "RAW_MEASUREMENT_IDENTITY_CHANGED"})
        if worker.runtime_model_problems and not worker.should_cancel():
            if check_identity is not None and any(
                    p.get("reason") in {"RAW_MEASUREMENT_IDENTITY_CHANGED", "MODEL_IDENTITY_CHANGED"}
                    for p in worker.runtime_model_problems):
                raise RuntimeError("MODEL_HEALTH_BLOCKED")
            raise RuntimeError("MODEL_RUNTIME_FAILED:" + json.dumps(worker.runtime_model_problems[:20], ensure_ascii=False))
        if not worker.should_cancel():
            if raw_signature is not None:
                from copy import deepcopy

                try:
                    published = checkpoint.publish_observations(
                        should_cancel=worker._cancel_requested,
                    )
                    timing.mark("RAW_OBSERVATIONS_POSTFLIGHT", published=published)
                except sqlite3.Error as exc:
                    timing.mark("RAW_OBSERVATIONS_POSTFLIGHT", published=False, error=type(exc).__name__)
                    if check_identity is not None:
                        raise
                if worker.should_cancel():
                    return
                for result in results:
                    if result.status == "OK" and not result.asset.pair_conflict:
                        result.quality_evidence[SAVED_MEASUREMENT_SIGNATURE] = deepcopy(raw_signature)
            timing.mark("WORKER_RESULTS", photos=len(results))
            return results
    finally:
        try:
            try:
                if analyzer is not None:
                    analyzer.close()
            finally:
                try:
                    if checkpoint is not None:
                        checkpoint.close()
                finally:
                    if worker.settings.workflow_version >= 3:
                        from ..models.variant_landmarks import close_variant_worker
                        close_variant_worker()
        except Exception as exc:
            raise TeardownError("MODEL_CLOSE_FAILED:" + type(exc).__name__) from exc
