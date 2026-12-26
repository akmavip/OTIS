"""One verified preview per window. Never persist images, vectors or decisions."""
from contextlib import contextmanager
from copy import copy, deepcopy
from time import perf_counter
from contextvars import ContextVar
from hashlib import sha256
from pickle import dumps, PickleError

active_preview = ContextVar("active_preview", default=None)


@contextmanager
def preview_scope(cache):
    token = active_preview.set(cache)
    try:
        yield
    finally:
        active_preview.reset(token)


def _model_ready():
    from ..models.pilot_assets import pilot_path, verified_pilot_file
    return verified_pilot_file(pilot_path("dino"), "dino")


def grouping_key(records, pool, faces, settings, rank):
    """Hash the ordered inputs, including current identity hits. Never unpickle data."""
    if not all(getattr(row, "thumbnail_png", None) for row in pool) or not _model_ready():
        return None
    policy = dict(settings.decision_policy)
    options = dict(policy["keep_budget"])
    for key in ("fit_count", "fit_percent", "fit_absolute", "fit_mode",
                "target_min_percent", "target_max_percent"):
        options.pop(key, None)
    policy["keep_budget"] = options
    try:
        normalized = dict(vars(settings), decision_policy=policy)
        digest = sha256(dumps(normalized, protocol=5))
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
    values = deepcopy(vars(settings))
    policy = values.get("decision_policy") or {}
    policy.pop("name", None)  # Editor adds a draft suffix when the target changes.
    options = policy.get("keep_budget") or {}
    if not options.get("enabled") or options.get("version") not in (8, 9):
        return None
    for field in ("fit_mode", "fit_percent", "fit_absolute", "fit_count",
                  "target_min_percent", "target_max_percent"):
        options.pop(field, None)
    return values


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
    for key in ("policy_result", "keep_budget_v6", "delivery_summary_v9"):
        if key in out.quality_evidence:
            out.quality_evidence[key] = out.quality_evidence[key].copy()
    return out


def choices(rows):
    from ..core import disposition
    return {r.asset.asset_id: (disposition(r), r.quality_evidence.get("keep_budget_v6"))
            for r in rows}


class PreviewBudget:
    def __init__(self, run_id):
        self.run_id = run_id
        self.key = None
        self.vectors = {}
        self.markers = ()
        self.summary = {}
        self.base = None
        self.binding = None
        self.unavailable = "cold"

    def capture(self, rows, candidates, summary, settings, rank):
        ids = {id(r) for r in candidates}
        indices = tuple(i for i, r in enumerate(rows) if id(r) in ids)
        self.base = (fit_settings(settings), tuple(map(detached, rows)), indices, summary.copy(), rank)

    def bind(self, rows, generation):
        self.binding = None
        if self.base:
            try:
                self.binding = (generation, session_key(rows))
            except (TypeError, ValueError, PickleError, AttributeError, RecursionError):
                self.unavailable = "unsupported_session"
                self.base = None

    def try_fit(self, records, generation, settings, scope, cancel, metrics):
        from ..workflows.reclassification_evidence import source_stat_matches_saved
        from .keep_budget import finish_fit
        metrics["reason"] = self.unavailable
        if not self.base or not self.binding:
            return None
        config, original, indices, summary, rank = self.base
        if not config or fit_settings(settings) != config:
            metrics["reason"] = "settings_changed"
            return None
        if self.binding != (generation, session_key(records)):
            metrics["reason"] = "session_changed"
            return None
        if not _model_ready():
            metrics['reason'] = 'model_unavailable'
            return None
        start = perf_counter()
        valid = scope.matches(records, cancel=cancel) and all(
            not cancel.is_cancelled() and source_stat_matches_saved(r) for r in records)
        metrics["metadata_ms"] = round((perf_counter() - start) * 1000, 2)
        if not valid:
            metrics["reason"] = "source_changed"
            return None
        start = perf_counter()
        rows = list(map(detached, original))
        options = settings.decision_policy["keep_budget"]
        for r in rows:
            report = r.quality_evidence.get("delivery_summary_v9")
            if report and report.get("selector_version") == 4:
                report.update(target_min=options["target_min_percent"], target_max=options["target_max_percent"])
        fresh = dict(summary, preview_reused=True, look_ms=0, series_ms=0, subject_ms=0, rep_ms=0)
        finish_fit(rows, [rows[i] for i in indices], fresh, settings, rank, set(), start, cancel.is_cancelled)
        metrics.update(reason="fit_only", hit=True, source_sha_ms=0, v10_ms=0, dino_ms=0,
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
        from .keep_series import subject_box
        mapping = {}
        for row in pool:
            image = sha256(row.thumbnail_png).digest()
            for local, box in ((id(row), subject_box(row)), (("layout", id(row)), (0., 0., 1., 1.))):
                if box is None:
                    continue
                key = (image, tuple(box))
                mapping[local] = key
                if key in self.vectors:
                    encoder.cache[local] = self.vectors[key]
        return mapping

    def save_vectors(self, encoder, mapping):
        self.vectors = {mapping[k]: value for k, value in encoder.cache.items()
                        if k in mapping and value is not None}
