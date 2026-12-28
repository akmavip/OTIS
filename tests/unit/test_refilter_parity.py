"""Small deterministic refilter gates. No native UI or user catalog."""
from copy import deepcopy
from dataclasses import replace
import os
import sqlite3

import pytest
from PIL import Image

from otis_culling.core import CullingSettings, PhotoAsset, PhotoDecision
from otis_culling.engine import PhotoAnalysis, finalize_groups
from otis_culling.otis_profiles import FACTORY, ProfileStore, enable_raw_quality_revision, snapshot_settings
from otis_culling.workflows.reclassify import EvidenceContext
from otis_culling.workflows.reclassification_evidence import SourceFamilyScope, source_matches_saved
from otis_culling.sources.fingerprints import capture_source_fingerprints, FingerprintCancelled
from otis_culling.workflows.cancel import CancelToken
from otis_culling.culling import preview_budget as pb


def photo(root, name):
    path = root / name
    Image.new("RGB", (24, 16), "red").save(path)
    asset = PhotoAsset(name, path, root, name)
    return PhotoAnalysis(asset, PhotoDecision(name), status="OK", workflow_version=3,
                         source_fingerprints=capture_source_fingerprints([path]))


def test_snapshot_detects_decision_drift(tmp_path):
    from otis_culling.diagnostics.refilter_parity import decision_snapshot
    rows = [photo(tmp_path, f"{i}.jpg") for i in range(2)]
    for i, row in enumerate(rows):
        row.decision.override = bool(i)
        row.quality_evidence["keep_budget_v6"] = {"series_id": "s1"}
    def snap(items):
        return decision_snapshot(items, CullingSettings())
    before = snap(rows)
    for row in rows:
        row.quality_evidence["keep_budget_v6"]["series_id"] = "s9"
    assert snap(rows) == before
    assert snap(rows[:1]) != before
    with pytest.raises(ValueError):
        snap([rows[0], rows[0]])
    changed = deepcopy(rows)
    for r in changed:
        r.decision.override = not r.decision.override
    assert snap(changed) != before
    for key in ("representative_id", "replacement_asset_id"):
        changed = deepcopy(rows)
        changed[0].quality_evidence["burst_v3"] = {key: "1.jpg"}
        assert snap(changed) != before
    rows[0].decision.reason_codes.append("NEW_REASON")
    assert snap(rows) != before


def test_whole_session_and_subset(tmp_path, monkeypatch):
    row = photo(tmp_path, "a.jpg")
    scope = SourceFamilyScope(tmp_path, None, "JPG_PLUS_RAW", True)
    cancel = CancelToken()
    def whole():
        return scope.matches_all([row], cancel=cancel)
    assert whole()
    raw = tmp_path / "raw"
    raw.mkdir()
    arw = raw / "a.ARW"
    arw.write_bytes(b"raw fixture")
    raw_row = deepcopy(row)
    raw_row.asset = PhotoAsset("a.ARW", arw, raw, "a.ARW", media_type="RAW")
    raw_scope = SourceFamilyScope(None, raw, "RAW_ONLY", True)
    assert raw_scope.matches_all([raw_row], cancel=cancel)
    (raw / "b.ARW").write_bytes(b"added raw")
    assert not raw_scope.matches_all([raw_row], cancel=cancel)
    path = row.asset.path
    data, st = path.read_bytes(), path.stat()
    path.write_bytes(data[:-1] + b"x")
    os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
    assert not source_matches_saved(row)
    path.write_bytes(data)
    new = photo(tmp_path, "b.jpg")
    assert scope.matches([row], cancel=cancel) and not whole()
    path.unlink()
    assert not whole()
    new.asset.path.unlink()
    assert not whole()
    path.write_bytes(data)
    (tmp_path / "a.xmp").write_text("test")
    assert not whole()
    cancel.cancel()
    with pytest.raises(FingerprintCancelled):
        whole()
    from otis_culling.sources.scanner import SourceScanner
    def failed(*args):
        raise OSError()
    monkeypatch.setattr(SourceScanner, "scan", failed)
    cancel = CancelToken()
    assert not whole()


def test_required_evidence_or_explicit_stop(tmp_path, monkeypatch):
    from otis_culling.workflows.reclassify import require_replay_evidence
    row = photo(tmp_path, "a.jpg")
    cfg = CullingSettings(workflow_version=3, decision_policy={"delivery_selector_version": 4})
    with pytest.raises(ValueError):
        require_replay_evidence([row], cfg, {})
    cfg.decision_policy["raw_quality_version"] = 4
    require_replay_evidence([row], cfg, {})
    for error in ("missing_v10", "missing_sface", "missing_group"):
        with pytest.raises(ValueError):
            require_replay_evidence([row], cfg, {error: 1})
    from otis_culling.models.face_identity import IdentityRun
    from otis_culling.culling.lean_pair_v10 import LeanPairEvidence
    from otis_culling.workflows.reclassify import replay_group_verifier
    from otis_culling.models import embeddings
    from types import SimpleNamespace
    db = sqlite3.connect(":memory:")  # Missing auxiliary tables.
    identity = IdentityRun(SimpleNamespace(connection=db), cached_only=True)
    identity.validated_ids = {row.asset.asset_id}
    audit = identity.replay_metrics = {}
    identity.collect(row)
    assert not audit.get("missing_sface")
    row.face_evidence["face_observations"] = [
        dict(validity="VALID", face_id="f1", face_region=[.1, .1, .2, .2])]
    identity.collect(row, requested_face_ids=["f1"])
    assert audit["missing_sface"] == 1
    pair = LeanPairEvidence([row], cfg, identity, 1)
    assert pair.stored_preview(row) is None and audit["missing_v10"] == 1
    db.close()
    monkeypatch.setattr(embeddings, "group_mode", lambda: "dino-clip")
    monkeypatch.setattr(embeddings, "EmbeddingAdapter", lambda path, kind, pca: SimpleNamespace(
        kind=kind, identity=kind))
    verify = replay_group_verifier(audit)
    other = deepcopy(row)
    for item in (row, other):
        item.quality_evidence.update(group_embedding_profile=["dino", "clip"],
                                     group_embedding={"dino": [0.] * 128})
    assert not verify(row, other) and "missing_group" not in audit
    other.quality_evidence.pop("group_embedding")
    assert not verify(row, other) and audit["missing_group"] == 1
    row.diagnostics.append("REFILTER_THUMBNAIL_EVIDENCE_UNAVAILABLE")
    with pytest.raises(ValueError):
        require_replay_evidence([row], cfg, {})


def test_cache_binding_and_expiry(tmp_path, monkeypatch):
    row = photo(tmp_path, "a.jpg")
    row.thumbnail_png = b"input"
    cfg = CullingSettings(workflow_version=3, decision_policy=dict(
        id="NEW", delivery_selector_version=4, raw_quality_version=4,
        shoot_options=dict(enabled=True), keep_budget=dict(enabled=True, version=9)))
    cache = pb.PreviewBudget("run")
    cache.quantity.capture([row], None)
    cache.validated_contexts = {"a.jpg": EvidenceContext()}
    cache.evidence_stamp = ("db",)
    cache.committed = cfg
    cache.bind([row], 7)
    def valid(rows, gen=7, stamp=("db",)):
        return cache.bound_to(rows, gen, stamp)
    assert valid([row])
    assert not valid([row], 8) and not valid([row], stamp=("model_changed",))
    other = deepcopy(row)
    other.decision.revision += 1
    assert not valid([other])
    other = deepcopy(row)
    other.decision.override = True
    assert not valid([other])
    other = deepcopy(row)
    other.face_regions.append((0, 0, 1, 1))
    assert not valid([other])
    other = deepcopy(row)
    other.thumbnail_png = b"different"
    assert not valid([other])
    assert pb.refilter_path(cfg, cfg, verified=False) == "full"
    for change in (dict(id="copy"), dict(name="rename"), dict(extra=True)):
        assert pb.refilter_path(cfg, replace(cfg, decision_policy=dict(cfg.decision_policy, **change)),
                                verified=True) == "full"
    monkeypatch.setattr("otis_culling.culling.quantity_preview.thumbnail_limit", lambda: 0)
    assert not valid([row])


@pytest.mark.parametrize("source", ["RAW_ONLY", "JPG_PLUS_RAW"])
def test_target_profile_matches_fresh_pipeline(tmp_path, monkeypatch, source):
    from otis_culling.diagnostics.refilter_parity import decision_snapshot
    from otis_culling.culling import groups, keep_series
    from tests.test_keep_pose_logic import png
    from otis_culling.domain.settings import KEEP_BUDGET_DEFAULTS_V9

    monkeypatch.setattr(pb, "_model_ready", lambda: True)
    monkeypatch.setenv("OTIS_DINO_WORKERS", "1")
    monkeypatch.setattr(keep_series, "_open_dino", lambda: object())
    calls = []
    original = groups.DuplicateService.apply_groups

    def counted(*args, **kwargs):
        calls.append("groups")
        return original(*args, **kwargs)

    monkeypatch.setattr(groups.DuplicateService, "apply_groups", counted)
    monkeypatch.setattr(keep_series, "_subject_cls", lambda *a: calls.append("dino") or None)
    rows = [photo(tmp_path, f"{i}.jpg") for i in range(3)]
    for i, r in enumerate(rows):
        r.thumbnail_png = png([])
        r.asset = replace(r.asset, media_type="RAW" if source == "RAW_ONLY" else "JPG",
                          capture_clock=dict(version=1, seconds=1700000000. + i * 500, kind="LOCAL"))
        r.quality_evidence.update(variant_observation=dict(version=1, status="MEASURED", people=[]))
        r.sharpness = 30. + i
    ctx = {r.asset.asset_id: EvidenceContext() for r in rows}
    settings = CullingSettings(workflow_version=3, source_mode=source)
    db = sqlite3.connect(":memory:")
    store = ProfileStore(db, settings, enable_shoot_v4=True)
    factory = store.snapshot(FACTORY, "less_review")
    new = store.save(factory, "NEW", copy=True)
    copy_id = store.save(store.snapshot(new, "less_review"), "copy", copy=True)
    cache = pb.PreviewBudget("run")
    current = deepcopy(rows)
    for key, mode, target, cap, expected in (
            (FACTORY, "less_review", 2, 1, "full"), (FACTORY, "less_review", 2, 1, "fit"),
            (FACTORY, "less_review", 1, 1, "fit"), (FACTORY, "less_review", 2, 1, "fit"),
            (FACTORY, "less_review", "range", 1, "fit"),
            (FACTORY, "less_review", "percent", 1, "fit"),
            (FACTORY, "less_review", 2, 2, "quantity"), (new, "less_review", 2, 2, "fit"),
            (copy_id, "less_review", 2, 2, "fit"), (copy_id, "cautious", 2, 2, "full"),
            (copy_id, "cautious", 2, 2, "full")):
        policy = store.snapshot(key, mode)
        policy["keep_budget"] = dict(KEEP_BUDGET_DEFAULTS_V9, enabled=True, fit_mode="count", fit_count=target)
        if isinstance(target, str):
            policy["keep_budget"].update(fit_mode=target, fit_count=2, fit_percent=60,
                                         target_min_percent=30, target_max_percent=70)
        policy["shoot_options"]["solo_cap"] = cap
        if mode == "cautious" and cache.committed.decision_policy.get("cautious_review_version"):
            policy["rules"]["BLUR"]["enabled"] = False
        cfg = enable_raw_quality_revision(snapshot_settings(settings, policy))
        fresh = deepcopy(rows)
        finalize_groups(fresh, cfg)
        from otis_culling.culling.scenes import resolve_manual_choices
        resolve_manual_choices(fresh)
        calls.clear()
        metrics = {}
        result = cache.verified_refilter(current, cfg, 1, ("db",), ctx, None, lambda: False, metrics)
        assert metrics["path"] == expected
        if expected == "fit":
            assert calls == []
        assert decision_snapshot(result, cfg) == decision_snapshot(fresh, cfg)
        for old, updated in zip(current, result):
            profile = updated.quality_evidence["policy_result"]["profile"]
            assert profile["id"] == key and profile["name"] == policy["name"]
            assert profile["version"] == policy["version"]
            updated.decision.revision = old.decision.revision + 1
        current = result
        cache.bind(current, 1)
        cache.committed = cfg

    # A damaged cache with an otherwise matching binding must never be saved.
    assert cache.base
    cache.base[1][0].decision.reason_codes.append("BROKEN_CACHE")
    metrics = {}
    recovered = cache.verified_refilter(current, cfg, 1, ("db",), ctx, None, lambda: False, metrics)
    assert metrics["fallback"] == "decision_mismatch" and metrics["path"] == "full"
    assert decision_snapshot(recovered, cfg) == decision_snapshot(fresh, cfg)
    db.close()


@pytest.mark.parametrize("parallel", [False, True])
def test_sface_replay_distinguishes_no_match_from_missing(tmp_path, monkeypatch, parallel):
    import json
    from types import SimpleNamespace

    import numpy as np

    from otis_culling.diagnostics import timing
    from otis_culling.models.face_identity import IdentityRun, SFaceAdapter
    from otis_culling.workflows.reclassify import require_replay_evidence

    row = photo(tmp_path, "pair.jpg")
    faces = [dict(validity="VALID", face_id=f, face_region=[x, .1, .2, .2])
             for f, x in (("known", .1), ("small", .5))]
    row.face_evidence["face_observations"] = faces
    cfg = CullingSettings(workflow_version=3, decision_policy={
        "delivery_selector_version": 4, "raw_quality_version": 4})
    request = dict(requested_face_ids=["known", "small"], compatible_media=True)
    db = sqlite3.connect(":memory:")
    store = SimpleNamespace(connection=db)
    fresh = IdentityRun(store)
    fresh.workers = 2 if parallel else 1
    # Exercise the actual small-face abstention without loading native models.
    adapter = SFaceAdapter.__new__(SFaceAdapter)
    adapter.failure = None
    fresh.adapter = adapter
    monkeypatch.setattr(fresh, "_worker_adapter", lambda: adapter)
    keys, _ = fresh._lookup(row, ["known"])
    fresh.cache.put_many({keys["known"][0]: np.ones(128)})

    def replay(record):
        cached = IdentityRun(store, cached_only=True)
        audit = cached.replay_metrics = {}
        cached.collect(record, **request)
        require_replay_evidence([record], cfg, audit)
        return audit

    try:
        original = deepcopy(row)
        with timing.capture_events() as events:
            if parallel:
                future = fresh.prefetch(row, **request)
                future.result(timeout=5)
                assert row.quality_evidence == original.quality_evidence
                result = fresh.resolve(future)
            else:
                result = fresh.collect(row, **request)
        assert set(result) == {"known"}
        # The uncached face must be checked against the source on both sides of decoding.
        stages = [name for name, _ in events if name.startswith("SHOOT_SFACE_")]
        assert stages[0] == stages[-1] == "SHOOT_SFACE_SOURCE_VERIFY"
        assert "SHOOT_SFACE_PREVIEW_DECODE" in stages[1:-1]
        row.quality_evidence = json.loads(json.dumps(row.quality_evidence))
        audit = replay(row)
        assert audit["sface_hits"] == 1 and audit["sface_no_match"] == 1
        with pytest.raises(ValueError, match="SFace"):
            replay(original)  # Historical session cannot prove a no-match.
        changed = deepcopy(row)
        changed.face_evidence["face_observations"][1]["face_region"][0] = .6
        with pytest.raises(ValueError, match="SFace"):
            replay(changed)
        db.execute("DELETE FROM face_identity_v9_v1")
        with pytest.raises(ValueError, match="SFace"):
            replay(row)
    finally:
        fresh.close()
        db.close()


def test_sface_replay_rejects_unverified_attempt(tmp_path, monkeypatch):
    from otis_culling.models.face_identity import IdentityRun, SFaceAdapter
    from otis_culling.workflows import reclassification_evidence
    row = photo(tmp_path, "one.jpg")
    row.face_evidence["face_observations"] = [
        dict(face_id="f", validity="VALID", face_region=[.1, .1, .2, .2])]
    request = dict(requested_face_ids=["f"], compatible_media=True)
    fresh = IdentityRun()
    fresh.adapter = SFaceAdapter.__new__(SFaceAdapter)
    fresh.adapter.failure = None
    assert fresh.collect(row, **request) == {}
    cached = IdentityRun(cached_only=True)
    cached.replay_metrics = {}
    cached.collect(row, **request)
    assert cached.replay_metrics["missing_sface"] == 0
    checks = iter([True, False])
    monkeypatch.setattr(reclassification_evidence, "source_matches_saved", lambda *a, **k: next(checks))
    assert fresh.collect(row, **request) == {}
    cached.collect(row, **request)
    assert cached.replay_metrics["missing_sface"] == 1
