"""Read-only validation of the source and model inputs behind saved metrics."""
from __future__ import annotations

from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from dataclasses import dataclass
from itertools import islice
from pathlib import Path
from time import perf_counter

from ..core import CullingSettings
from ..models.pilot_assets import blink_signature as verified_blink_signature
from ..models.manifest import verify_model_manifest
from ..sources.compat import to_legacy_assets
from ..sources.scanner import ScanOptions, SourceScanner
from ..sources.fingerprints import FingerprintCancelled, capture_source_fingerprints
from ..storage.observation_cache import SAVED_MEASUREMENT_SIGNATURE, production_measurement_signature
from .reclassify import EvidenceContext
from .stream_analysis import source_roots


def _verified_signature(path: Path | None) -> tuple[str, str] | None:
    if path is None:
        return None
    authorization = verify_model_manifest(path)
    if not authorization.approved or authorization.manifest is None:
        return None
    manifest = authorization.manifest
    return manifest.sha256.casefold(), manifest.preprocess_version


def _saved_signature(evidence, hash_key, version_key):
    digest, version = evidence.get(hash_key), evidence.get(version_key)
    if isinstance(digest, str) and digest and isinstance(version, str) and version:
        return digest.casefold(), version
    return None


def _model_matches(record, face_signature, blink_signature):
    evidence = record.face_evidence
    observations = evidence.get("face_observations") or ()
    saved_face = _saved_signature(evidence, "model_sha256", "preprocess_version")
    has_face = (
        bool(observations or record.face_regions)
        or record.eye_status in {"OPEN", "CLOSED", "HEAD_DOWN", "NO_FACE"}
        or bool(evidence.get("model_sha256") or evidence.get("preprocess_version"))
    )
    if has_face and (saved_face is None or saved_face != face_signature):
        return False

    saved_blink = _saved_signature(evidence, "blink_model_sha256", "blink_preprocess_version")
    has_blink = (
        bool(evidence.get("blink_model_sha256") or evidence.get("blink_preprocess_version"))
        or any(isinstance(item, dict) and item.get("blink_score") is not None for item in observations)
    )
    return not has_blink or (saved_blink is not None and saved_blink == blink_signature)


@dataclass(frozen=True)
class SourceFamilyScope:
    jpg_folder: Path | None
    raw_folder: Path | None
    mode: str
    recursive: bool

    def matches(self, records, *, cancel) -> bool:
        """Manual pair validation intentionally accepts a subset."""
        return self._matches(records, cancel, whole=False)

    def matches_all(self, records, *, cancel) -> bool:
        return self._matches(records, cancel, whole=True)

    def _matches(self, records, cancel, *, whole):
        try:
            roots = source_roots(self.jpg_folder, self.raw_folder, self.mode)
            options = ScanOptions(recursive=self.recursive, exact_case_ids=True)
            report = SourceScanner().scan(roots, options, cancel)
        except (OSError, ValueError):
            return False
        if cancel.is_cancelled():
            raise FingerprintCancelled()
        if any(message.startswith(("SOURCE_SCAN_IO:", "SOURCE_ENTRY_IO:"))
               for message in report.diagnostics):
            return False
        # History can retain older asset IDs across a relink. Exact physical
        # paths identify the primary without folding case-sensitive NTFS names.
        current = {str(asset.path): asset for asset in to_legacy_assets(report, roots)}
        if whole and (len(current) != len(records) or len(report.assets) != len(records)
                      or len({str(r.asset.path) for r in records}) != len(records)
                      or len({r.asset.asset_id for r in records}) != len(records)):
            return False
        for record in records:
            saved = record.asset
            found = current.get(str(saved.path))
            if (found is None or found.pair_conflict != saved.pair_conflict
                    or set(map(str, found.companions)) != set(map(str, saved.companions))):
                return False
        return True


def source_matches_saved(record, *, should_cancel=None, purpose="verify") -> bool:
    """Recheck every physical member according to its recorded evidence type."""
    if record.asset.preview_roots:
        return False
    paths = (record.asset.path, *record.asset.companions)
    saved = record.source_fingerprints
    if not saved or set(saved) != {str(path) for path in paths}:
        return False
    try:
        from ..sources.verification import saved_roots
        if tuple(record.asset.fast_roots) != saved_roots(saved):
            return False
        current = capture_source_fingerprints(paths, should_cancel=should_cancel, purpose=purpose, saved=saved)
    except OSError:
        # Missing, replaced or reparse source paths need new analysis.
        return False
    return current == saved


def source_stat_matches_saved(record) -> bool:
    """Size+mtime check against fingerprints hashed earlier in this run.

    Owner 2026-12-25 tail cut: the final pass and delivery selection no
    longer re-hash every source. Any size, mtime or family change returns
    False and the caller falls back to a full SHA-256 capture, so a source
    changed mid-run is still detected.
    """
    from ..sources.fingerprints import preview_metadata_matches
    paths = (record.asset.path, *record.asset.companions)
    return preview_metadata_matches(paths, record.source_fingerprints)


def verified_source_preview(record, decode, *, should_cancel=None) -> tuple[bool, bytes | None]:
    """Decode identity-verified source and recheck its full family after decoding.

    The decoder receives a mode-specific primary cache key.
    This function performs file IO and belongs on a worker thread.
    """
    if record.asset.preview_roots:
        from ..sources.verification import preview_record
        try:
            record = preview_record(record, should_cancel)
        except OSError:
            return False, None
    if not source_matches_saved(record, should_cancel=should_cancel):
        return False, None
    path = record.asset.path
    original = record.source_fingerprints[str(path)]
    if should_cancel is not None and should_cancel():
        raise FingerprintCancelled()
    from ..sources.verification import member_key, pinned, saved_roots
    saved = record.source_fingerprints
    with pinned((path, *record.asset.companions), saved_roots(saved), saved, should_cancel):
        png = decode(member_key(original))
    if not png:
        return True, None
    if not source_matches_saved(record, should_cancel=should_cancel):
        return False, None
    return True, png


def _verified_sources(records, source_proof, should_cancel, *, hash_metrics=None, refilter=False):
    """Verify whole families in parallel, returning them in the saved order."""
    fast = bool(records) and all(r.asset.fast_roots for r in records)
    if (source_proof is not None or len(records) < 2
            or not all(record.asset.media_type == "RAW" for record in records)):
        if hash_metrics is not None:
            hash_metrics["hash_workers"] = 0 if fast or source_proof is not None or not records else 1
        for record in records:
            if should_cancel is not None and should_cancel():
                raise FingerprintCancelled()
            valid = (source_proof.covers(record) if source_proof is not None
                     else source_matches_saved(record, should_cancel=should_cancel))
            yield record, valid
        return

    # Keep small selections at two outstanding reads. For longer RAW runs,
    # queue at most one additional family per reader to absorb uneven I/O.
    remaining = iter(records)
    workers = window = 2
    if len(records) >= 8:
        from ..performance.perf_planner import io_workers_for
        from .adaptive_prefetch import hardware_budget
        hardware = hardware_budget()
        cores = hardware.physical_cores if hardware else None
        workers = min(4, io_workers_for(cores))
        # Observe disjoint prefixes of the required reads. Never repeat a hash
        # to time it, or use throughput to decide whether a source is valid.
        if not fast and refilter and len(records) >= 128 and (cores or 0) >= 12:
            base = yield from _sample_rate(remaining, workers, should_cancel)
            if hash_metrics is not None:
                hash_metrics["hash_base_mib_s"] = round(base, 2)
            # Avoid extra seeks on slow media. Keep eight readers only for
            # a material gain over the normal four-reader budget.
            if base >= 512:
                probe = yield from _sample_rate(remaining, 8, should_cancel)
                if hash_metrics is not None:
                    hash_metrics.update(hash_probe_workers=8, hash_probe_mib_s=round(probe, 2))
                if probe >= base * 1.10:
                    workers = 8
        window = 2 * workers
    if hash_metrics is not None:
        hash_metrics["hash_workers"] = 0 if fast else workers
    yield from _verify_batch(remaining, workers, window, should_cancel)


def _sample_rate(remaining, workers, should_cancel):
    """Yield the next 24 verified families and return their aggregate MiB/s."""
    started = perf_counter()
    size = 0
    complete = True
    for record, valid in _verify_batch(islice(remaining, 24), workers, 2 * workers, should_cancel):
        if valid:
            size += sum(fp["size_bytes"] for fp in record.source_fingerprints.values())
        else:
            complete = False
        yield record, valid
    elapsed = perf_counter() - started
    return size / (1024 * 1024) / elapsed if complete and elapsed > 0 else 0


def _verify_batch(remaining, workers, window, should_cancel):
    def check_cancel():
        if should_cancel is not None and should_cancel():
            raise FingerprintCancelled()

    pending = deque()
    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="raw-verify") as pool:
        def submit(record):
            check_cancel()
            # Each job has its own Context and shares the run's locked counters.
            job = pool.submit(copy_context().run, source_matches_saved, record,
                              should_cancel=should_cancel)
            pending.append((record, job))

        try:
            for record in islice(remaining, window):
                submit(record)
            while pending:
                record, job = pending.popleft()
                valid = job.result()
                check_cancel()
                yield record, valid
                following = next(remaining, None)
                if following is not None:
                    submit(following)
        finally:
            for _, job in pending:
                job.cancel()


def build_reclassification_contexts(
    records, *, face_path: Path | None, blink_path: Path | None = None, should_cancel=None,
    source_proof=None, hash_metrics=None, refilter=False,
) -> dict[str, EvidenceContext]:
    """Hash complete source families and verify manifests without decoding images.

    Run this on a worker. Successful validation does not replace the original
    fingerprints, which remain the source identity of the saved measurements.
    """
    if should_cancel is not None and should_cancel():
        raise FingerprintCancelled()
    face_signature = _verified_signature(face_path)
    blink_signature = verified_blink_signature(blink_path)
    measurement_signature = None
    if (face_signature and blink_signature
            and any(SAVED_MEASUREMENT_SIGNATURE in record.quality_evidence for record in records)):
        from ..models.health import check_model_health

        # Validation hashes installed bytes without loading any native provider.
        health = check_model_health(CullingSettings(workflow_version=3, duplicate_sensitivity=0), probe=False)
        measurement_signature = production_measurement_signature(
            health, face_identity=":".join(face_signature), blink_identity=blink_signature, require_probe=False,
        )
    locator_identity = None
    if any(record.face_evidence.get("locator_sha256") for record in records):
        from ..models.pilot_assets import pilot_path, verified_pilot_file, REFERENCE_FILES
        if verified_pilot_file(pilot_path("yunet"), "yunet"):
            locator_identity = REFERENCE_FILES["yunet"][1]
    from ..models.body_edge_mask import VERSION as BODY_EDGE_MASK_VERSION

    def body_mask(record):
        return record.quality_evidence.get("variant_observation", {}).get("body_edge_mask")

    parser_digest = None
    if (any(body_mask(record) is not None for record in records)
            or any(f.get("parser_sha256") for r in records for f in r.face_evidence.get("face_observations", ()))):
        from ..models.face_parsing import model_fingerprint
        parser_digest = model_fingerprint()
    contexts = {}
    for record, source_valid in _verified_sources(records, source_proof, should_cancel,
                                                  hash_metrics=hash_metrics, refilter=refilter):
        mask = body_mask(record)
        mask_matches = (mask is None or (isinstance(mask, dict) and parser_digest is not None
                                         and type(mask.get("version")) is int
                                         and mask["version"] == BODY_EDGE_MASK_VERSION
                                         and mask.get("model_sha256") == parser_digest))
        contexts[record.asset.asset_id] = EvidenceContext(
            source_valid=source_valid,
            measurement_valid=(SAVED_MEASUREMENT_SIGNATURE not in record.quality_evidence
                               or measurement_signature is not None and
                               measurement_signature == record.quality_evidence[SAVED_MEASUREMENT_SIGNATURE]),
            model_valid=(mask_matches and _model_matches(record, face_signature, blink_signature)
                         and record.face_evidence.get("locator_sha256") in (None, locator_identity)
                         and all(f.get("parser_sha256") in (None, parser_digest)
                                 for f in record.face_evidence.get("face_observations", ()))),
        )
    return contexts
