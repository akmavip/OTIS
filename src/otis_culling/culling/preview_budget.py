"""One verified preview per window. Never persist images, vectors or decisions."""
from contextlib import contextmanager
from copy import copy, deepcopy
from time import perf_counter
from contextvars import ContextVar
from hashlib import sha256
import json
from pickle import dumps, PickleError
from .evidence_copy import copy_records

from .preview_keys import CAPS, needs_publication, set_profile, stage_key, without_label

active_preview = ContextVar("active_preview", default=None)


@contextmanager
def preview_scope(cache):
    token = active_preview.set(cache)
    try:
        yield
    finally:
        active_preview.reset(token)


def _preview_sources(scope, records, cancel):
    # Only whole-session scans may validate a draft.
    return getattr(scope, "matches_all", scope.matches)(records, cancel=cancel)


def _model_ready():
    from ..models.pilot_assets import pilot_path, verified_pilot_file
    return verified_pilot_file(pilot_path("dino"), "dino")


def grouping_key(records, pool, faces, settings, rank):
    """Hash the ordered inputs, including current identity hits. Never unpickle data."""
    if not all(getattr(row, "thumbnail_png", None) for row in pool) or not _model_ready():
        return None
    key = fit_settings(settings)
    if not key:
        return None
    try:
        digest = sha256(key)
        for row in records:
            # Applying the preview increments revision, without changing ranking inputs.
            decision = dict(vars(row.decision), revision=0)
            # V10 publishes elapsed_ms and requested bounds here. Grouping and
            # ranking use the per-photo evidence, never this album report.
            quality = row.quality_evidence.copy()
            quality.pop("delivery_summary_v9", None)
            inputs = dict(vars(row), decision=decision, quality_evidence=quality)
            digest.update(sha256(dumps((inputs, faces.get(id(row))), protocol=5)).digest())
        return rank, digest.digest()
    except (TypeError, ValueError, PickleError, AttributeError, RecursionError):
        return None


def fit_settings(settings):
    return stage_key(settings, "fit")


def quantity_settings(settings):
    return stage_key(settings, "quantity")


def refilter_path(previous, target, *, verified):
    """Only a committed, independently verified V10 run can skip stages."""
    if not verified or previous is None:
        return "full"
    if ((target.decision_policy or {}).get("raw_quality_version") != 4
            or not quantity_settings(target) or quantity_settings(previous) != quantity_settings(target)):
        return "full"
    if fit_settings(target) and fit_settings(previous) == fit_settings(target):
        return "fit"
    return "quantity"


def evidence_stamp(path):
    """Invalidate preview reuse if shared models or the read-only evidence DB change."""
    from pathlib import Path
    from ..models.installed import model_directory
    try:
        paths = [p for p in model_directory().iterdir() if p.is_file()]
        if path:
            paths.extend(Path(str(path) + suffix) for suffix in ("", "-wal"))
        return tuple((str(p), stat.st_size, stat.st_mtime_ns)
                     for p in sorted(paths) if p.is_file() for stat in [p.stat()]
                     # SQLite may create an empty WAL on the first read-only open.
                     if not (p.name.endswith("-wal") and stat.st_size == 0))
    except OSError:
        return None


def ranking_key(records, validated):
    """The four caps affect publication, not pair evidence. Keep all other inputs."""
    digest = sha256(b"gu-deps-v1:rank:1")
    for row in records:
        quality = row.quality_evidence.copy()
        result = quality.get("policy_result", {}).copy()
        profile = without_label(result.get("profile", {}))
        if "shoot_options" in profile:
            profile["shoot_options"] = {k: v for k, v in profile["shoot_options"].items() if k not in CAPS}
        # SQLite JSON round-trips change insertion order and object sharing
        # (pickle memo indices) even when all effective options are identical.
        result["profile"] = json.dumps(profile, sort_keys=True, allow_nan=False)
        quality["policy_result"] = result
        decision = dict(vars(row.decision), issues=sorted(row.decision.issues), revision=0)
        data = dict(vars(row), quality_evidence=quality, decision=decision)
        digest.update(sha256(dumps((data, row.asset.asset_id in validated), protocol=5)).digest())
    return digest.digest()


def preview_scenes(records, settings, service, compute):
    """Cache only the pre-quota scene output in a verified quantity preview."""
    cache = active_preview.get()
    if cache is None or not cache.quantity_config or cache.quantity_config != quantity_settings(settings):
        return compute()
    start = perf_counter()
    try:
        # Include hydrated thumbnail content, manual edits, order and all analysis inputs.
        digest = sha256()
        for row in records:
            digest.update(sha256(dumps(row, protocol=5)).digest())
        key = (digest.digest(), service.verify_ambiguous is not None)
    except (TypeError, ValueError, PickleError, AttributeError, RecursionError):
        cache.scenes = None
        return compute()
    if cache.scenes is not None and cache.scenes[0] == key:
        _, saved, groups = cache.scenes
        restored = copy_records(saved)
        for row, old in zip(records, restored, strict=True):
            # Keep the caller's objects and current thumbnail buffers. The policy
            # report embeds the draft name and caps even though scenes ignore them.
            old.thumbnail_png = row.thumbnail_png
            set_profile(old, settings)
            vars(row).update(vars(old))
        cache.scene_hit = True
        result = deepcopy(groups)
    else:
        cache.scenes = None
        result = compute()
        saved = [copy(row) for row in records]
        for row in saved:
            row.thumbnail_png = b""
        cache.scenes = (key, copy_records(saved), deepcopy(result))
        cache.scene_hit = False
    cache.scene_ms = round((perf_counter() - start) * 1000, 2)
    return result


def session_key(records):
    # History scrolling hydrates/evicts thumbnails independently of decisions.
    digest = sha256()
    for row in records:
        decision = dict(vars(row.decision), issues=sorted(row.decision.issues))
        inputs = dict(vars(row), thumbnail_png=None, decision=decision)
        digest.update(sha256(dumps(inputs, protocol=5)).digest())
    return digest.digest()


def detached(row):
    # Only the budget marker, summary and policy result are written by finish_fit.
    out = copy(row)
    out.thumbnail_png = b''
    out.decision = deepcopy(row.decision)
    out.quality_evidence = row.quality_evidence.copy()
    for key in ("policy_result", "keep_budget_v6", "delivery_v9", "delivery_summary_v9", "keep_budget_summary_v6"):
        if key in out.quality_evidence:
            out.quality_evidence[key] = out.quality_evidence[key].copy()
    return out


def choices(rows):
    from ..core import disposition
    return {r.asset.asset_id: (disposition(r), r.quality_evidence.get("keep_budget_v6"))
            for r in rows}


class PreviewBudget:
    def __init__(self, run_id):
        from .quantity_preview import QuantityPreview
        self.quantity = QuantityPreview()
        self.run_id = run_id
        self.committed = None
        self.draft = None
        self.key = None
        self.vector_config = None
        self.budget_config = None
        self.vectors = {}
        self.markers = ()
        self.summary = {}
        self.base = None
        self.binding = None
        self.unavailable = "cold"
        self.validated_contexts = None
        self.quantity_config = None
        self.scenes = None
        self.scene_hit = False
        self.scene_ms = 0
        self.ranking = None
        self.evidence_stamp = None
        self.ranking_hit = False
        self.vector_hits = 0
        self.vector_misses = 0

    def reset_stages(self, settings, verified, metrics):
        """Drop derived conclusions. Keep compatible crop vectors under the same binding only."""
        from .quantity_preview import QuantityPreview
        key = stage_key(settings, "vectors")
        if not verified or not key or self.vector_config != key:
            self.vectors.clear()
        self.vector_config = key
        self.quantity = QuantityPreview()
        self.key = self.scenes = self.ranking = self.base = None
        self.validated_contexts = None
        metrics["retained_vectors"] = len(self.vectors)

    def bound_to(self, rows, generation, stamp):
        from .quantity_preview import thumbnail_limit
        capacity = thumbnail_limit()
        return (stamp is not None and stamp == self.evidence_stamp
                and self.validated_contexts is not None and self.quantity.before_caps is not None
                and capacity >= max(1, self.quantity.bytes, len(rows) * 24 * 1024)
                and self.quantity.matches(rows)
                and self.binding == (generation, session_key(rows)))

    def verified_refilter(self, records, settings, generation, stamp, contexts,
                          identity_path, cancel, metrics):
        """Called after full family hashes, model validation and whole-set scan."""
        from ..workflows.reclassify import CachedReclassifier, require_replay_evidence
        verified = (self.bound_to(records, generation, stamp)
                    and contexts == self.validated_contexts and _model_ready()
                    and all(r.asset.asset_id in contexts and contexts[r.asset.asset_id].matches(r)
                            for r in records))
        path = refilter_path(self.committed, settings, verified=verified)
        # A completed Try also has a verified pre-cap snapshot. It is never
        # the baseline for comparing against the committed decisions.
        if verified and self.committed is None and self.quantity_config:
            if self.quantity_config == quantity_settings(settings):
                path = "fit" if self.base and self.base[0] == fit_settings(settings) else "quantity"
        same_settings = verified and self.committed == settings
        self.committed = None
        self.binding = None
        self.quantity.stats.clear()
        self.scene_hit = self.ranking_hit = False
        self.scene_ms = self.vector_hits = self.vector_misses = 0
        if path == "fit" and (not self.base or self.base[0] != fit_settings(settings)):
            metrics["fallback"] = "incompatible_base" if self.base else "missing_base"
            path = "quantity"
        if path == "fit" and needs_publication(self.base[1], settings):
            metrics["fallback"] = "publication"
            path = "quantity"
        if path == "full":
            metrics.setdefault("fallback", "policy_changed" if verified else "unverified_baseline")
            self.reset_stages(settings, verified, metrics)
        self.quantity_config = quantity_settings(settings)
        self.quantity.resume = path == "quantity"
        self.validated_contexts = contexts if self.quantity_config else None
        self.evidence_stamp = stamp
        result = None
        if path == "quantity":
            result = self.try_budget(records, settings, identity_path, cancel, metrics)
            if result is not None:
                path = "budget"
        if path == "fit":
            result = self._finish_from_base(self.base, settings, cancel, metrics)
            for row, current in zip(result, records, strict=True):
                row.decision.revision = current.decision.revision
                row.thumbnail_png = current.thumbnail_png
        elif result is None:
            self.base = None
            with preview_scope(self):
                result = CachedReclassifier(replay_metrics=metrics).reclassify(
                    records, settings, contexts=contexts, should_cancel=cancel,
                    identity_cache_path=identity_path)
            if path == "quantity" and not self.quantity.stats.get("pre_cap_hit"):
                path = "full"
                metrics["fallback"] = "thumbnail_refill"
        require_replay_evidence(result, settings, metrics)
        if same_settings and path != "full":
            from ..diagnostics.refilter_parity import decision_snapshot
            baseline = decision_snapshot(records, settings)
            if decision_snapshot(result, settings) != baseline:
                # The binding was consumed above. Retry once through the full
                # classifier, never publishing an inconsistent warm result.
                metrics["fallback"] = "decision_mismatch"
                result = self.verified_refilter(records, settings, generation, stamp, contexts,
                                                identity_path, cancel, metrics)
                if decision_snapshot(result, settings) != baseline:
                    raise ValueError("Kết quả cùng Gu đã thay đổi. Hãy chọn Phân tích mới.")
                return result
        metrics.update(self.quantity.stats)
        metrics.update(path=path, hit=path != "full", vector_hits=self.vector_hits,
                       invalid_vectors=self.vector_misses,
                       thumbnail_bytes=self.quantity.bytes, scene_ms=self.scene_ms,
                       ranking_hit=self.ranking_hit, scene_hit=self.scene_hit)
        return result

    def capture(self, rows, candidates, summary, settings, rank):
        ids = {id(r) for r in candidates}
        indices = tuple(i for i, r in enumerate(rows) if id(r) in ids)
        key = fit_settings(settings)
        self.base = (key, tuple(map(detached, rows)), indices, summary.copy(), rank) if key else None
        self.budget_config = (key, stage_key(settings, "budget"))

    def try_budget(self, records, settings, identity_path, cancel, metrics):
        """The verified pre-fit rows already contain delivery and table coverage.

        Re-enter budget allocation only. It clears all previous budget markers
        before selecting the pool. A missing input falls back to pre-cap replay.
        """
        from contextlib import ExitStack, closing
        from pathlib import Path
        import sqlite3
        from types import SimpleNamespace
        from .keep_budget import apply_keep_budget
        from .lean_retrieval_v10 import check

        base = self.base
        if not base or not self.quantity.resume or not self.quantity.before_caps:
            return None
        key = stage_key(settings, "budget")
        if (not key or self.budget_config != (base[0], key) or base[0] == fit_settings(settings)
                or needs_publication(base[1], settings) or len(records) != len(base[1])):
            return None
        rows = []
        options = settings.decision_policy["keep_budget"]
        for current, original in zip(records, base[1]):
            check(cancel)
            aid = current.asset.asset_id
            if aid != original.asset.asset_id:
                return None
            digest, image = self.quantity.images.get(aid, (None, None))
            image = image or current.thumbnail_png
            if original.status == "OK" and (not image or sha256(image).digest() != digest):
                return None
            row = detached(original)
            row.decision.revision = current.decision.revision
            row.thumbnail_png = image
            set_profile(row, settings)
            report = row.quality_evidence.get("delivery_summary_v9")
            if report and report.get("selector_version") == 4:
                report.update(target_min=options["target_min_percent"], target_max=options["target_max_percent"],
                              elapsed_ms=0)
            rows.append(row)

        with ExitStack() as stack:
            db = None
            if identity_path and Path(identity_path).is_file():
                try:
                    uri = Path(identity_path).resolve().as_uri() + "?mode=ro"
                    db = stack.enter_context(closing(sqlite3.connect(uri, uri=True, timeout=2)))
                except (sqlite3.Error, OSError):
                    return None
            self.base = None
            with preview_scope(self):
                apply_keep_budget(rows, settings, cancel, rank=base[4], identity=SimpleNamespace(connection=db))
        for row, current in zip(rows, records):
            row.thumbnail_png = current.thumbnail_png
        metrics.update(delivery_hit=True, v10_ms=0)
        return rows

    def bind(self, rows, generation, *, preserve_quantity=False):
        self.draft = None
        if self.binding is not None and self.binding[0] != generation:
            self.vectors.clear()
            self.validated_contexts = self.committed = None
        if self.binding is not None and not (preserve_quantity and self.binding[0] == generation):
            # A committed model was just published. Its input revision has
            # changed, so discard the pre-commit checkpoint and prior drafts.
            self.quantity = self.quantity.published()
            self.base = self.key = self.scenes = self.ranking = None
        self.binding = None
        if self.base or self.validated_contexts is not None:
            try:
                self.binding = (generation, session_key(rows))
            except (TypeError, ValueError, PickleError, AttributeError, RecursionError):
                self.unavailable = "unsupported_session"
                self.base = None

    def quantity_contexts(self, records, generation, settings, scope, cancel, metrics):
        from ..workflows.reclassification_evidence import source_stat_matches_saved
        if not self.validated_contexts or not self.quantity_config or not self.binding:
            return None
        if self.evidence_stamp is not None and not _model_ready():
            metrics["reason"] = "model_unavailable"
            return None
        if quantity_settings(settings) != self.quantity_config:
            metrics["reason"] = "non_quantity_change"
            return None
        if self.binding != (generation, session_key(records)):
            metrics["reason"] = "session_changed"
            return None
        start = perf_counter()
        if not _preview_sources(scope, records, cancel) or not all(
                not cancel.is_cancelled() and source_stat_matches_saved(r) for r in records):
            metrics["reason"] = "source_changed"
            return None
        metrics.update(metadata_ms=round((perf_counter() - start) * 1000, 2),
                       source_sha_ms=0, reason="quantity", hit=True)
        return self.validated_contexts

    def try_fit(self, records, generation, settings, scope, cancel, metrics):
        from ..workflows.reclassification_evidence import source_stat_matches_saved
        metrics["reason"] = self.unavailable
        if not self.binding:
            return None
        from .quantity_preview import config_key
        key = config_key(settings)
        recent = key in self.quantity.recent
        base = self.base
        if recent and needs_publication(self.quantity.recent[key][0], settings):
            metrics["reason"] = "publication"
            return None
        if not recent:
            config = fit_settings(settings)
            if not config or not base or config != base[0]:
                base = self.quantity.fit_base(config)
            if base and needs_publication(base[1], settings):
                metrics["reason"] = "publication"
                return None
            if not base:
                if self.base:
                    metrics["reason"] = "settings_changed"
                return None
        if self.binding != (generation, session_key(records)):
            metrics["reason"] = "session_changed"
            return None
        if not _model_ready():
            metrics['reason'] = 'model_unavailable'
            return None
        start = perf_counter()
        valid = _preview_sources(scope, records, cancel) and all(
            not cancel.is_cancelled() and source_stat_matches_saved(r) for r in records)
        metrics["metadata_ms"] = round((perf_counter() - start) * 1000, 2)
        if not valid:
            metrics["reason"] = "source_changed"
            return None
        if recent:
            rows = self.quantity.recall(settings, cancel.is_cancelled)
            metrics.update(reason="recent_config", hit=True, source_sha_ms=0, v10_ms=0,
                           dino_ms=0, fit_ms=0, budget_ms=0, pre_cap_hit=False)
            return rows
        rows = self._finish_from_base(base, settings, cancel.is_cancelled, metrics)
        metrics.update(reason="fit_only", hit=True, source_sha_ms=0)
        return rows

    @staticmethod
    def _finish_from_base(base, settings, should_cancel, metrics):
        from .keep_budget import finish_fit
        _, original, indices, summary, rank = base
        start = perf_counter()
        rows = list(map(detached, original))
        options = settings.decision_policy["keep_budget"]
        for r in rows:
            set_profile(r, settings)
            report = r.quality_evidence.get("delivery_summary_v9")
            if report and report.get("selector_version") == 4:
                report.update(target_min=options["target_min_percent"], target_max=options["target_max_percent"])
        fresh = dict(summary, preview_reused=True, look_ms=0, series_ms=0, subject_ms=0, rep_ms=0)
        finish_fit(rows, [rows[i] for i in indices], fresh, settings, rank, set(), start, should_cancel)
        metrics.update(v10_ms=0, dino_ms=0,
                       fit_ms=fresh["fit_ms"], budget_ms=fresh["elapsed_ms"])
        return rows

    def restore(self, key, candidates, marker):
        if key is None or self.key != key or len(candidates) != len(self.markers):
            return None
        for row, value in zip(candidates, self.markers):
            row.quality_evidence[marker] = value.copy()
        return dict(self.summary, preview_reused=True, look_ms=0, subject_ms=0, series_ms=0, rep_ms=0)

    def remember(self, key, candidates, marker, summary):
        if (key is None or summary["look_thumbnail"] != summary["candidates"] - summary["reserved_table"]
                or summary["subject_missing"] or summary.get("layout_missing")):
            return
        self.markers = tuple(row.quality_evidence[marker].copy() for row in candidates)
        self.summary = summary.copy()
        self.key = key

    def seed_vectors(self, encoder, pool):
        from .keep_series import subject_box, SUBJECT_SIDE
        from ..sources.verification import primary_key
        mapping = {}
        for row in pool:
            image = sha256(row.thumbnail_png).digest()
            fingerprint = primary_key(row) if getattr(row, "source_fingerprints", None) else None
            for local, box in ((id(row), subject_box(row)), (("layout", id(row)), (0., 0., 1., 1.))):
                if box is None:
                    continue
                key = ("gu-deps-v1", "dino-v1", SUBJECT_SIDE, row.asset.asset_id, fingerprint,
                       "layout" if isinstance(local, tuple) else "subject", image, tuple(box))
                mapping[local] = key
                if key in self.vectors:
                    entry = self.vectors[key]
                    if (isinstance(entry, tuple) and len(entry) == 2
                            and self._vector_digest(entry[0]) == entry[1] and entry[1]):
                        encoder.cache[local] = entry[0]
                        self.vector_hits += 1
                    else:
                        del self.vectors[key]
                        self.vector_misses += 1
        return mapping

    @staticmethod
    def _vector_digest(value):
        import numpy as np
        if (isinstance(value, np.ndarray) and value.dtype == np.float32 and value.ndim == 1
                and value.size and np.isfinite(value).all()):
            return sha256(value.tobytes()).digest()
        return None

    def save_vectors(self, encoder, mapping):
        # Keep vectors for photos temporarily removed by a lower cap too.
        # Lookahead sometimes finishes a crop that no current pose needs.
        # Reuse only completed successful work, without waiting or scheduling.
        values = dict(encoder.cache)
        for k, future in getattr(encoder, "_futures", {}).items():
            if k in mapping and future.done() and not future.cancelled() and future.exception() is None:
                values.setdefault(k, future.result())
        for k, value in values.items():
            if k in mapping and (digest := self._vector_digest(value)):
                self.vectors[mapping[k]] = (value, digest)
        if len(self.vectors) > 12000:
            self.vectors = dict(list(self.vectors.items())[-12000:])
