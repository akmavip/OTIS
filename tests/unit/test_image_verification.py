"""Small isolated V gates. Never open a user catalog or run Qt."""
import hashlib
import os
from pathlib import Path

import pytest

from otis_culling.core import CullingSettings, PhotoAsset, PhotoDecision
from otis_culling.engine import PhotoAnalysis
from otis_culling.sources.fingerprints import capture_source_fingerprints


def test_verification_settings():
    from otis_culling.domain.settings import validate_settings
    assert getattr(CullingSettings(), "verify_images", None) is True
    assert validate_settings({"verify_images": False}).verify_images is False
    from otis_culling.sources.verification import enabled
    assert all(enabled(x) for x in (None, True, "true", "bad", [], 2))
    assert not any(enabled(x) for x in (False, "false", "0", 0))


def test_source_family_changes(tmp_path):
    source = tmp_path / "a.jpg"
    source.write_bytes(b"abcd")
    strong = capture_source_fingerprints([source])
    assert "sha256" in strong[str(source)]
    roots = (str(tmp_path), None)
    saved = capture_source_fingerprints([source], fast_roots=roots)
    from otis_culling.sources.verification import member_key
    from otis_culling.sources.fingerprints import preview_metadata_matches
    assert preview_metadata_matches([source], saved)
    assert not preview_metadata_matches([], saved)
    fp = saved[str(source)]
    assert "sha256" not in fp and member_key(fp).startswith("fast-v1:")
    source.write_bytes(b"defg")
    os.utime(source, ns=(fp["mtime_ns"],)*2)
    assert preview_metadata_matches([source], saved)  # known limit of metadata
    assert capture_source_fingerprints([source]) != strong
    replacement = tmp_path / "new.jpg"
    replacement.write_bytes(b"abcd")
    os.utime(replacement, ns=(fp["mtime_ns"],)*2)
    replacement.replace(source)
    assert not preview_metadata_matches([source], saved)
    from otis_culling.sources.verification import saved_roots
    broken = dict(fp)
    del broken["kind"]
    with pytest.raises(OSError):
        saved_roots({str(source): broken})
    renamed = source.rename(tmp_path / "renamed.jpg")
    assert not preview_metadata_matches([renamed], saved)
    with pytest.raises(OSError):
        capture_source_fingerprints([renamed], fast_roots=(str(tmp_path / "wrong"), None))


def _photo(path):
    from PIL import Image
    Image.new("RGB", (64, 64), "green").save(path)
    asset = PhotoAsset(path.name, path, path.parent, path.name, fast_roots=(str(path.parent), None))
    row = PhotoAnalysis(asset, PhotoDecision(path.name), phash=b"a"*32, color_signature=(1.,))
    row.source_fingerprints = capture_source_fingerprints([path], fast_roots=asset.fast_roots)
    return row


def test_photo_hash_boundaries(tmp_path, monkeypatch):
    from otis_culling.sources import fingerprints
    from otis_culling.workflows.reclassification_evidence import source_matches_saved
    from otis_culling.workflows.verified_apply import SourceProof
    from otis_culling.culling import variants, pixel_identity, moments, moment_cache, source_detail
    from otis_culling.media.thumbnail_service import ThumbnailService
    from otis_culling.media.thumbnail_cache import ThumbnailCache
    from otis_culling.engine import analyze_asset
    row = _photo(tmp_path / "source.jpg")
    other = _photo(tmp_path / "other.jpg")
    calls = []
    original = fingerprints.sha256

    def spy(*args):
        calls.append("sha")
        return original(*args)

    monkeypatch.setattr(fingerprints, "sha256", spy)
    capture_source_fingerprints([row.asset.path])
    assert calls == ["sha"]
    calls.clear()

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected content hash")

    for module in (fingerprints, pixel_identity, moments, moment_cache, source_detail):
        for name in ("file_digest", "sha256"):
            if hasattr(module, name):
                monkeypatch.setattr(module, name, forbidden)
    with pytest.raises(AssertionError, match="unexpected content"):
        capture_source_fingerprints([row.asset.path])
    monkeypatch.setattr(hashlib, "file_digest", forbidden)
    assert source_matches_saved(row)
    assert variants.compare_variants(row, other).basis == "source"
    assert pixel_identity.exact_primary_rasters(row, other) is True
    assert moment_cache._source_key(row)[0] == row.asset.path
    proof = SourceProof([row])
    proof.start()
    try:
        assert proof.claim(lambda: False, {}) and proof.covers(row)
    finally:
        proof.close()
    service = ThumbnailService(ThumbnailCache(tmp_path / "thumb"))
    assert service.get_verified(row).png
    assert service.get_verified(row).cache_hit
    monkeypatch.setattr("otis_culling.engine.ThumbnailService", lambda: service)
    result = analyze_asset(row.asset, CullingSettings(workflow_version=3, verify_images=False))
    assert result.source_fingerprints == row.source_fingerprints and result.status == "OK"
    from otis_culling.performance.cache_probe import CacheProbe
    from otis_culling.workflows.adaptive_prefetch import prepare_input
    from otis_culling.workflows.reclassify import CachedReclassifier
    from otis_culling.workflows.stream_analysis import analyze_stream, source_roots
    from otis_culling.workflows.reclassification_evidence import verified_source_preview
    settings = CullingSettings(workflow_version=3, verify_images=False, recursive_scan=False)
    probe = CacheProbe(None, settings, lambda: False)
    assert probe._hash(row.asset) == row.source_fingerprints
    assert prepare_input(row.asset, (64, 64), 1, lambda: False) is not None
    assert CachedReclassifier()._decode_verified_thumbnail(row, None)
    assert verified_source_preview(row, lambda key: key.encode())[1].startswith(b"fast-v1:")
    rows = analyze_stream(source_roots(tmp_path, None, settings.source_mode), settings)
    assert len(rows) == 2 and all(r.status == "OK" for r in rows)
    from otis_culling.storage.session_catalog import SessionCatalog
    catalog = SessionCatalog(tmp_path / "sessions.db")
    try:
        entry = catalog.record_run(tmp_path, None, source_mode=settings.source_mode, records=rows, settings=settings)
        _, restored, snapshot = catalog.load_run_snapshot(entry.run_id)
        assert not snapshot.verify_images
        assert all(source_matches_saved(r) for r in restored)
        CachedReclassifier(service)._hydrate_analysis_thumbnails(restored, {}, None)
        assert all(r.thumbnail_png for r in restored)
        with pytest.raises(ValueError):
            catalog.relink(entry.run_id, jpg_root=tmp_path)
    finally:
        catalog.connection.close()
    assert not calls


def test_evidence_namespaces(tmp_path):
    from otis_culling.storage.analysis_checkpoints import AnalysisCheckpointStore
    from otis_culling.storage.identity_cache import identity_key
    from otis_culling.culling.variant_policy import family_status
    from otis_culling.sources.verification import primary_key
    root = tmp_path / "photos"
    root.mkdir()
    a, b = (_photo(root / name) for name in ("a.jpg", "b.jpg"))
    assert family_status(a, b) == "EXACT"
    assert primary_key(a) != primary_key(b)
    assert identity_key(primary_key(a), "root", "face", [0, 0, 1, 1])
    raw = root / "b.raw"
    raw.write_bytes(b"raw")
    b.asset.companions = (raw,)
    b.source_fingerprints = capture_source_fingerprints([b.asset.path, raw], fast_roots=b.asset.fast_roots)
    assert family_status(a, b) == "SOURCE_CONFLICT"
    a.source_fingerprints = capture_source_fingerprints([a.asset.path])
    a.asset.fast_roots = ()
    from otis_culling.storage.observation_cache import observation_key
    from otis_culling.storage.identity_cache import IdentityCache
    from otis_culling.culling.lean_retrieval_v10 import dino_cache_reader
    from otis_culling.models.pilot_assets import REFERENCE_FILES
    from otis_culling.models.embeddings import VERSION
    from otis_culling.storage.review_locks import remember_review_lock
    from otis_culling.sources.verification import ExactFamilies
    signature = dict(raw_schema=1, provider="CPU", models={}, preprocess={}, settings={})
    saved = b.source_fingerprints
    strong = capture_source_fingerprints([b.asset.path, raw])
    assert observation_key(saved, signature, family=[b.asset.path, raw]) != observation_key(
        strong, signature, family=[b.asset.path, raw])
    assert ExactFamilies().key(b)
    index = ExactFamilies()
    for n in range(12):
        sample = _photo(root / f"sample{n}.jpg")
        sample.asset.path.write_bytes(bytes([n])*256)
        sample.source_fingerprints = capture_source_fingerprints([sample.asset.path], fast_roots=sample.asset.fast_roots)
        token = index.key(sample)
    replica = _photo(root / "replica.jpg")
    replica.asset.path.write_bytes(bytes([11])*256)
    replica.source_fingerprints = capture_source_fingerprints([replica.asset.path], fast_roots=replica.asset.fast_roots)
    assert token and index.key(replica) == token
    for i, verify in enumerate((True, False, True)):
        store = AnalysisCheckpointStore(tmp_path / "cp.db", root, None, CullingSettings(verify_images=verify), "CPU")
        try:
            if verify:
                if i == 2:
                    assert store.get(a.asset.asset_id).source_fingerprints == a.source_fingerprints
                else:
                    store.put(a)
                    previous = store.key
            else:
                assert store.key != previous and store.get(a.asset.asset_id) is None
                store.clear()
                model = f"dino/{REFERENCE_FILES['dino'][1]}/{VERSION}/{REFERENCE_FILES['pca'][1]}"
                vector = [1.0] + [0.0]*127
                store.put_vector(primary_key(b), model, vector)
                reader = dino_cache_reader(store)
                assert reader(b) == tuple(vector) and reader(a) is None
                identities = IdentityCache(store.connection)
                key = identity_key(primary_key(b), "root", "face", [0, 0, 1, 1])
                identities.put_many({key: vector})
                assert identities.get(key)[0] == 1
                store.connection.execute("UPDATE face_identity_v9_v1 SET digest='bad'")
                assert identities.get(key) is None
                for proof in (saved, strong):
                    b.source_fingerprints = proof
                    b.decision.override = True
                    remember_review_lock(store.connection, b, (root, None))
                assert store.connection.execute("SELECT count(*) FROM v3_verified_review_locks").fetchone()[0] == 2
        finally:
            store.connection.close()
