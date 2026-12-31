"""Volatile preview data for a single verified session and policy family."""
from ..sources.verification import member_key
from collections import Counter, OrderedDict
from .evidence_copy import copy_records
from hashlib import sha256
from time import perf_counter

from .lean_retrieval_v10 import check
from .preview_keys import needs_publication, set_profile


def thumbnail_limit():
    try:
        import psutil
        free = psutil.virtual_memory().available
    except (ImportError, OSError, RuntimeError):
        return 0
    # Leave headroom for an independent Apply, Qt and the model sessions.
    return max(0, min(640 * 1024**2, (free - 1024**3) // 5))


def config_key(settings):
    from .preview_keys import stage_key
    return stage_key(settings, "result")


class QuantityPreview:
    """Only the worker that passed quantity_contexts may resume this snapshot."""

    def __init__(self):
        self.before_caps = None
        self.images = {}
        self.published_images = {}
        self.bytes = 0
        self.recent = OrderedDict()
        self.faces = {}
        self.looks = {}
        self.pairs = {}
        self.stats = Counter()
        self.resume = False

    def capture(self, rows, cancel):
        from .preview_budget import detached
        limit = thumbnail_limit()
        # Reserve a share of available RAM for result shells and features.
        if not limit or len(rows) * 24 * 1024 > limit:
            return
        saved, images, used = [], {}, 0
        for row in rows:
            check(cancel)
            image = row.thumbnail_png
            if row.status == "OK" and not image:
                return
            aid = row.asset.asset_id
            if aid in images:
                return
            # The suffix only writes top-level marks and policy outcomes.
            # The heavy, read-only scene measurements are shared.
            saved.append(detached(row))
            digest = sha256(image).digest() if image else None
            retained = None
            if image and used + len(image) <= limit:
                retained = bytes(image)
                used += len(image)
            images[aid] = digest, retained
        self.before_caps, self.images, self.bytes = saved, images, used

    def published(self):
        """Retain only fingerprint-bound PNGs across Apply's revision change."""
        new = QuantityPreview()
        for row in self.before_caps or ():
            path = str(row.asset.path)
            image = self.images[row.asset.asset_id][1]
            fp = getattr(row, "source_fingerprints", {}).get(path)
            key = member_key(fp) if image and fp else None
            if key:
                new.published_images[row.asset.asset_id] = (path, key, image)
                new.bytes += len(image)
        return new

    def refill(self, rows, contexts, cancel):
        # An Apply has a new revision. Recompute technical decisions as usual
        # but avoid reading the same verified pixels back from disk.
        filled = set()
        for row in rows:
            check(cancel)
            aid = row.asset.asset_id
            item = self.published_images.get(aid)
            if not item or row.thumbnail_png or row.status != "OK":
                continue
            path, digest, image = item
            if (path == str(row.asset.path) and contexts.get(aid) and contexts[aid].source_matches(row)
                    and member_key(row.source_fingerprints.get(path)) == digest):
                row.thumbnail_png = image
                filled.add(aid)
        self.published_images.clear()
        self.bytes = 0
        self.stats["ram_thumbnails"] = len(filled)
        return filled

    def matches(self, records):
        if self.before_caps is None:
            return True
        return len(records) == len(self.images) and all(
            r.asset.asset_id in self.images and
            (not r.thumbnail_png or sha256(r.thumbnail_png).digest() == self.images[r.asset.asset_id][0])
            for r in records)

    def restore(self, inputs, settings, hydrate, contexts, cancel):
        from .preview_budget import detached
        if not self.resume or self.before_caps is None:
            return None
        start = perf_counter()
        rows, missing = [], []
        for original, prior in zip(inputs, self.before_caps, strict=True):
            check(cancel)
            if original.asset.asset_id != prior.asset.asset_id:
                return None
            row = detached(prior)
            row.decision.revision = original.decision.revision
            digest, image = self.images[prior.asset.asset_id]
            if image and sha256(image).digest() != digest:
                return None
            if image:
                self.stats["ram_thumbnails"] += 1
            row.thumbnail_png = image or original.thumbnail_png or b""
            if digest and not row.thumbnail_png:
                missing.append(row)
            set_profile(row, settings)
            rows.append(row)
        if missing:
            hydrate(missing, contexts, cancel)
            if any(not r.thumbnail_png or sha256(r.thumbnail_png).digest() != self.images[r.asset.asset_id][0]
                   for r in missing):
                return None
        self.stats["pre_cap_hit"] = True
        self.stats["reloaded_thumbnails"] = len(missing)
        self.stats["pre_cap_ms"] = round((perf_counter() - start) * 1000, 2)
        return rows

    def remember(self, settings, rows, base=None):
        from .preview_budget import detached
        key = config_key(settings)
        if self.before_caps is None or key is None or len(rows) > 12000:
            return
        # A matching pre-fit base also accelerates a new target on old caps.
        self.recent[key] = (copy_records(tuple(map(detached, rows))), base)
        self.recent.move_to_end(key)
        # Bound retained mutable result shells independently of the PNG budget.
        while len(self.recent) > min(6, 12000 // max(1, len(rows))):
            self.recent.popitem(last=False)

    def fit_base(self, config):
        if config:
            for _, base in reversed(self.recent.values()):
                if base is not None and base[0] == config:
                    return base
        return None

    def recall(self, settings, cancel):
        if not self.recent:
            return None
        key = config_key(settings)
        if key not in self.recent or needs_publication(self.recent[key][0], settings):
            return None
        self.recent.move_to_end(key)
        rows = []
        for row in self.recent[key][0]:
            check(cancel)
            result, = copy_records((row,))
            set_profile(result, settings)
            rows.append(result)
        return rows

    def compare(self, key, compute):
        if key in self.pairs:
            self.stats["pair_hits"] += 1
            return self.pairs[key]
        value = compute()
        if value is not None and len(self.pairs) < 60000:
            self.pairs[key] = value
        return value
