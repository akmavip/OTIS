"""Refilter must restore analysis thumbnails dropped by the catalog.

Regression: catalog records carry thumbnail_png=b""; framing_match needs the
450px analysis thumbnail for RAW pairs 2-10s apart and the source fallback
excludes RAW, so a no-change refilter drifted from the fresh result.
"""
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from otis_culling.core import CullingSettings, PhotoAsset, PhotoDecision
from otis_culling.culling.burst import framing_match
from otis_culling.engine import PhotoAnalysis
from otis_culling.otis_profiles import factory_snapshot, snapshot_settings
from otis_culling.sources.fingerprints import capture_source_fingerprints
from otis_culling.workflows.reclassify import CachedReclassifier, EvidenceContext


def _png(seed=7):
    rng = np.random.default_rng(seed)
    image = Image.fromarray(rng.integers(0, 255, (300, 450, 3), dtype=np.uint8), "RGB")
    stream = BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def _record(root, name, *, media="RAW", t=1_800_000_000.0):
    path = Path(root) / name
    asset = PhotoAsset(name, path, Path(root), name, width=7008, height=4672,
                       captured_at=t, media_type=media, timestamp_confidence="EXIF")
    record = PhotoAnalysis(asset, PhotoDecision(name), workflow_version=3,
                           eye_status="OPEN", status="OK")
    record.source_fingerprints = {str(path): {
        "size_bytes": 123, "mtime_ns": 456, "sha256": "a" * 64}}
    record.quality_evidence["variant_observation"] = {
        "version": 1, "status": "MEASURED", "people": []}
    return record


class _FakeThumbnails:
    def __init__(self, png=None):
        self.png = png
        self.calls = []
        self.saved = []

    def get_analysis(self, asset, fingerprint, *, direct=False):
        self.calls.append((asset.asset_id, direct))
        return self.png

    def save_analysis(self, asset, fingerprint, png, *, direct=False):
        self.saved.append((asset.asset_id, direct, png))


def _settings():
    return snapshot_settings(CullingSettings(workflow_version=3),
                             factory_snapshot("automatic"))


def test_hydrate_restores_raw_thumbnail_for_framing(tmp_path):
    a = _record(tmp_path, "a.ARW", t=1_800_000_000.0)
    b = _record(tmp_path, "b.ARW", t=1_800_000_005.0)
    assert not framing_match(a, b)
    service = _FakeThumbnails(_png())
    reclassifier = CachedReclassifier(thumbnail_service=service)
    hydrated = reclassifier._hydrate_analysis_thumbnails([a, b], None, None)
    assert hydrated == {"a.ARW", "b.ARW"}
    assert a.thumbnail_png and b.thumbnail_png
    assert framing_match(a, b)


def test_reclassify_hydrated_matches_thumbnail_present(tmp_path):
    def pair():
        a = _record(tmp_path, "a.ARW", t=1_800_000_000.0)
        b = _record(tmp_path, "b.ARW", t=1_800_000_005.0)
        a.phash = bytes(32)
        b.phash = (2 ** 100 - 1).to_bytes(32, "little")
        b.source_fingerprints[str(b.asset.path)]["sha256"] = "b" * 64
        for record in (a, b):
            record.color_signature = (20., 30., 40., 1., 2., 3.)
            record.sharpness = 10.
        return [a, b]

    present = pair()
    for record in present:
        record.thumbnail_png = _png()
    expected = CachedReclassifier(
        thumbnail_service=_FakeThumbnails(None)).reclassify(present, _settings())
    hydrated = CachedReclassifier(
        thumbnail_service=_FakeThumbnails(_png())).reclassify(pair(), _settings())

    def outcome(records):
        return [(r.decision.auto_keep, tuple(sorted(r.decision.issues)),
                 (r.quality_evidence.get("burst_v3") or {}).get("state"),
                 (r.quality_evidence.get("policy_result") or {}).get("final_action"))
                for r in records]

    assert outcome(hydrated) == outcome(expected)
    # Hydrated thumbnails are working evidence, released after grouping.
    assert all(not r.thumbnail_png for r in hydrated)


def test_cache_miss_decodes_verified_jpg_and_saves(tmp_path):
    path = tmp_path / "c.jpg"
    Image.fromarray(np.random.default_rng(3).integers(
        0, 255, (600, 900, 3), dtype=np.uint8), "RGB").save(path, format="JPEG")
    record = _record(tmp_path, "c.jpg", media="JPG")
    record.source_fingerprints = capture_source_fingerprints((path,))
    service = _FakeThumbnails(None)
    reclassifier = CachedReclassifier(thumbnail_service=service)
    hydrated = reclassifier._hydrate_analysis_thumbnails([record], None, None)
    assert hydrated == {"c.jpg"}
    assert record.thumbnail_png
    assert service.saved and service.saved[0][0] == "c.jpg"


def test_cache_miss_unavailable_is_declared_not_silent(tmp_path):
    record = _record(tmp_path, "missing.ARW")
    service = _FakeThumbnails(None)
    reclassifier = CachedReclassifier(thumbnail_service=service)
    hydrated = reclassifier._hydrate_analysis_thumbnails([record], None, None)
    assert hydrated == set()
    assert not record.thumbnail_png
    assert "REFILTER_THUMBNAIL_EVIDENCE_UNAVAILABLE" in record.diagnostics


def test_source_changed_record_is_not_hydrated(tmp_path):
    record = _record(tmp_path, "a.ARW")
    service = _FakeThumbnails(_png())
    reclassifier = CachedReclassifier(thumbnail_service=service)
    contexts = {"a.ARW": EvidenceContext(source_valid=False)}
    hydrated = reclassifier._hydrate_analysis_thumbnails([record], contexts, None)
    assert hydrated == set()
    assert not record.thumbnail_png
    assert service.calls == []
