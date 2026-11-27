"""Bounded, single-pass discovery and scoring with a canonical final family manifest."""
from __future__ import annotations

from collections import defaultdict, deque
from copy import deepcopy
from hashlib import sha1
from pathlib import Path
from queue import Empty, Full, Queue
from threading import Event, Thread

from ..domain.contracts import SourceMode, SourceRoot, SourceRoots
from ..engine import analyze_asset, apply_duplicate_groups, finalize_groups
from ..sources.compat import to_legacy_assets
from ..sources.fingerprints import FingerprintCancelled
from ..sources.scanner import ScanOptions, SourceScanner, pair_physical


def source_roots(jpg_folder, raw_folder, mode):
    def root(folder, kind):
        if folder is None:
            return None
        path = Path(folder)
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError("UNSAFE_ROOT_REPARSE_POINT")
        path = path.resolve(strict=True)
        key = sha1((kind + "|" + str(path).casefold()).encode("utf-8")).hexdigest()[:20]
        return SourceRoot(key, path, kind)

    return SourceRoots(root(jpg_folder, "JPG"), root(raw_folder, "RAW"), SourceMode(mode))


def scan_events(scanner, roots, options, should_cancel):
    """One enumerator, two waiting batches. Closing the consumer always joins it."""
    queue = Queue(maxsize=2)
    stop = Event()

    class Token:
        def is_cancelled(self):
            return stop.is_set() or should_cancel()

    token = Token()

    def put(kind, value):
        while not token.is_cancelled():
            try:
                queue.put((kind, value), timeout=.05)
                return
            except Full:
                continue
        raise FingerprintCancelled()

    def produce():
        try:
            report = scanner.scan(roots, options, token, on_batch=lambda batch: put("batch", batch))
            put("complete", report)
        except Exception as exc:
            if not token.is_cancelled():
                put("error", exc)

    worker = Thread(target=produce, name="OTIS source enumeration")
    worker.start()
    try:
        while not token.is_cancelled():
            try:
                kind, value = queue.get(timeout=.05)
            except Empty:
                continue
            if kind == "error":
                raise value
            yield kind, value
            if kind == "complete":
                return
        raise FingerprintCancelled()
    finally:
        stop.set()
        worker.join()


def analyze_stream(roots, settings, *, face_analyzer=None, checkpoint_store=None,
                   resume_cached=False, force_cold=False, should_cancel=lambda: False, on_found=None,
                   on_photo=None, on_progress=None, on_live_groups=None, on_manifest=None,
                   scanner=None, on_group_progress=None):
    """Score known primaries as entries arrive and verify the final exact member set."""
    options = ScanOptions(recursive=settings.recursive_scan, exact_case_ids=True)
    if checkpoint_store is not None and (force_cold or not resume_cached):
        checkpoint_store.clear()
    # A deliberate warm pass needs complete families before measuring a cache
    # miss. Discovery/progress still stream on the ordinary fresh-scan path.
    warm_manifest = (resume_cached and not force_cold
                     and getattr(checkpoint_store, "raw_observations_configured", False))
    by_stem = defaultdict(list)
    records = {}
    recent = deque(maxlen=128)
    published = set()
    raw_reused = set()
    family_counts = {}
    found = 0

    def score(asset, *, final=False, publish=True):
        prior = records.get(asset.asset_id)
        if (not final and prior is not None and prior.asset.companions == asset.companions
                and prior.asset.pair_conflict == asset.pair_conflict):
            return
        # The final pass verifies every physical member by hash. A changed primary
        # invalidates visual evidence, whereas a new RAW/XMP only updates its family.
        row = analyze_asset(asset, settings, prior=prior, face_analyzer=face_analyzer,
                            should_cancel=should_cancel, checkpoint_store=checkpoint_store,
                            resume_cached=resume_cached, force_cold=force_cold,
                            raw_reused=raw_reused, publish_raw=final)
        if should_cancel():
            raise FingerprintCancelled()
        # The worker already durably wrote the prior row. Compare the complete
        # verified result so metadata, evidence and error changes still persist.
        if checkpoint_store is not None and row != prior:
            checkpoint_store.put(row)
        records[asset.asset_id] = row
        if not publish:
            return
        first = asset.asset_id not in published
        published.add(asset.asset_id)
        changed = first or (row.source_fingerprints, row.status, row.asset) != (
            prior.source_fingerprints, prior.status, prior.asset)
        if changed and on_photo:
            on_photo(deepcopy(row), len(published), 0)
        if first:
            recent.append(asset.asset_id)
            n = len(published)
            if on_live_groups and n >= 2 and (n <= 16 or n % 16 == 0):
                snapshots = deepcopy([records[key] for key in recent])
                apply_duplicate_groups(snapshots, settings, provisional=True)
                on_live_groups(snapshots)

    events = scan_events(scanner or SourceScanner(), roots, options, should_cancel)
    try:
        for kind, value in events:
            if kind == "batch":
                touched = set()
                for member in value:
                    rel = Path(member.relative_path)
                    key = rel.parent.as_posix().casefold(), rel.stem.casefold()
                    touched.add(key)
                    by_stem[key].append(member)
                paired = [(key, pair_physical(by_stem[key], roots.mode)) for key in sorted(touched)]
                for key, report in paired:
                    count = len(report.assets)
                    found += count - family_counts.get(key, 0)
                    family_counts[key] = count
                if on_found:
                    on_found(found)
                if warm_manifest:
                    continue
                for key, report in paired:
                    for asset in to_legacy_assets(report, roots):
                        # In JPG+RAW a RAW discovered first may belong to a JPG
                        # yet to arrive. Keep the physical candidate until the
                        # canonical manifest establishes its review identity.
                        stable = asset.media_type != "RAW" or roots.mode == SourceMode.RAW_ONLY
                        score(asset, publish=stable)
                    # Once the preferred JPG exists the unpaired RAW evidence can be
                    # released. The original file remains a fingerprinted companion.
                    primary_ids = {a.asset_id for a in report.assets}
                    for member in by_stem[key]:
                        if member.media_type == "RAW" and member.asset_id not in primary_ids:
                            records.pop(member.asset_id, None)
            else:
                by_stem.clear()
                manifest = to_legacy_assets(value, roots)
                diagnostics = (*value.diagnostics, *value.pairing.conflicts)
                if on_manifest:
                    on_manifest(manifest, diagnostics)
                for i, asset in enumerate(manifest, 1):
                    score(asset, final=True)
                    if on_progress:
                        on_progress(i, len(manifest))
                ordered = [records[a.asset_id] for a in manifest]
                from ..diagnostics import timing
                timing.mark("FINALIZE_START", photos=len(ordered))
                finalize_groups(ordered, settings, checkpoint_store, should_cancel, on_group_progress,
                                force_cold=force_cold)
                timing.mark("FINALIZE_END")
                return ordered
    except FingerprintCancelled:
        return []
    finally:
        events.close()
    return []
