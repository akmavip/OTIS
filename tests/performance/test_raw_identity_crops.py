"""Transient SFace inputs must not change the measured crop or source checks."""
from types import SimpleNamespace

import numpy as np
import pytest

from otis_culling.models import face_identity as fi


def record(box):
    return SimpleNamespace(
        status="OK", diagnostics=[], quality_evidence={},
        asset=SimpleNamespace(asset_id="a", path="x.ARW", root="root", media_type="RAW",
                              pair_conflict=False, companions=()),
        source_fingerprints={"x.ARW": {"sha256": "a"*64}},
        face_evidence={"face_observations": [
            dict(face_id="one", validity="VALID", face_region=box)]})


def adapter(seen):
    obj = fi.SFaceAdapter.__new__(fi.SFaceAdapter)
    obj.failure = None
    obj.detector = SimpleNamespace(setInputSize=lambda size: None,
                                   detect=lambda crop: (seen.append(crop.copy()), None))
    return obj


@pytest.mark.parametrize("box", [[.0,.0,.2,.3], [.81,.75,.19,.25], [.2,.2,.35,.3], [.1,.2,.04,.03]])
def test_same_detector_pixels_and_abstention(box):
    rgb = np.random.default_rng(2).integers(256, size=(401,603,3), dtype=np.uint8)
    crops = fi.pack_raw_crops(record(box), rgb)
    assert crops is not None
    image = crops.unpack([box])[tuple(box)]
    a, b = [], []
    for source, log in [(rgb,a), (image,b)]:
        model = adapter(log)
        assert model.vector(source, box) is None and model.no_match
    assert len(a) == len(b)
    if a:
        np.testing.assert_array_equal(a[0], b[0])


def test_bounded_and_source_checked(monkeypatch):
    from otis_culling import analysis
    from otis_culling.workflows import reclassification_evidence as verify

    box = [.1,.2,.2,.3]
    row = record(box)
    rgb = np.zeros((400,600,3), np.uint8)
    item = fi.pack_raw_crops(row, rgb)
    assert item.unpack([[.1,.2,.2,.31]]) is None
    assert fi.pack_raw_crops(record([0,0,1,1]), rgb) is None
    bank = fi.RawCropBank(limit=item.size)
    bank.add(row, item)
    assert bank.get(row) is item
    row.source_fingerprints["x.ARW"]["sha256"] = "b"*64
    assert bank.get(row) is None
    row.asset.asset_id = "b"
    bank.add(row, item)
    assert bank.get(row) is None
    row.asset.asset_id = "a"
    row.source_fingerprints["x.ARW"]["sha256"] = "a"*64
    run = fi.IdentityRun()
    run.crops = bank
    seen, reads, checks = [], [], []
    run.adapter = adapter(seen)
    monkeypatch.setattr(analysis, "load_rgb", lambda p: reads.append(p) or rgb)
    monkeypatch.setattr(verify, "source_matches_saved", lambda *a, **k: checks.append(1) or True)
    run.collect(row, requested_face_ids=["one"], compatible_media=True)
    assert len(seen) == 1 and len(checks) == 2 and not reads
    row.face_evidence["face_observations"][0]["face_region"][0] = .11
    run.collect(row, requested_face_ids=["one"], compatible_media=True)
    assert len(seen) == 2 and len(checks) == 4 and reads == ["x.ARW"]
    monkeypatch.setattr(verify, "source_matches_saved", lambda *a, **k: False)
    run.collect(row, requested_face_ids=["one"], compatible_media=True)
    assert len(seen) == 2 and len(reads) == 1


def test_small_whole_preview_never_sent():
    rgb = np.zeros((240, 320, 3), np.uint8)
    assert fi.pack_raw_crops(record([.15, .15, .7, .7]), rgb) is None


def test_combined_regions_obey_per_image_limit_and_missing_box_falls_back():
    rgb = np.zeros((800, 800, 3), np.uint8)
    first, second = [.1,.1,.2,.2], [.65,.65,.2,.2]
    row = record(first)
    one = fi.pack_raw_crops(row, rgb)
    assert one.unpack([first, second]) is None
    row.face_evidence["face_observations"].append(
        dict(face_id="two", validity="VALID", face_region=second))
    assert fi.pack_raw_crops(row, rgb) is None
    row.asset.media_type = "JPG"
    assert fi.pack_raw_crops(row, rgb[:400, :400]) is None


def test_invalid_tile_falls_back_and_cleanup_releases_run():
    box = [.1, .2, .2, .3]
    row = record(box)
    item = fi.pack_raw_crops(row, np.zeros((400, 600, 3), np.uint8))
    bank = fi.RawCropBank()
    bank.add(row, item)
    item.regions[tuple(box)] = b"truncated"
    assert bank.get(row).unpack([box]) is None
    bank.close()
    assert bank.get(row) is None and not bank.accepting


def test_successful_off_center_match_and_cache(monkeypatch):
    import sqlite3
    from otis_culling import analysis
    from otis_culling.workflows import reclassification_evidence as verify

    row = record([.55, .4, .2, .3])
    rgb = np.random.default_rng(11).integers(256, size=(400,600,3), dtype=np.uint8)
    bank = fi.RawCropBank()
    bank.add(row, fi.pack_raw_crops(row, rgb))
    reads = []
    monkeypatch.setattr(verify, "source_matches_saved", lambda *a, **kw: True)
    monkeypatch.setattr(analysis, "load_rgb", lambda path: reads.append(path) or rgb)
    detection = np.array([[42,42,120,120, 70,70, 112,70, 90,90, 75,116, 105,116, .98]])
    results = []
    for crops in (None, bank):
        db = sqlite3.connect(":memory:")
        run = fi.IdentityRun(SimpleNamespace(connection=db))
        try:
            run.crops = crops
            run.adapter = adapter([])
            run.adapter.detector.detect = lambda crop: (None, detection)
            run.adapter.recognizer = SimpleNamespace(
                alignCrop=lambda crop, det: crop[:112, :112],
                feature=lambda aligned: aligned.ravel()[:128])
            match = run.collect(row, requested_face_ids=["one"], compatible_media=True)
            assert set(match) == {"one"}
            saved = db.execute("SELECT cache_key, vector, digest FROM face_identity_v9_v1").fetchone()
            assert saved is not None
            results.append((match["one"].tobytes(), saved))
        finally:
            run.close()
            db.close()
    assert reads == ["x.ARW"]
    assert results[0] == results[1]
