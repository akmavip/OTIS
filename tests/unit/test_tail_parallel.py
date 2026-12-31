"""Round2 đợt 2 pure-logic tests: ORB byte cache, DINO/SFace prefetch order."""
import os
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np


def _row(aid):
    return SimpleNamespace(asset=SimpleNamespace(asset_id=aid), thumbnail_png=b"x")


def _feature(aid, kb=100):
    return SimpleNamespace(asset_id=aid, preview=np.zeros((10, 10, 3), np.uint8),
                           mask=np.zeros((10, 10), np.uint8),
                           descriptors=np.zeros((kb, 32), np.uint8),
                           keypoints=tuple(range(10)))


def test_orb_byte_budget_evicts_lru_and_keeps_missing():
    from otis_culling.culling import lean_pair_v10 as lp
    rows = [_row(str(i)) for i in range(6)]
    with patch.dict(os.environ, {"OTIS_ORB_CACHE_BYTES": "12000"}):
        ev = lp.LeanPairEvidence(rows, SimpleNamespace(), None, 10)
    size = ev._feature_size(_feature("0"))
    assert 3000 < size < 6000
    with patch.object(lp, "extract_background",
                      side_effect=lambda row, png=None: None if row.asset.asset_id == "5" else _feature(row.asset.asset_id)):
        for r in rows:
            ev.feature(r)
        assert ev._feature_bytes_total <= 12000 or len(ev.features) == 1
        assert ev.orb_stats["extracts"] == 6 and ev.orb_stats["evictions"] >= 3
        # Missing evidence stays missing and cached (no re-extract storm).
        assert ev.feature(rows[5]) is None
        assert ev.orb_stats["extracts"] == 6


def test_orb_legacy_64_entries_env_zero():
    from otis_culling.culling import lean_pair_v10 as lp
    rows = [_row(str(i)) for i in range(70)]
    with patch.dict(os.environ, {"OTIS_ORB_CACHE_BYTES": "0"}):
        ev = lp.LeanPairEvidence(rows, SimpleNamespace(), None, 10)
    assert ev.orb_cache_bytes == 0
    with patch.object(lp, "extract_background",
                      side_effect=lambda row, png=None: _feature(row.asset.asset_id)):
        for r in rows:
            ev.feature(r)
    assert len(ev.features) == 64


def test_tail_defaults_auto_budget_and_workers():
    # Owner gate-exception 2026-12-26: 2A+2B default on, auto per machine.
    from otis_culling.culling import keep_series as ks
    from otis_culling.culling import lean_pair_v10 as lp
    with patch.dict(os.environ, {}, clear=False):
        os.environ.pop("OTIS_ORB_CACHE_BYTES", None)
        os.environ.pop("OTIS_DINO_WORKERS", None)
        ev = lp.LeanPairEvidence([_row("0")], SimpleNamespace(), None, 10)
        enc = ks.SubjectEncoder(SimpleNamespace(rgb=lambda r: None))
    assert 0 <= ev.orb_cache_bytes <= 384 * 1024 * 1024
    assert 1 <= enc.workers <= 4
    with patch.dict(os.environ, {"OTIS_DINO_WORKERS": "8"}):
        capped = ks.SubjectEncoder(SimpleNamespace(rgb=lambda r: None))
    assert capped.workers == 4


def test_singleton_pose_never_prefetches_dino():
    from otis_culling.culling import keep_series as ks

    row = _row("only")
    cues = SimpleNamespace(position={id(row): 0})
    requests = []
    encoder = SimpleNamespace(workers=4, prefetch=lambda *args: requests.append(args))
    for decor in (False, True):
        assert ks.pose_groups(cues, [], encoder, True, decor) == []
        assert ks.pose_groups(cues, [row], encoder, True, decor) == [[row]]
        assert not requests


def test_dino_prefetch_reads_stored_preview_on_connection_thread(monkeypatch):
    from io import BytesIO
    from pathlib import Path
    import sqlite3
    from PIL import Image
    from otis_culling.culling import keep_series as ks
    from otis_culling.storage.v10_preview_store import V10PreviewStore, preview_key

    db = sqlite3.connect(":memory:")
    row = _row("cached")
    row.thumbnail_png = b""
    row.asset.path = Path("cached.ARW")
    row.asset.companions = ()
    row.source_fingerprints = {"cached.ARW": {"sha256": "a" * 64}}
    png = BytesIO()
    Image.new("RGB", (64, 64), (11, 24, 33)).save(png, format="PNG")
    store = V10PreviewStore(db, create=True)
    store.put_many({preview_key(row): png.getvalue()})
    monkeypatch.setattr(ks, "_open_dino", lambda *args: object())
    monkeypatch.setattr(ks, "_subject_cls", lambda session, rgb, box: tuple(rgb[0, 0]))
    monkeypatch.setattr(ks, "subject_box", lambda row: (0., 0., 1., 1.))
    monkeypatch.setenv("OTIS_DINO_WORKERS", "2")
    enc = ks.SubjectEncoder(ks.Pixels(db))
    try:
        assert enc.pixels.fetch(row)[1] == "look_preview"
        for kind in ("subject", "layout"):
            enc.prefetch(row, kind)
            get = enc.vector if kind == "subject" else enc.layout
            assert get(row) == (11, 24, 33)
        db.execute("UPDATE v10_preview_v1 SET png_sha256 = 'corrupt'")
        assert enc.pixels.rgb(row) is None
        db.execute("DELETE FROM v10_preview_v1")
        assert enc.pixels.rgb(row) is None
    finally:
        if enc._pool is not None:
            enc._pool.shutdown()
        db.close()


def test_dino_prefetch_resolves_same_value_and_cancel():
    from otis_culling.culling import keep_series as ks
    from otis_culling.sources.fingerprints import FingerprintCancelled
    row = SimpleNamespace(quality_evidence={})
    with patch.dict(os.environ, {"OTIS_DINO_WORKERS": "2"}):
        enc = ks.SubjectEncoder(SimpleNamespace(rgb=lambda r: np.zeros((4, 4, 3), np.uint8)))
    assert enc.workers == 2
    with patch.object(ks, "subject_box", return_value=(0, 0, 1, 1)), \
         patch.object(enc, "_worker_session", return_value=object()), \
         patch.object(ks, "_subject_cls", return_value=np.array([1.0], np.float32)):
        enc.prefetch(row)
        value = enc.vector(row)
    assert value is not None and float(value[0]) == 1.0
    assert enc.stats["subject_encoded"] == 1
    # Cancel while waiting raises instead of returning a stale vector.
    row2 = SimpleNamespace(quality_evidence={})
    enc.should_cancel = lambda: True
    enc.prefetch(row2)
    try:
        enc.vector(row2)
        raise AssertionError("expected cancel")
    except FingerprintCancelled:
        pass


def test_sface_prefetch_workers_and_resolve_cancel():
    from otis_culling.models.face_identity import IdentityRun
    from otis_culling.sources.fingerprints import FingerprintCancelled
    with patch.dict(os.environ, {"OTIS_SFACE_WORKERS": "4"}):
        run = IdentityRun(None)
    assert run.workers == 4
    record = SimpleNamespace(status="OK", asset=SimpleNamespace(pair_conflict=False, path="x", root="r"),
                             quality_evidence={}, diagnostics=[], face_evidence={"face_observations": []},
                             source_fingerprints={})
    future = run.prefetch(record, requested_face_ids=[])
    assert run.resolve(future) == {}
    with patch.dict(os.environ, {"OTIS_SFACE_WORKERS": "1"}):
        legacy = IdentityRun(None)
    assert legacy.prefetch(record) is None
    run.should_cancel = lambda: True
    future = run.prefetch(record, requested_face_ids=[])
    try:
        run.resolve(future)
        raise AssertionError("expected cancel")
    except FingerprintCancelled:
        pass


def test_timing_concurrent_marks_no_corrupt_lines(tmp_path):
    import json, threading
    from otis_culling.diagnostics import timing
    path = tmp_path / "log.jsonl"
    def write(n):
        with timing.run_log(str(path)):
            for i in range(50):
                timing.mark("TEST_EVENT", n=n, i=i, payload="x" * 200)
    threads = [threading.Thread(target=write, args=(n,)) for n in range(8)]
    for t in threads: t.start()
    for t in threads: t.join()
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 400
    for line in lines:
        json.loads(line)


def test_pose_window_crosses_small_series_without_singletons(monkeypatch):
    from otis_culling.culling import keep_series as ks

    rows = list(range(13))
    calls = []
    encoder = SimpleNamespace(workers=4, prefetch=lambda r, k: calls.append((r, k)))
    monkeypatch.setattr(ks, "subject_box", lambda r: None if r % 2 else (0, 0, 1, 1))
    series = [[0, 1], [2], rows[3:]]
    window = ks.pose_window(series, encoder, True)
    assert calls == []
    next(window)
    assert len(calls) == 9
    assert calls[:3] == [(0, "subject"), (1, "layout"), (3, "layout")]
    list(window)
    assert [r for r, _ in calls] == [0, 1, *rows[3:]]
    encoder.workers = 1
    calls.clear()
    list(ks.pose_window(series, encoder, False))
    assert calls == []


def test_shared_pose_window_preserves_groups_and_cached_rows(monkeypatch):
    from otis_culling.culling import keep_series as ks

    rows = [_row(str(i)) for i in range(5)]
    cues = SimpleNamespace(position={id(row): i for i, row in enumerate(rows)})
    series = [rows[:2], rows[2:3], rows[3:]]
    monkeypatch.setenv("OTIS_DINO_WORKERS", "2")
    monkeypatch.setattr(ks, "frame", lambda row: (None, None))
    monkeypatch.setattr(ks, "subject_box", lambda row: None)
    encoder = ks.SubjectEncoder(SimpleNamespace())
    calls = []

    def compute(row, kind):
        calls.append((row.asset.asset_id, kind))
        return np.array([0., 1.] if row is rows[-1] else [1., 0.], np.float32)

    monkeypatch.setattr(encoder, "_compute", compute)
    encoder.cache[("layout", id(rows[0]))] = np.array([1., 0.], np.float32)
    window = ks.pose_window(series, encoder, True)
    try:
        groups = [ks.pose_groups(cues, members, encoder, True, True, window=window)
                  for members in series]
        assert groups == [[rows[:2]], [rows[2:3]], [[rows[3]], [rows[4]]]]
        assert sorted(calls) == [(i, "layout") for i in ("1", "3", "4")]
    finally:
        if encoder._pool is not None:
            encoder._pool.shutdown()
