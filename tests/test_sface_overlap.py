"""Bounded SFace overlap keeps SQLite and publication in coordinator order."""
from hashlib import sha256
from types import SimpleNamespace
import sqlite3

import numpy as np
import pytest

from otis_culling.models.face_identity import IdentityRun, MAX_RUN_VECTORS, MAX_FACES
from otis_culling.storage.identity_cache import identity_key
from otis_culling.workflows import adaptive_prefetch


def row(digest):
    face = dict(face_id="a", validity="VALID", face_region=[.1, .2, .2, .3])
    return SimpleNamespace(status="OK", diagnostics=[], quality_evidence={},
                           asset=SimpleNamespace(path=digest, root="root", pair_conflict=False),
                           face_evidence={"face_observations": [face]},
                           source_fingerprints={digest: {"sha256": digest}})


def test_coordinator_lookup_and_order(monkeypatch):
    monkeypatch.setenv("OTIS_SFACE_WORKERS", "2")
    db = sqlite3.connect(":memory:")
    run = IdentityRun(SimpleNamespace(connection=db))
    record = row("a" * 64)
    key = identity_key(record.asset.path, sha256(b"root").hexdigest(), "a", [.1, .2, .2, .3])
    run.cache.put_many({key: np.ones(128)})
    monkeypatch.setattr(run, "_worker_adapter", lambda: pytest.fail("cache miss on worker"))
    try:
        future = run.prefetch(record, requested_face_ids=["a"])
        assert run.count == 0
        serial = run.collect(record, requested_face_ids=["a"])
        assert run.count == 1
        np.testing.assert_array_equal(run.resolve(future)["a"], serial["a"])
        assert run.count == 2
    finally:
        run.close()
        db.close()
    assert run._pool is None


def test_overlap_limits_and_fallback(monkeypatch):
    monkeypatch.delenv("OTIS_SFACE_WORKERS", raising=False)
    a, b = row("a" * 64), row("b" * 64)
    run = IdentityRun()
    monkeypatch.setattr(adaptive_prefetch, "hardware_budget", lambda: None)
    run.enable_pair_overlap()
    assert not run.can_overlap(a, b)
    hw = SimpleNamespace(physical_cores=4, available_bytes=2**31)
    monkeypatch.setattr(adaptive_prefetch, "hardware_budget", lambda: hw)
    run.enable_pair_overlap()
    assert not run.can_overlap(a, b)
    hw.available_bytes *= 2
    run.enable_pair_overlap()
    assert run.can_overlap(a, b)
    assert not run.can_overlap(a, row("a" * 64))
    run.count = MAX_RUN_VECTORS - 2 * MAX_FACES + 1
    assert not run.can_overlap(a, b)
    cached = IdentityRun(cached_only=True)
    cached.enable_pair_overlap()
    assert not cached.can_overlap(a, b)
    monkeypatch.setenv("OTIS_SFACE_WORKERS", "1")
    serial = IdentityRun()
    serial.enable_pair_overlap()
    assert not serial.can_overlap(a, b)


def test_worker_timeout_is_propagated():
    from concurrent.futures import Future
    future = Future()
    future.set_exception(TimeoutError("worker"))
    with pytest.raises(TimeoutError, match="worker"):
        IdentityRun().resolve(future)


def test_uncached_hashes_twice_and_defers_write(monkeypatch):
    import threading
    from otis_culling import analysis
    from otis_culling.workflows import reclassification_evidence

    monkeypatch.setenv("OTIS_SFACE_WORKERS", "2")
    db = sqlite3.connect(":memory:")
    run = IdentityRun(SimpleNamespace(connection=db))
    record = row("b" * 64)
    calls = []

    def verify(*args, **kwargs):
        calls.append(threading.get_ident())
        return True

    monkeypatch.setattr(reclassification_evidence, "source_matches_saved", verify)
    monkeypatch.setattr(analysis, "load_rgb", lambda path: np.zeros((320, 320, 3), np.uint8))
    adapter = SimpleNamespace(failure=None, vector=lambda rgb, box: np.ones(128))
    monkeypatch.setattr(run, "_worker_adapter", lambda: adapter)
    try:
        future = run.prefetch(record, requested_face_ids=["a"])
        future.result(timeout=5)
        assert len(calls) == 2 and threading.get_ident() not in calls
        assert run.count == 0
        assert db.execute("SELECT count(*) FROM face_identity_v9_v1").fetchone() == (0,)
        assert "a" in run.resolve(future)
        assert run.count == 1
        assert db.execute("SELECT count(*) FROM face_identity_v9_v1").fetchone() == (1,)
    finally:
        run.close()
        db.close()
