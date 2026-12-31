"""CM10: reclassify measured cached inputs without decoding or model reload."""
from __future__ import annotations

from ..sources.verification import member_key, pinned, saved_roots
from ..culling.evidence_copy import copy_records
from dataclasses import dataclass
from typing import Mapping, Sequence
from ..core import CullingSettings, update_face_check_issue
from ..engine import PhotoAnalysis, _make_thumbnail
from ..sources.fingerprints import FingerprintCancelled, capture_source_fingerprints
from ..culling.groups import DuplicateService
from ..media.global_blur import GlobalBlurObservation, classify_global_blur
from ..media.pose_warning import classify_tilt
from ..models.face_observations import classify_face_observations

@dataclass(frozen=True)
class EvidenceContext:
    """Expected identity from the current source/model configuration."""
    model_sha256: str | None = None
    preprocess_version: str | None = None
    source_fingerprints: dict | None = None
    source_valid: bool = True
    model_valid: bool = True
    measurement_valid: bool = True

    def model_matches(self, record: PhotoAnalysis) -> bool:
        evidence = record.face_evidence
        return self.model_valid and self.measurement_valid and (
            self.model_sha256 is None or self.model_sha256 == evidence.get("model_sha256")
        ) and (
            self.preprocess_version is None or self.preprocess_version == evidence.get("preprocess_version")
        )

    def source_matches(self, record: PhotoAnalysis) -> bool:
        return self.source_valid and (
            self.source_fingerprints is None or self.source_fingerprints == record.source_fingerprints
        )

    def matches(self, record: PhotoAnalysis) -> bool:
        return self.source_matches(record) and self.model_matches(record)


def replay_group_verifier(metrics):
    """Use the fresh pair order and short circuit, reading only signed vectors."""
    from math import isfinite
    from ..models.embeddings import CandidateVerifier

    class SavedVectors(CandidateVerifier):
        def _vector(self, rec, model):
            # CandidateVerifier checks the full model profile before requesting
            # vectors. Never infer, write a vector, or use a gallery thumbnail.
            values = rec.quality_evidence.get("group_embedding", {}).get(model.identity)
            size = 512 if model.kind == "clip" else 128
            if (not model.identity or not isinstance(values, (list, tuple)) or len(values) != size
                    or not all(isinstance(v, (int, float)) and isfinite(v) for v in values)):
                metrics["missing_group"] = metrics.get("missing_group", 0) + 1
                return None
            return values

    return SavedVectors.configured()


def require_replay_evidence(rows, settings, metrics):
    """Fail closed only for measurements the V10 replay actually needed."""
    policy = settings.decision_policy or {}
    if policy.get("delivery_selector_version") != 4:
        return
    if type(policy.get("raw_quality_version")) is not int or policy["raw_quality_version"] != 4:
        raise ValueError("Phiên này thiếu dữ liệu. Hãy chọn Phân tích mới.")
    if metrics.get("missing_v10"):
        raise ValueError(f"Thiếu dữ liệu so sánh bố cục của {metrics['missing_v10']} ảnh. "
                         "Kết quả chưa thay đổi. Hãy chọn Phân tích mới để tạo lại dữ liệu.")
    for key, label in (("missing_sface", "nhận diện SFace"),
                       ("missing_group", "đặc trưng gom nhóm")):
        if metrics.get(key):
            raise ValueError(f"Thiếu dữ liệu {label}. Hãy chọn Phân tích mới.")
    if any(r.quality_evidence.get("delivery_v9", {}).get("selector_version") == 4 for r in rows):
        from ..culling.lean_selector_v10 import reconcile_shoot_v10
        reconcile_shoot_v10(rows)
    for row in rows:
        if row.quality_evidence.get("delivery_v9", {}).get("suspended"):
            raise ValueError("Liên kết ảnh thay thế không còn hợp lệ. Hãy chọn Phân tích mới.")
        if "REFILTER_THUMBNAIL_EVIDENCE_UNAVAILABLE" in row.diagnostics:
            raise ValueError("Thiếu ảnh thu nhỏ đã xác minh. Hãy chọn Phân tích mới.")
        summary = row.quality_evidence.get("keep_budget_summary_v6", {})
        if summary.get("look_missing") or summary.get("layout_missing"):
            raise ValueError("Thiếu dữ liệu so sánh bố cục. Hãy chọn Phân tích mới.")


def _cached_thumbnails(service, missing, should_cancel, *, parallel):
    """Bound speculative reads. Source decoding and publication stay on the caller."""
    from concurrent.futures import ThreadPoolExecutor

    def read(item):
        record, fingerprint = item
        try:
            png = service.get_analysis(record.asset, fingerprint, direct=False)
            if png is None:
                png = service.get_analysis(record.asset, fingerprint, direct=True)
        except (OSError, ValueError, KeyError):
            png = None
        return record, fingerprint, png

    def check():
        if should_cancel and should_cancel():
            raise FingerprintCancelled()

    if not parallel or len(missing) < 4:
        for item in missing:
            check()
            yield read(item)
        return

    with ThreadPoolExecutor(max_workers=4, thread_name_prefix="otis-png") as pool:
        for start in range(0, len(missing), 8):
            check()
            for result in pool.map(read, missing[start:start + 8]):
                check()
                yield result


class CachedReclassifier:
    def __init__(self, thumbnail_service=None, *, replay_metrics=None):
        self.replay_metrics = replay_metrics
        self._thumbnail_service = thumbnail_service

    def _canonical_preview(self, record):
        """Read only the fingerprint-bound PNG from the 1600px analysis path."""
        from ..media.thumbnail_service import ThumbnailService

        fingerprint = record.source_fingerprints.get(str(record.asset.path))
        if not isinstance(fingerprint, dict) or not member_key(fingerprint):
            return None
        try:
            service = self._thumbnail_service or ThumbnailService()
            return service.get_analysis(record.asset, fingerprint, direct=False)
        except (OSError, ValueError, KeyError):
            return None

    def _decode_verified_thumbnail(self, record, should_cancel):
        """Rebuild the analysis thumbnail only from fingerprint-verified source."""
        from ..analysis import UnsupportedRawPreview, load_rgb

        family = (record.asset.path, *record.asset.companions)
        saved = record.source_fingerprints
        try:
            if capture_source_fingerprints(family, should_cancel, saved=saved) != saved:
                return None
            with pinned(family, saved_roots(saved), saved, should_cancel):
                png = _make_thumbnail(load_rgb(record.asset.path, max_side=1600))
            if capture_source_fingerprints(family, should_cancel, saved=saved) != saved:
                return None
        except FingerprintCancelled:
            raise
        except (OSError, ValueError, SyntaxError, UnsupportedRawPreview):
            return None
        return png

    def _hydrate_analysis_thumbnails(self, records, contexts, should_cancel):
        """Restore analysis thumbnails the catalog drops, before grouping.

        Fresh analysis records carry the 450px thumbnail in RAM and framing
        evidence (burst ORB, delivery geometry) reads it. Catalog records
        reopen with thumbnail_png=b"" and the source fallback in
        framing_match excludes RAW, so a no-change refilter used to drift.
        Hydrated thumbnails are working evidence only; the caller releases
        them after grouping so returned records keep the catalog shape.
        """
        from time import perf_counter

        started = perf_counter()
        missing = []
        for record in records:
            if record.thumbnail_png or record.status != "OK":
                continue
            context = (contexts or {}).get(record.asset.asset_id)
            if context is not None and not context.source_matches(record):
                continue
            fingerprint = record.source_fingerprints.get(str(record.asset.path))
            if not isinstance(fingerprint, dict) or not member_key(fingerprint):
                if "REFILTER_THUMBNAIL_EVIDENCE_UNAVAILABLE" not in record.diagnostics:
                    record.diagnostics.append("REFILTER_THUMBNAIL_EVIDENCE_UNAVAILABLE")
                continue
            missing.append((record, fingerprint))
        if not missing:
            return set()
        service = self._thumbnail_service
        if service is None:
            from ..media.thumbnail_service import ThumbnailService

            service = ThumbnailService()
        hydrated = set()
        total_bytes = 0
        for record, fingerprint, png in _cached_thumbnails(
                service, missing, should_cancel, parallel=self._thumbnail_service is None):
            if self.replay_metrics is not None:
                counter = "thumbnail_decode" if png is None else "thumbnail_hit"
                self.replay_metrics[counter] = self.replay_metrics.get(counter, 0) + 1
            if png is None:
                png = self._decode_verified_thumbnail(record, should_cancel)
                if png is not None:
                    try:
                        service.save_analysis(record.asset, fingerprint, png, direct=False)
                    except (OSError, ValueError, KeyError):
                        pass
            if png:
                if "REFILTER_THUMBNAIL_EVIDENCE_UNAVAILABLE" in record.diagnostics:
                    record.diagnostics.remove("REFILTER_THUMBNAIL_EVIDENCE_UNAVAILABLE")
                record.thumbnail_png = png
                hydrated.add(record.asset.asset_id)
                total_bytes += len(png)
            elif "REFILTER_THUMBNAIL_EVIDENCE_UNAVAILABLE" not in record.diagnostics:
                record.diagnostics.append("REFILTER_THUMBNAIL_EVIDENCE_UNAVAILABLE")
        from ..diagnostics import timing

        if self.replay_metrics is not None:
            self.replay_metrics["thumbnail_ms"] = round((perf_counter() - started) * 1000, 2)
        timing.mark("REFILTER_THUMBNAIL_HYDRATION", hydrated=len(hydrated),
                    missing=len(missing), bytes=total_bytes,
                    elapsed_ms=round((perf_counter() - started) * 1000, 3))
        return hydrated

    HARD_ISSUES=frozenset({"BLUR","EYES_CLOSED","UNREADABLE"})
    FACE_ISSUES = frozenset({"BLUR", "EYES_CLOSED", "HEAD_DOWN_EYE", "EYE_UNCERTAIN",
                             "AWAY_FROM_CAMERA", "FACE_REGION_UNCERTAIN", "FACE_NOT_VISIBLE", "POSSIBLE_OUTSIDER"})
    IMAGE_ISSUES = frozenset({"BLUR_SUSPECTED_GLOBAL", "DARK_IMAGE", "MOTION_BLUR"})

    def reclassify(self,cached:Sequence[PhotoAnalysis],settings:CullingSettings,
                   *,contexts:Mapping[str,EvidenceContext]|None=None, should_cancel=None,
                   identity_cache_path=None)->list[PhotoAnalysis]:
        from ..culling.preview_budget import active_preview, quantity_settings
        from ..otis_profiles import delivery_enabled
        preview = active_preview.get()
        if (preview is not None and preview.quantity.resume and contexts is preview.validated_contexts
                and preview.quantity_config and preview.quantity_config == quantity_settings(settings)
                and delivery_enabled(settings)):
            rows = preview.quantity.restore(cached, settings, self._hydrate_analysis_thumbnails,
                                            contexts, should_cancel)
            if rows is not None:
                preview.scene_hit = True
                self._apply_groups(rows, settings, contexts, should_cancel, identity_cache_path,
                                   None, resume_delivery=True)
                for row, original in zip(rows, cached, strict=True):
                    row.thumbnail_png = original.thumbnail_png
                return rows
            # A disk refill failed or differed. Discard derived measurements
            # before following the ordinary fingerprint-verified path.
            if preview.quantity.before_caps is not None:
                from ..culling.quantity_preview import QuantityPreview
                preview.quantity = QuantityPreview()
                preview.key = preview.scenes = preview.ranking = None
                preview.vectors.clear()
        from time import perf_counter
        started = perf_counter()
        updated = copy_records(list(cached))
        for record in updated:
            if should_cancel and should_cancel():
                raise FingerprintCancelled()
            record.workflow_version = settings.workflow_version
            record.quality_evidence.pop("policy_result", None)
            # A new technical decision below supersedes the old pre-group decision.
            record.quality_evidence.pop("burst_v3", None)
            for key in ("delivery_v9", "delivery_roster_v9", "delivery_summary_v9"):
                record.quality_evidence.pop(key, None)
            record.decision.issues.discard("DUPLICATE")
            record.decision.reason_codes=[
                code for code in record.decision.reason_codes
                if not (code in {"GROUP_NOT_SELECTED", "GROUP_WAS_KEPT"} or
                        code.startswith("DUPLICATE_GROUP_") or
                        code.startswith("MACHINE_SELECTED_RANK_"))
            ]
            record.decision.group_id=None
            record.decision.machine_rank=None
            context = (contexts or {}).get(record.asset.asset_id)
            source_changed = context is not None and not context.source_matches(record)
            model_changed = context is not None and not context.model_matches(record)
            # V9_AB_PATCH: a verified saved JPEG may recover missing clock metadata
            # without rerunning any model. Never rewrite source or old raw cache.
            if (delivery_enabled(settings) and context is not None and context.matches(record)
                    and record.asset.capture_clock is None and (record.asset.media_type!="RAW" or (settings.decision_policy or {}).get("delivery_selector_version")==4)):
                from dataclasses import replace
                from ..sources.exif import inspect_jpeg,inspect_raw_capture
                try:
                    fp=record.source_fingerprints[str(record.asset.path)]
                    reader=inspect_raw_capture if record.asset.media_type=="RAW" else inspect_jpeg
                    header=reader(record.asset.path,fp["mtime_ns"]/1e9)
                    from .reclassification_evidence import source_matches_saved
                    if header is not None and header.capture_clock and source_matches_saved(record,should_cancel=should_cancel):
                        updates={"capture_clock":header.capture_clock}
                        if record.asset.media_type=="RAW" and header.width>0 and header.height>0:
                            from ..sources.exif import upright_size
                            width,height=upright_size(header.width,header.height,header.orientation)
                            updates.update(width=width,height=height,source_dimensions_known=True,
                                           captured_at=header.captured_at_utc.timestamp(),
                                           timestamp_confidence=header.timestamp_confidence)
                        record.asset=replace(record.asset,**updates)
                        record.quality_evidence["capture_clock_recovered_v9"]=True
                except (OSError,ValueError,KeyError,SyntaxError):
                    pass
            if source_changed or model_changed:
                record.quality_evidence.get("variant_observation", {}).pop("body_edge_mask", None)
                if context is not None and not context.measurement_valid:
                    from ..domain.evidence_v5 import VERSION

                    for key in ("variant_observation", "subject_quality_raw_v5", "subject_quality_v5",
                                "subject_context", "subject_roles_v5", "edge_regions"):
                        record.quality_evidence.pop(key, None)
                    record.decision.issues.discard("EDGE_INTRUDER")
                    record.quality_evidence["raw_evidence_v5"] = dict(
                        version=VERSION, state="FAILED", measurements={},
                        diagnostics=["METRICS_CACHE_STALE_REANALYZE"],
                    )
                record.decision.issues.difference_update(self.FACE_ISSUES)
                record.eye_status = "UNKNOWN"
                record.face_count = 0
                record.face_regions = []
                record.face_evidence = {}
                if "METRICS_CACHE_STALE_REANALYZE" not in record.diagnostics:
                    record.diagnostics.append("METRICS_CACHE_STALE_REANALYZE")
            elif record.face_evidence.get("schema_version") == "face-observations-v1":
                record.decision.issues.difference_update(self.FACE_ISSUES)
                observations = record.face_evidence["face_observations"]
                if getattr(settings, "workflow_version", 2) < 3:
                    observations = [dict(face) for face in observations]
                classified = classify_face_observations(observations, settings)
                if getattr(settings, "workflow_version", 2) >= 3:
                    record.face_evidence.update(classified)
                record.eye_status = classified["eye_status"]
                record.decision.issues.update(classified["issues"])

            if source_changed:
                record.decision.issues.difference_update(self.IMAGE_ISSUES)
                record.phash = None
                record.color_signature = None
                record.sharpness = None
                record.thumbnail_png = b""
                fresh_token=record.quality_evidence.get("fresh_cache_token_v9")
                record.quality_evidence = {}
                if fresh_token:
                    record.quality_evidence["fresh_cache_token_v9"]=fresh_token
                if settings.decision_policy and settings.workflow_version == 3:
                    record.quality_evidence["source_requires_reanalysis"] = True
            else:
                quality=record.quality_evidence
                if quality.get("global_blur") is not None:
                    measured=GlobalBlurObservation(**quality["global_blur"])
                    classified=classify_global_blur(measured,settings.blur_sensitivity)
                    record.decision.issues.discard("BLUR_SUSPECTED_GLOBAL")
                    if classified.issue_code:
                        record.decision.issues.add(classified.issue_code)
                if quality.get("motion_blur") is not None:
                    from ..media.motion_blur import is_motion_blur
                    record.decision.issues.discard("MOTION_BLUR")
                    if settings.blur_sensitivity and is_motion_blur(quality["motion_blur"]):
                        record.decision.issues.add("MOTION_BLUR")
                if quality.get("exposure") is not None:
                    record.decision.issues.discard("DARK_IMAGE")
                    if (settings.dark_warning_enabled and
                            quality["exposure"].get("low_luma_fraction", 0)>=0.85):
                        record.decision.issues.add("DARK_IMAGE")
            # Frame geometry remains independent of a changed face model.
            record.decision.issues.discard("TILT_WARNING")
            tilt = record.quality_evidence.get("frame_tilt")
            if not source_changed and isinstance(tilt, dict):
                warning = classify_tilt(
                    tilt.get("measured_degrees"),
                    enabled=settings.tilt_enabled,
                    threshold_deg=settings.intentional_tilt_deg,
                )
                if warning.issue_code:
                    record.decision.issues.add(warning.issue_code)
            if settings.blur_sensitivity==0:
                record.decision.issues.difference_update({"BLUR","BLUR_SUSPECTED_GLOBAL","MOTION_BLUR"})
            if settings.eye_sensitivity==0:
                record.decision.issues.difference_update({"EYES_CLOSED","HEAD_DOWN_EYE","EYE_UNCERTAIN"})
                record.eye_status="UNKNOWN"
            if not settings.dark_warning_enabled:
                record.decision.issues.discard("DARK_IMAGE")
            update_face_check_issue(record.decision, record.diagnostics, record.quality_evidence,
                                    settings.workflow_version, settings.eye_sensitivity or settings.blur_sensitivity,
                                    record.face_evidence)
            review_only = bool(record.face_evidence.get("review_only")) or any(
                diagnostic.startswith(("MODEL_REVIEW_ONLY", "MODEL_PROVIDER_UNCALIBRATED_REVIEW_ONLY",
                                       "OFFICIAL_MODEL_RESEARCH_ONLY"))
                for diagnostic in record.diagnostics
            )
            hard_issues={"UNREADABLE"} if review_only else self.HARD_ISSUES
            record.decision.auto_keep=(
                record.status=="OK" and not bool(
                    hard_issues.intersection(record.decision.issues)))
        if self.replay_metrics is not None:
            self.replay_metrics["classify_ms"] = round((perf_counter() - started) * 1000, 2)
        from ..models.embeddings import CandidateVerifier
        if self.replay_metrics is not None and (settings.decision_policy or {}).get("delivery_selector_version") == 4:
            verifier = replay_group_verifier(self.replay_metrics) if settings.duplicate_sensitivity > 0 else None
        else:
            verifier = (CandidateVerifier.configured(cached_only=True)
                        if any(r.quality_evidence.get("group_embedding") for r in updated) else None)
        hydrated = set()
        if getattr(settings, "workflow_version", 2) >= 3:
            if (preview is not None and preview.quantity.resume and preview.quantity.published_images
                    and contexts is preview.validated_contexts):
                hydrated = preview.quantity.refill(updated, contexts, should_cancel)
            hydrated.update(self._hydrate_analysis_thumbnails(updated, contexts, should_cancel))
        try:
            return self._apply_groups(updated, settings, contexts, should_cancel,
                                      identity_cache_path, verifier)
        finally:
            for record in updated:
                if record.asset.asset_id in hydrated:
                    record.thumbnail_png = b""

    def _apply_groups(self, updated, settings, contexts, should_cancel,
                      identity_cache_path, verifier, *, resume_delivery=False):
        from ..otis_profiles import delivery_enabled
        from time import perf_counter
        started = perf_counter()
        if delivery_enabled(settings):
            import sqlite3
            from pathlib import Path
            from types import SimpleNamespace
            from ..models.face_identity import IdentityRun
            db = None
            try:
                if identity_cache_path is not None and Path(identity_cache_path).is_file():
                    try:
                        db = sqlite3.connect(Path(identity_cache_path).resolve().as_uri()+"?mode=ro",
                                             uri=True, timeout=2)
                    except sqlite3.Error:
                        pass
                # V9_PHASE2: no SFace inference or cache writes while refiltering.
                identity = IdentityRun(SimpleNamespace(connection=db), cached_only=True, should_cancel=should_cancel)
                identity.replay_metrics = self.replay_metrics
                if self.replay_metrics is not None:
                    identity.analysis_preview = self._canonical_preview
                identity.validated_ids = {r.asset.asset_id for r in updated
                    if (context := (contexts or {}).get(r.asset.asset_id)) is not None and context.matches(r)}
                service = DuplicateService(verifier, should_cancel=should_cancel, identity_run=identity)
                if resume_delivery:
                    service.apply_delivery_and_budget(updated, settings)
                else:
                    service.apply_groups(updated, settings)
            finally:
                if db is not None:
                    db.close()
        else:
            DuplicateService(verifier, should_cancel=should_cancel).apply_groups(updated, settings)
        if self.replay_metrics is not None:
            self.replay_metrics["groups_and_budget_ms"] = round((perf_counter() - started) * 1000, 2)
        return updated
