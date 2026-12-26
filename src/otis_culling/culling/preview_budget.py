"""One verified preview per window. Never persist images, vectors or decisions."""
from contextlib import contextmanager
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


class PreviewBudget:
    def __init__(self, run_id):
        self.run_id = run_id
        self.key = None
        self.vectors = {}
        self.markers = ()
        self.summary = {}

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
