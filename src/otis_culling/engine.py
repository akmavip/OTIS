"""Read-only image analysis and deterministic source-inspired grouping.

This first runnable stage deliberately does not claim the original model's
eyes/face quality accuracy. It reports missing model evidence explicitly.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict, replace
from pathlib import Path
from hashlib import sha1
from io import BytesIO
from typing import Callable, Sequence
from copy import deepcopy
import json
import numpy as np
from PIL import Image

from .core import CullingSettings, PhotoAsset, PhotoDecision, keep_quota, update_face_check_issue
from .sources.fingerprints import capture_source_fingerprints, FingerprintCancelled
from .sources.exif import upright_size
from .analysis import RAW_EXTENSIONS, scan_folder, load_rgb, compute_phash256, hamming_distance256, global_sharpness, UnsupportedRawPreview


@dataclass
class PhotoAnalysis:
    asset: PhotoAsset
    decision: PhotoDecision
    thumbnail_png: bytes = b""
    sharpness: float | None = None
    phash: bytes | None = None
    color_signature: tuple[float, ...] | None = None
    status: str = "OK"
    eye_status: str = "UNAVAILABLE"
    face_count: int = 0
    face_regions: list[tuple[float, float, float, float]] = field(default_factory=list)
    diagnostics: list[str] = field(default_factory=list)
    source_fingerprints: dict[str, dict] = field(default_factory=dict)
    face_evidence: dict = field(default_factory=dict)
    quality_evidence: dict = field(default_factory=dict)
    workflow_version: int | None = None


def _make_thumbnail(rgb: np.ndarray, max_side: int = 450) -> bytes:
    image = Image.fromarray(rgb, "RGB")
    if max(image.size) > max_side:
        image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    stream = BytesIO()
    image.save(stream, format="PNG", optimize=True)
    return stream.getvalue()


def glare_fraction(rgb: np.ndarray) -> float:
    """Share of pixels that are nearly pure white (HSV V >= 250 and S <= 30)."""
    import cv2
    hsv = cv2.cvtColor(np.ascontiguousarray(rgb, dtype=np.uint8), cv2.COLOR_RGB2HSV)
    return round(float(np.mean((hsv[..., 2] >= 250) & (hsv[..., 1] <= 30))), 5)


def _signature(rgb: np.ndarray) -> tuple[float, ...]:
    # Keep the existing float32 pixel order, including its rounding on large
    # frames. Alternative integer sums or float64 moments change saved evidence.
    pixels = np.array(rgb, dtype=np.float32)
    if pixels.flags.c_contiguous:
        count = pixels.shape[0] * pixels.shape[1]
        means = np.einsum("hwc->c", pixels) / count
        pixels -= means
        np.square(pixels, out=pixels)
        stds = np.sqrt(np.einsum("hwc->c", pixels) / count)
    else:
        # A third-party decoder may supply planar channels. NumPy's original
        # reduction order for that layout differs from interleaved RGB.
        means = pixels.mean(axis=(0, 1))
        stds = pixels.std(axis=(0, 1), mean=means[None, None, :])
    return tuple(float(x) for x in np.concatenate((means, stds)))


def _analyzed_asset(asset: PhotoAsset, frame_width: int, frame_height: int) -> PhotoAsset:
    # A source can change between folder preview and analysis. Read the
    # current header in the worker; keep the model's resized tensor separate.
    if asset.media_type != "RAW" and asset.path.suffix.lower() not in RAW_EXTENSIONS:
        try:
            with Image.open(asset.path) as image:
                width, height = upright_size(*image.size, image.getexif().get(274))
            return replace(asset, width=width, height=height, source_dimensions_known=True)
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            pass
    return replace(asset, width=frame_width, height=frame_height, source_dimensions_known=False)


def _same_burst(a: PhotoAnalysis, b: PhotoAnalysis, max_seconds: int = 10) -> bool:
    if a.phash is None or b.phash is None or a.color_signature is None or b.color_signature is None:
        return False
    if a.asset.captured_at > 0 and b.asset.captured_at > 0:
        if abs(a.asset.captured_at - b.asset.captured_at) > max_seconds:
            return False
    if hamming_distance256(a.phash, b.phash) > 48:
        return False
    # Explicit reconstruction fallback: reject stark color/exposure changes
    # even when the low-frequency image hashes happen to be close.
    signatures = np.asarray(a.color_signature) - np.asarray(b.color_signature)
    if float(np.linalg.norm(signatures)) > 80.0:
        return False
    return True


def apply_duplicate_groups(analyses: list[PhotoAnalysis], settings: CullingSettings, *, provisional=False) -> None:
    """CM09 versioned complete-link grouping; manual overrides remain authoritative."""
    from .culling.groups import DuplicateService
    DuplicateService().apply_groups(analyses, settings, provisional=provisional)


def analyze_asset(asset, opts, *, face_analyzer=None, should_cancel=None, checkpoint_store=None,
                  resume_cached=False, prior=None):
    """Score one logical asset. Late sidecars only require new member fingerprints."""
    from .storage.analysis_checkpoints import retryable_analysis
    record = PhotoAnalysis(asset=asset, decision=PhotoDecision(asset_id=asset.asset_id))
    # Cached and failed reads have no fresh pixel measurements. Preserve raw ROI evidence on replay.
    rgb = None
    try:
        record.source_fingerprints = capture_source_fingerprints(
            (asset.path, *asset.companions), should_cancel=should_cancel
        )
        cached = prior
        if cached is None and resume_cached and checkpoint_store:
            cached = checkpoint_store.get(asset.asset_id)
        if (cached is not None and cached.status == "OK"
                and (prior is not None or not retryable_analysis(cached))
                and cached.asset.path == asset.path
                and (cached.source_fingerprints.get(str(asset.path)) == record.source_fingerprints[str(asset.path)]
                     if opts.workflow_version >= 3 else
                     cached.source_fingerprints == record.source_fingerprints
                     and cached.asset.companions == asset.companions)):
            fingerprints = record.source_fingerprints
            record = deepcopy(cached)
            record.source_fingerprints = fingerprints
            if opts.workflow_version >= 3 and not record.thumbnail_png:
                record.thumbnail_png = _make_thumbnail(load_rgb(asset.path, max_side=450))
            if opts.workflow_version >= 3 and asset.timestamp_confidence != "PROVIDED":
                asset = replace(asset, captured_at=cached.asset.captured_at,
                                timestamp_confidence=cached.asset.timestamp_confidence,
                                is_readable=cached.asset.is_readable)
            if cached.asset.source_dimensions_known:
                record.asset = replace(asset, width=cached.asset.width, height=cached.asset.height,
                                       source_dimensions_known=True)
            else:
                record.asset = _analyzed_asset(asset, cached.asset.width, cached.asset.height)
        else:
            rgb = load_rgb(asset.path)
            record.asset = _analyzed_asset(asset, rgb.shape[1], rgb.shape[0])
            if opts.workflow_version >= 3 and asset.timestamp_confidence != "PROVIDED":
                timestamp = record.source_fingerprints[str(asset.path)]["mtime_ns"] / 1_000_000_000
                if asset.media_type == "RAW":
                    record.asset = replace(record.asset, captured_at=timestamp)
                else:
                    from .sources.exif import inspect_jpeg
                    header = inspect_jpeg(asset.path, timestamp)
                    record.asset = replace(record.asset, is_readable=True,
                                           captured_at=header.captured_at_utc.timestamp(),
                                           timestamp_confidence=header.timestamp_confidence)
            record.phash = compute_phash256(rgb)
            record.sharpness = global_sharpness(rgb)
            record.thumbnail_png = _make_thumbnail(rgb)
            record.color_signature = _signature(rgb)
            # Darkness is diagnostic only; absence of face evidence is UNKNOWN.
            from .media.quality_metrics import QualityMetricsService
            metrics = QualityMetricsService().analyze(
                rgb, faces=[], blur_sensitivity=opts.blur_sensitivity,
                dark_warning_enabled=opts.dark_warning_enabled,
                capture_histogram=bool(opts.workflow_version == 3 and opts.decision_policy),
            )
            record.quality_evidence = json.loads(json.dumps(asdict(metrics), allow_nan=False))
            if opts.workflow_version >= 3:
                record.quality_evidence["glare_fraction"] = glare_fraction(rgb)
                from .media.motion_blur import is_motion_blur, measure_motion_blur
                record.quality_evidence["motion_blur"] = measure_motion_blur(rgb)
                if opts.blur_sensitivity and is_motion_blur(record.quality_evidence["motion_blur"]):
                    record.decision.issues.add("MOTION_BLUR")
            from .media.pose_warning import classify_tilt
            frame_tilt = classify_tilt(
                metrics.frame_tilt.measured_degrees,
                enabled=opts.tilt_enabled,
                threshold_deg=opts.intentional_tilt_deg,
            )
            if frame_tilt.issue_code:
                record.decision.issues.add(frame_tilt.issue_code)
                record.diagnostics.append("FRAME_TILT_REVIEW_ONLY")
            if metrics.exposure.warning_code:
                record.decision.issues.add(metrics.exposure.warning_code)
                record.diagnostics.append('EXPOSURE_WARNING_ONLY')
            if metrics.global_blur and metrics.global_blur.issue_code:
                record.decision.issues.add(metrics.global_blur.issue_code)
                record.diagnostics.append('GLOBAL_BLUR_REVIEW_ONLY')
            # Eye model is never silently assumed available. A future licensed
            # adapter may provide measured per-face signals and scores here.
            if face_analyzer is not None:
                try:
                    if getattr(face_analyzer, "model_diagnostic", None):
                        record.diagnostics.append(
                            face_analyzer.model_diagnostic
                        )
                    details = face_analyzer.analyze(rgb)
                    if opts.workflow_version >= 3:
                        from .models.face_detail import refine_face_detail
                        refine_face_detail(details, asset.path, rgb, face_analyzer, opts, should_cancel)
                    record.face_evidence = json.loads(json.dumps(details, allow_nan=False))
                    if opts.workflow_version >= 3:
                        from .media.quality_metrics import FaceBlurObservation, classify_face_blur
                        faces = record.face_evidence.get("face_observations", [])
                        record.quality_evidence["face_blur"] = asdict(classify_face_blur(
                            [FaceBlurObservation(str(f.get("face_id", i)), f.get("normalized_face_blur"))
                             for i, f in enumerate(faces)], opts.blur_sensitivity))
                    record.face_evidence["review_only"] = bool(
                        getattr(face_analyzer, "review_only", False)
                    )
                    record.eye_status = str(details.get("eye_status", "UNKNOWN"))
                    record.face_count = int(details.get("face_count", 0))
                    record.face_regions = list(details.get("face_regions", []))
                    record.diagnostics.extend(details.get("diagnostics", []))
                    for issue in details.get("issues", []):
                        if issue not in record.decision.issues:
                            record.decision.issues.add(issue)
                    if record.eye_status == "CLOSED":
                        record.decision.issues.add("EYES_CLOSED")
                    if ("BLUR" in record.decision.issues or
                            "EYES_CLOSED" in record.decision.issues):
                        if not getattr(face_analyzer, "review_only", False):
                            record.decision.auto_keep = False
                        else:
                            record.diagnostics.append("MODEL_REVIEW_ONLY_NO_AUTO_REJECT")
                except Exception as exc:
                    record.eye_status = "UNKNOWN"
                    record.diagnostics.append(f"FACE_MODEL_ERROR:{type(exc).__name__}")
            else:
                record.eye_status = "UNAVAILABLE"
            if getattr(opts, "workflow_version", 2) >= 3:
                from .models.variant_landmarks import measure_variants
                measure_variants(record, rgb, should_cancel=should_cancel)
            if opts.workflow_version >= 3:
                # Tie newly measured pixels to their hash even when the camera
                # card or a copying process changes the file during inference.
                after = capture_source_fingerprints((asset.path,), should_cancel)
                if after[str(asset.path)] != record.source_fingerprints[str(asset.path)]:
                    raise OSError("SOURCE_CHANGED_DURING_ANALYSIS")
    except FingerprintCancelled:
        raise
    except UnsupportedRawPreview as exc:
        record.status = "UNSUPPORTED"
        record.eye_status = "UNKNOWN"
        record.decision.issues.add("RAW_UNSUPPORTED")
        record.diagnostics.append(str(exc))
    except Exception as exc:
        if opts.workflow_version >= 3:
            record = PhotoAnalysis(asset=asset, decision=PhotoDecision(asset_id=asset.asset_id))
        record.status = "UNREADABLE"
        record.decision.auto_keep = False
        record.decision.issues.add("UNREADABLE")
        record.diagnostics.append(f"IMAGE_READ_FAILED:{type(exc).__name__}:{exc}")
    record.workflow_version = opts.workflow_version
    update_face_check_issue(record.decision, record.diagnostics, record.quality_evidence,
                            opts.workflow_version, opts.eye_sensitivity or opts.blur_sensitivity, record.face_evidence)
    if opts.workflow_version >= 3:
        record.decision.issues.discard("PAIR_CONFLICT")
        record.diagnostics = [d for d in record.diagnostics if d != "PAIR_CONFLICT"]
        if asset.pair_conflict:
            record.decision.issues.add("PAIR_CONFLICT")
            record.diagnostics.append("PAIR_CONFLICT")
    if opts.workflow_version >= 3:
        from .domain.evidence_v5 import validate_observation
        from .media.subject_quality import measure_subject_quality
        record.quality_evidence["raw_evidence_v5"] = validate_observation(record)
        measure_subject_quality(record, rgb if record.status == "OK" else None)
    if opts.workflow_version == 3 and opts.decision_policy:
        from .culling.decision_policy import evaluate
        evaluate(record, opts)
    return record


def finalize_groups(results, opts, checkpoint_store=None, should_cancel=None, on_group_progress=None):
    from .culling.groups import DuplicateService
    from .models.embeddings import CandidateVerifier
    verifier = (CandidateVerifier.configured(store=checkpoint_store, should_cancel=should_cancel)
                if opts.duplicate_sensitivity > 0 else None)
    DuplicateService(verifier, should_cancel=should_cancel, on_progress=on_group_progress).apply_groups(results, opts)


def analyze_folder(
    source_root: Path,
    settings: CullingSettings | None = None,
    *,
    on_progress: Callable[[int, int], None] | None = None,
    on_photo: Callable[[PhotoAnalysis, int, int], None] | None = None,
    should_cancel: Callable[[], bool] | None = None,
    face_analyzer: object | None = None,
    assets_override: Sequence[PhotoAsset] | None = None,
    checkpoint_store: object | None = None,
    resume_cached: bool = False,
    on_live_groups: Callable[[list[PhotoAnalysis]], None] | None = None,
    on_group_progress: Callable[[int, int], None] | None = None,
) -> list[PhotoAnalysis]:
    """Analyze JPG-like files without making any writes to their source paths."""
    opts = settings or CullingSettings()
    if assets_override is not None:
        assets = list(assets_override)
    elif opts.workflow_version >= 3:
        from .sources.scanner import ScanOptions, SourceScanner
        from .sources.compat import to_legacy_assets
        from .workflows.stream_analysis import source_roots
        raw_only = opts.source_mode == "RAW_ONLY"
        roots = source_roots(None if raw_only else source_root,
                             source_root if raw_only else None, opts.source_mode)
        report = SourceScanner().scan(roots, ScanOptions(recursive=opts.recursive_scan, exact_case_ids=True))
        assets = to_legacy_assets(report, roots)
    else:
        assets = scan_folder(source_root, mode=opts.source_mode, recursive=opts.recursive_scan)
    results: list[PhotoAnalysis] = []
    if checkpoint_store is not None and not resume_cached:
        checkpoint_store.clear()
    for i, asset in enumerate(assets, start=1):
        if should_cancel is not None and should_cancel():
            return results
        try:
            record = analyze_asset(asset, opts, face_analyzer=face_analyzer,
                                   should_cancel=should_cancel, checkpoint_store=checkpoint_store,
                                   resume_cached=resume_cached)
        except FingerprintCancelled:
            return results
        if should_cancel is not None and should_cancel():
            return results
        if checkpoint_store is not None:
            checkpoint_store.put(record)
        results.append(record)
        # Emit a snapshot, not the mutable object later modified by group ranking.
        # Qt queued signals receive this without racing worker-side mutations.
        if on_photo:
            on_photo(deepcopy(record), i, len(assets))
        if on_progress:
            on_progress(i, len(assets))
        if (on_live_groups is not None and 2 <= i < len(assets)
                and (i <= 16 or i % 16 == 0)):
            # Provisional bounded windows; final grouping still uses the whole run.
            recent = deepcopy(results[-128:])
            apply_duplicate_groups(recent, opts, provisional=True)
            on_live_groups(recent)
    if should_cancel is not None and should_cancel():
        return results
    try:
        finalize_groups(results, opts, checkpoint_store, should_cancel, on_group_progress)
    except FingerprintCancelled:
        pass
    return results
