"""Cancellable evidence validation for the settings dialog's commit boundary."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import replace

from PySide6.QtCore import Qt, QThread, Signal, Slot

from ..sources.fingerprints import FingerprintCancelled
from ..storage.observation_cache import SAVED_MEASUREMENT_SIGNATURE
from ..workflows.cancel import CancelToken
from ..workflows.reclassification_evidence import build_reclassification_contexts
from ..workflows.reclassify import CachedReclassifier


def _snapshot_record(record):
    # Published measurement values are read-only. Copy their outer containers
    # here; CachedReclassifier owns its deep copy on the worker thread.
    return replace(
        record,
        asset=replace(record.asset),
        decision=replace(
            record.decision,
            issues=record.decision.issues.copy(),
            reason_codes=record.decision.reason_codes.copy(),
        ),
        face_regions=record.face_regions.copy(),
        diagnostics=record.diagnostics.copy(),
        source_fingerprints=record.source_fingerprints.copy(),
        face_evidence=record.face_evidence.copy(),
        quality_evidence=record.quality_evidence.copy(),
    )


class ReclassificationWorker(QThread):
    completed = Signal(object)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, records, *, settings=None, model_paths=None,
                 require_current_evidence=False, source_scope=None, identity_cache_path=None, parent=None):
        super().__init__(parent)
        self._records = tuple(_snapshot_record(record) for record in records)
        self.budget_preview = None
        self.refilter = False
        self.release_only = False
        self.preview_metrics = None
        self.preview_generation = None
        self.apply_request = None
        self._settings = deepcopy(settings)
        self._model_paths = tuple(model_paths) if model_paths is not None else None
        self._require_current_evidence = require_current_evidence
        self._source_scope = source_scope
        self._identity_cache_path = identity_cache_path
        self.cancel_token = CancelToken()
        self.contexts = None
        self.updated_records = None
        self.error = None
        self.evidence_unavailable = False
        self.finished.connect(self._publish_outcome, Qt.ConnectionType.QueuedConnection)

    def cancel(self):
        self.requestInterruption()

    def requestInterruption(self):
        # Keep cancellation after Qt resets its native flag on thread exit.
        self.cancel_token.cancel()
        super().requestInterruption()

    def is_cancelled(self):
        return self.cancel_token.is_cancelled() or self.isInterruptionRequested()

    def _verify_apply(self):
        """Validate a fast draft independently of its cached measurements."""
        from time import perf_counter
        from ..culling.preview_budget import evidence_stamp
        from ..workflows.verified_apply import claim_preview, finish_verification, unchanged_measurements
        from ..face import default_model_paths
        cache, proof, result = self.apply_request
        metrics = self.preview_metrics
        self.contexts = {}  # An unprovable hit requests the original full path.
        started = perf_counter()
        stamp = evidence_stamp(self._identity_cache_path)
        if not claim_preview(cache, proof, self._records, result, self._settings, self._source_scope,
                             self.preview_generation, stamp, self.is_cancelled, metrics):
            return
        face_path, blink_path = default_model_paths()
        self.contexts = build_reclassification_contexts(
            self._records, face_path=face_path, blink_path=blink_path,
            should_cancel=self.is_cancelled, source_proof=proof)
        if self.is_cancelled():
            return
        self._check_current_evidence()
        finish_verification(cache, proof, self._records, result, self.contexts, self._source_scope,
                            self, lambda: evidence_stamp(self._identity_cache_path))
        metrics.update(reason="verified_preview", hit=True,
                       retain_measurements=unchanged_measurements(self._records, result),
                       validation_ms=round((perf_counter() - started) * 1000, 2))
        self.updated_records = result

    def run(self):
        try:
            if self.is_cancelled():
                return
            if self._require_current_evidence and self._settings is not None:
                from ..sources.verification import MissingSourceEvidence, require_evidence_mode
                try:
                    require_evidence_mode(self._records, self._settings.verify_images)
                except MissingSourceEvidence:
                    self.evidence_unavailable = True
                    raise
            if self.apply_request is not None:
                self._verify_apply()
                return
            from time import perf_counter
            metrics = self.preview_metrics
            from ..culling.preview_budget import evidence_stamp
            stamp = evidence_stamp(self._identity_cache_path) if self.budget_preview else None
            if (metrics is not None and self.budget_preview is not None
                    and not self.refilter and not self.release_only):
                from ..workflows.verified_apply import remember_preview
                self.budget_preview.committed = self.budget_preview.draft = None
                if not self.budget_preview.quantity.matches(self._records):
                    self.budget_preview.unavailable = "thumbnail_changed"
                    self.budget_preview.binding = None
                if stamp is None or stamp != self.budget_preview.evidence_stamp:
                    if self.budget_preview.binding:
                        self.budget_preview.unavailable = "evidence_changed"
                    self.budget_preview.binding = None
                self.updated_records = self.budget_preview.try_fit(
                    self._records, self.preview_generation, self._settings,
                    self._source_scope, self, metrics)
                if self.updated_records is not None:
                    from ..workflows.reclassify import require_replay_evidence
                    require_replay_evidence(self.updated_records, self._settings, metrics)
                    remember_preview(self.budget_preview, self._settings, self.updated_records, self._source_scope)
                    self.contexts = {}
                    return
                if self.is_cancelled():
                    return
                cache = self.budget_preview
                self.contexts = cache.quantity_contexts(
                    self._records, self.preview_generation, self._settings,
                    self._source_scope, self, metrics)
                if self.contexts is None:
                    from ..culling.preview_budget import session_key
                    same_input = (cache.binding == (self.preview_generation, session_key(self._records))
                                  and metrics.get("reason") == "non_quantity_change")
                    cache.reset_stages(self._settings, same_input, metrics)
                cache.quantity.resume = self.contexts is not None
                cache.quantity.stats.clear()
                cache.scene_hit = False
                cache.scene_ms = 0
                cache.ranking_hit = False
                cache.vector_hits = cache.vector_misses = 0
                self.budget_preview.binding = None
                self.budget_preview.unavailable = "no_verified_baseline"
            started = perf_counter()
            if self.contexts is None:
                if self._model_paths is None:
                    from ..face import default_model_paths
                    face_path, blink_path = default_model_paths()
                else:
                    face_path, blink_path = self._model_paths
                hash_options = {"hash_metrics": metrics} if metrics is not None else {}
                if self.refilter:
                    hash_options["refilter"] = True
                self.contexts = build_reclassification_contexts(
                    self._records, face_path=face_path, blink_path=blink_path,
                    should_cancel=self.is_cancelled, **hash_options,
                )
                if metrics is not None:
                    elapsed = round((perf_counter() - started) * 1000, 2)
                    files = [fp for row in self._records for fp in row.source_fingerprints.values()]
                    strong = [fp for fp in files if fp.get("sha256")]
                    if len(strong) != len(files):
                        metrics.update(metadata_files=len(files)-len(strong), metadata_ms=elapsed)
                    metrics.update(source_sha_ms=elapsed if strong else 0, hash_files=len(strong),
                                   hash_bytes=sum(fp["size_bytes"] for fp in strong))
            if self._require_current_evidence and not self.is_cancelled():
                self._check_current_evidence()
            if ((self._source_scope is not None or self._require_current_evidence)
                    and not self.is_cancelled()
                    and (self.release_only or not (metrics and metrics.get("hit")))):
                scan = perf_counter()
                scope = self._source_scope
                if scope is None or not (scope.matches_all if self._require_current_evidence else scope.matches)(
                        self._records, cancel=self):
                    self.evidence_unavailable = True
                    raise ValueError("Ảnh nguồn hoặc tập tin đi kèm đã thay đổi hoặc không thể kiểm tra.")
                if metrics is not None:
                    metrics["scan_ms"] = round((perf_counter() - scan) * 1000, 2)
            if self._settings is not None and not self.is_cancelled():
                from ..culling.preview_budget import preview_scope
                if metrics is not None:
                    metrics["validation_ms"] = round((perf_counter() - started) * 1000, 2)
                if self.release_only or (self.refilter and self.budget_preview is not None):
                    from ..diagnostics.fit_preview import phase_times
                    computed = perf_counter()
                    if self.release_only:
                        from ..workflows.reserve_release import release_reserves
                        self.updated_records, released = release_reserves(self._records, self.is_cancelled)
                        metrics.update(path="release_reserves", released=released, hit=True,
                                       reason="budget_disabled", verify_images=self._settings.verify_images)
                    else:
                        self.updated_records = self.budget_preview.verified_refilter(
                            self._records, self._settings, self.preview_generation, stamp, self.contexts,
                            self._identity_cache_path, self.is_cancelled, metrics)
                    metrics["compute_ms"] = round((perf_counter() - computed) * 1000, 2)
                    if metrics["path"] not in ("fit", "release_reserves"):
                        phase_times(metrics, self.updated_records)
                    from ..workflows.reclassification_evidence import source_stat_matches_saved
                    for record in self._records:
                        if self.is_cancelled():
                            return
                        if not source_stat_matches_saved(record):
                            raise ValueError("Ảnh nguồn vừa thay đổi. Hãy kiểm tra và chọn Phân tích mới.")
                    if stamp != evidence_stamp(self._identity_cache_path):
                        raise ValueError("Dữ liệu phân tích đã thay đổi. Hãy lọc lại.")
                    return
                if self.budget_preview is not None:
                    from ..culling.preview_budget import quantity_settings
                    self.budget_preview.quantity_config = quantity_settings(self._settings)
                    self.updated_records = self.budget_preview.try_budget(
                        self._records, self._settings, self._identity_cache_path, self.is_cancelled, metrics)
                    if self.updated_records is None:
                        self.budget_preview.base = None
                if self.updated_records is None:
                    with preview_scope(self.budget_preview):
                        self.updated_records = CachedReclassifier(replay_metrics=metrics).reclassify(
                            self._records, self._settings, contexts=self.contexts, should_cancel=self.is_cancelled,
                            identity_cache_path=self._identity_cache_path
                        )
                if metrics is not None:
                    from ..diagnostics.fit_preview import phase_times
                    from ..workflows.reclassify import require_replay_evidence
                    require_replay_evidence(self.updated_records, self._settings, metrics)
                    phase_times(metrics, self.updated_records)
                    if self.budget_preview is not None:
                        cache.validated_contexts = self.contexts if cache.quantity_config else None
                        cache.evidence_stamp = stamp
                        cache.bind(self._records, self.preview_generation)
                        metrics.update(scene_hit=cache.scene_hit, scene_ms=cache.scene_ms,
                                       v10_ranking_hit=cache.ranking_hit, vector_entries_reused=cache.vector_hits,
                                       invalid_vectors=cache.vector_misses,
                                       quantity_ready=bool(cache.binding and cache.validated_contexts))
                        remember_preview(cache, self._settings, self.updated_records, self._source_scope)
                        metrics.update(cache.quantity.stats)
                        metrics.update(thumbnail_bytes=cache.quantity.bytes,
                                       recent_configs=len(cache.quantity.recent))
                        metrics["baseline_ready"] = bool(cache.binding and cache.base)
        except FingerprintCancelled:
            self.cancel_token.cancel()
        except Exception as exc:
            self.error = str(exc)
        finally:
            # Some Qt callers can invoke the base method directly.
            if self.isInterruptionRequested():
                self.cancel_token.cancel()
            self.apply_request = None
            self._records = ()
            self._settings = None

    def _check_current_evidence(self):
        for record in self._records:
            variant = record.quality_evidence.get("variant_observation", {})
            pose_was_measured = variant.get("status") == "MEASURED" or bool(variant.get("people"))
            unsigned_pose = (record.workflow_version == 3 and pose_was_measured
                             and SAVED_MEASUREMENT_SIGNATURE not in record.quality_evidence)
            context = self.contexts[record.asset.asset_id]
            if not context.source_valid:
                self.evidence_unavailable = True
                raise ValueError("Không thể xác minh ảnh nguồn hoặc tệp đi kèm. "
                                 "Kiểm tra quyền đọc và xem tệp có bị thay đổi không.")
            if (not context.matches(record) or unsigned_pose
                    or "METRICS_CACHE_STALE_REANALYZE" in record.diagnostics):
                self.evidence_unavailable = True
                raise ValueError("Dữ liệu phân tích không còn phù hợp. Hãy chọn Phân tích mới.")
        from ..models.health import blocking_problems, check_model_health, runtime_problems

        health = check_model_health(self._settings, probe=False)
        if blocking_problems(health) or runtime_problems(self._records, health):
            self.evidence_unavailable = True
            raise ValueError("Thiếu dữ liệu nhận diện. Hãy chọn Phân tích mới.")

    @Slot()
    def _publish_outcome(self):
        if self.is_cancelled():
            self.contexts = None
            self.updated_records = None
            self.error = None
            self.cancelled.emit()
        elif self.error is not None:
            self.failed.emit(self.error)
        elif self.contexts is not None:
            self.completed.emit(self.contexts)
