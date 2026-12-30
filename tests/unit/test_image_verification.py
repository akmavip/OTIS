"""Small isolated V gates. Never open a user catalog or run Qt."""
import hashlib
import os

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
    from otis_culling.sources import verification
    assert verification.VERIFY_KEY == "verification/verify_images"
    from dataclasses import replace
    old = CullingSettings()
    new = replace(old, verify_images=False)
    for session, requested in ((old, False), (new, True)):
        with pytest.raises(ValueError, match="Phân tích"):
            verification.require_same_mode(session, requested)
        verification.require_same_mode(session, not requested)
    assert old.verify_images and not new.verify_images
    from otis_culling.workflows.folder_run import prepare_settings
    for fresh in (False, True):
        run = prepare_settings(new, old, configure=lambda s: s, studio=lambda s: s,
                               fresh=fresh, resume_cached=False)
        assert not run.verify_images and run is not new


def test_source_family_changes(tmp_path, monkeypatch):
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
    from otis_culling.sources import verification
    unsupported = OSError(verification.UNSUPPORTED)
    def unsupported_volume(path):
        raise unsupported
    monkeypatch.setattr(verification, "_check_volume", unsupported_volume)
    with pytest.raises(OSError, match="Xác thực ảnh"):
        capture_source_fingerprints([renamed], fast_roots=roots)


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
    from dataclasses import replace
    old = replace(row, asset=replace(row.asset, fast_roots=(), preview_roots=(str(tmp_path), None)),
                  source_fingerprints=capture_source_fingerprints([row.asset.path]))
    from otis_culling.workflows.stream_analysis import analyze_stream, source_roots
    from otis_culling.diagnostics.refilter_parity import decision_snapshot
    service = ThumbnailService(ThumbnailCache(tmp_path / "thumb"))
    monkeypatch.setattr("otis_culling.engine.ThumbnailService", lambda: service)
    on = CullingSettings(workflow_version=3, recursive_scan=False)
    roots = source_roots(tmp_path, None, on.source_mode)
    reference = decision_snapshot(analyze_stream(roots, on), on)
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
    assert service.get_verified(row).png
    assert service.get_verified(row).cache_hit
    # Try a same-size write during a path-reopening decode. Windows must deny it.
    if os.name == "nt":
        from otis_culling.media import thumbnail_service
        decode = thumbnail_service._decode_display
        def attempt_write(path, size):
            with pytest.raises(PermissionError):
                with path.open("r+b"):
                    pass
            return decode(path, size)
        with monkeypatch.context() as guard:
            guard.setattr(thumbnail_service, "_decode_display", attempt_write)
            assert service.get_verified(row, size=512).png
    assert service.get_verified(old).png and "sha256" in old.source_fingerprints[str(old.asset.path)]
    assert not source_matches_saved(old)
    result = analyze_asset(row.asset, CullingSettings(workflow_version=3, verify_images=False))
    assert result.source_fingerprints == row.source_fingerprints and result.status == "OK"
    from otis_culling.performance.cache_probe import CacheProbe
    from otis_culling.workflows.adaptive_prefetch import prepare_input
    from otis_culling.workflows.reclassify import CachedReclassifier
    from otis_culling.workflows.reclassification_evidence import verified_source_preview
    settings = CullingSettings(workflow_version=3, verify_images=False, recursive_scan=False)
    probe = CacheProbe(None, settings, lambda: False)
    assert probe._hash(row.asset) == row.source_fingerprints
    assert prepare_input(row.asset, (64, 64), 1, lambda: False) is not None
    assert CachedReclassifier()._decode_verified_thumbnail(row, None)
    assert verified_source_preview(row, lambda key: key.encode())[1].startswith(b"fast-v1:")
    rows = analyze_stream(source_roots(tmp_path, None, settings.source_mode), settings)
    assert len(rows) == 2 and all(r.status == "OK" for r in rows)
    actual = decision_snapshot(rows, settings)
    assert reference.keys() == actual.keys() and len(actual) == 2
    for key in actual:
        assert actual[key].pop("source") != reference[key].pop("source")
        assert actual[key] == reference[key]
    from otis_culling.storage.session_catalog import SessionCatalog
    catalog = SessionCatalog(tmp_path / "sessions.db")
    try:
        entry = catalog.record_run(tmp_path, None, source_mode=settings.source_mode, records=rows, settings=settings)
        _, restored, snapshot = catalog.load_run_snapshot(entry.run_id)
        assert not snapshot.verify_images
        with pytest.raises(ValueError, match="Phân tích"):
            catalog.update_run_settings(entry.run_id, on)
        assert not catalog.load_run_snapshot(entry.run_id)[2].verify_images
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


def test_copy_verification_modes(tmp_path, monkeypatch):
    from dataclasses import replace
    from otis_culling.transfers import plan, copy_transaction, windows_locks, copy_manifest
    from otis_culling.transfers.move_transaction import MoveService
    from otis_culling.transfers.recovery import inspect_interrupted_transfer
    from otis_culling.transfers.multi_root_copy import prepare_dual_root_copy, VerifiedMultiRootCopyService
    from otis_culling.transfers.preflight import TransferPreflightError

    source, journal = tmp_path / "in", tmp_path / "journal"
    source.mkdir()
    journal.mkdir()
    row = _photo(source / "a.jpg")
    side = source / "a.xmp"
    side.write_bytes(b"test")
    original = row.asset.path.read_bytes()
    strong = plan.prepare_copy_plan(source, tmp_path / "on", ["a.jpg"])
    assert strong.members[0].sha256_hex == hashlib.sha256(original).hexdigest()
    service = copy_transaction.VerifiedCopyService(journal)
    assert service.commit(strong).status == "COMMITTED"

    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected COPY content hash")

    for module in (plan, copy_transaction, windows_locks):
        monkeypatch.setattr(module, "sha256", forbidden)
    with pytest.raises(AssertionError, match="unexpected COPY"):
        plan.prepare_copy_plan(source, tmp_path / "wrong", ["a.jpg"])

    def prepare(dest):
        return plan.prepare_copy_plan(source, tmp_path / dest, ["a.jpg"], verify_images=False)

    fast = prepare("off")
    assert all(m.sha256_hex is None for m in fast.members)
    outcome = service.commit(fast)
    assert outcome.status == "COMMITTED" and len(outcome.copied) == 2
    assert (fast.dest_root / "a.jpg").read_bytes() == original
    assert (fast.dest_root / "a.xmp").read_bytes() == b"test"
    assert copy_manifest.load(journal, fast.tx_id) == fast
    assert service.commit(fast).status != "COMMITTED"
    with pytest.raises(TransferPreflightError):
        MoveService(journal, tmp_path / "vault")._validate(replace(fast, mode="MOVE"))
    with pytest.raises(TransferPreflightError):
        inspect_interrupted_transfer(fast, journal)
    with pytest.raises(TransferPreflightError):
        with windows_locks.verified_handle(row.asset.path, fast.members[0], remove=True):
            pytest.fail("fast evidence permitted deletion")
    conflict = prepare("conflict")
    conflict.dest_root.mkdir(exist_ok=True)
    target = conflict.dest_root / "a.xmp"
    target.write_bytes(b"evil")
    assert service.commit(conflict).status != "COMMITTED" and target.read_bytes() == b"evil"

    def fail_second(stage, member):
        if stage == "TEMP_WRITTEN" and member.relative_path == "a.xmp":
            raise OSError("simulated interruption")

    partial = prepare("partial")
    broken = copy_transaction.VerifiedCopyService(journal, fault_hook=fail_second)
    assert broken.commit(partial).status == "PARTIAL"
    assert service.commit(partial).status != "COMMITTED"
    assert not (partial.dest_root / "a.xmp").exists()
    raw = tmp_path / "raw"
    raw.mkdir()
    companion = raw / "a.cr2"
    companion.write_bytes(b"raw")
    row.asset.companions = (side, companion)
    dual = prepare_dual_root_copy(source, raw, tmp_path / "dual", [row], verify_images=False)
    result = VerifiedMultiRootCopyService(journal).commit(dual)
    assert result.status == "COMMITTED" and len(result.copied) == 3
    assert (dual.dest_root / "RAW" / "a.cr2").read_bytes() == b"raw"
    assert row.asset.path.read_bytes() == original
    assert MoveService(journal, tmp_path / "vault").inventory()[partial.tx_id][1] == "CONFLICT_NEEDS_USER"
    lost = prepare("lost")
    def drop_published(stage, member):
        if stage == "ITEM_VERIFIED" and member.relative_path == "a.xmp":
            (lost.dest_root / "a.jpg").write_bytes(b"truncated")
    # Only a disposable fixture destination is truncated, never an input.
    assert copy_transaction.VerifiedCopyService(journal, fault_hook=drop_published).commit(lost).status != "COMMITTED"


def test_grid_can_reuse_direct_preview_but_still_rejects_changed_companion(tmp_path):
    from io import BytesIO
    from PIL import Image
    from otis_culling.core import PhotoAsset, PhotoDecision
    from otis_culling.engine import PhotoAnalysis
    from otis_culling.media.thumbnail_cache import ThumbnailCache
    from otis_culling.media.thumbnail_service import ThumbnailService
    from otis_culling.sources.fingerprints import capture_source_fingerprints

    raw, other = tmp_path / "test.arw", tmp_path / "test.jpg"
    raw.write_bytes(b"raw")
    other.write_bytes(b"jpg")
    asset = PhotoAsset("test", raw, tmp_path, raw.name, companions=(other,))
    row = PhotoAnalysis(asset, PhotoDecision("test"))
    row.source_fingerprints = capture_source_fingerprints((raw, other))
    service = ThumbnailService(ThumbnailCache(tmp_path / "cache"))
    stream = BytesIO()
    Image.new("RGB", (50, 40), "green").save(stream, format="PNG")
    primary = row.source_fingerprints[str(raw)]
    service.save_analysis(asset, primary, stream.getvalue(), direct=True)
    result = service.get_verified(row)
    assert result.cache_hit and result.png == stream.getvalue()
    assert service.get_analysis(asset, primary, direct=False) is None
    other.write_bytes(b"different")
    assert service.get_verified(row).diagnostic == "SOURCE_STALE"
