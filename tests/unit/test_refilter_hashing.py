"""Exercise real per-file SHA-256 and refilter decisions, without loading Qt."""
from dataclasses import replace
import os
from threading import Barrier, Event, get_ident

import pytest

from otis_culling.core import CullingSettings, PhotoAsset, PhotoDecision
from otis_culling.diagnostics.refilter_parity import decision_snapshot
from otis_culling.diagnostics.timing import perf_run
from otis_culling.engine import PhotoAnalysis
from otis_culling.sources import fingerprints
from otis_culling.workflows import adaptive_prefetch, reclassification_evidence as evidence
from otis_culling.workflows.reclassify import CachedReclassifier


def album(root, count=13):
    rows = []
    for i in range(count):
        path = root / f"{i}.ARW"
        path.write_bytes(bytes([i]) * (16 + i))
        side = path.with_suffix(".xmp")
        side.write_bytes(b"side")
        asset = PhotoAsset(path.name, path, root, path.name, media_type="RAW", companions=(side,))
        rows.append(PhotoAnalysis(asset, PhotoDecision(path.name), status="OK", sharpness=30 + i,
                                  source_fingerprints=fingerprints.capture_source_fingerprints([path, side])))
    return rows


def hardware(monkeypatch, cores):
    budget = adaptive_prefetch.HardwareBudget(16 << 30, 8 << 30, cores, 16) if cores else None
    monkeypatch.setattr(adaptive_prefetch, "hardware_budget", lambda: budget)


def test_raw_refill_while_first_busy_keeps_order_and_decisions(tmp_path, monkeypatch):
    rows = album(tmp_path)
    rows[2].decision.set_manual(True)
    rows[-1].decision.set_manual(False)
    hardware(monkeypatch, None)
    baseline = evidence.build_reclassification_contexts(rows, face_path=None)
    hardware(monkeypatch, 8)
    original = evidence.source_matches_saved
    gate = Barrier(4, timeout=4)
    fifth = Event()
    threads = set()

    def verify(row, **kwargs):
        i = int(row.asset.path.stem)
        threads.add(get_ident())
        if i < 4:
            gate.wait()
        if i == 0:
            assert fifth.wait(4)
        if i == 4:
            fifth.set()
        return original(row, **kwargs)

    monkeypatch.setattr(evidence, "source_matches_saved", verify)
    with perf_run() as counters:
        verified = evidence.build_reclassification_contexts(rows, face_path=None)
    assert list(verified) == [r.asset.asset_id for r in rows]
    assert verified == baseline and all(c.source_valid for c in verified.values())
    assert len(threads) == 4 and get_ident() not in threads
    assert counters.snapshot() == {"hash_calls|purpose=verify": 26, "logical_bytes|purpose=verify": 338}
    settings = CullingSettings(duplicate_sensitivity=0)
    def decisions(contexts):
        updated = CachedReclassifier().reclassify(rows, settings, contexts=contexts)
        return decision_snapshot(updated, settings)
    assert decisions(verified) == decisions(baseline)


@pytest.mark.parametrize("cores,workers", [(None, 2), (4, 2), (14, 4)])
def test_raw_full_content_including_companions(tmp_path, monkeypatch, cores, workers):
    hardware(monkeypatch, cores)
    rows = album(tmp_path)
    for path in (rows[1].asset.path, rows[10].asset.companions[0]):
        st = path.stat()
        path.write_bytes(b"z" * st.st_size)
        os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
    rows[-1].asset.path.unlink()
    metrics = {}
    result = evidence.build_reclassification_contexts(rows, face_path=None, hash_metrics=metrics)
    assert metrics["hash_workers"] == workers
    assert [k for k, c in result.items() if not c.source_valid] == ["1.ARW", "10.ARW", "12.ARW"]


def test_raw_cancellation_stops_queue_and_joins(tmp_path, monkeypatch):
    rows = album(tmp_path, 24)
    hardware(monkeypatch, 8)
    stop = Event()
    active = set()
    started = set()
    original = fingerprints._hash_member

    def read(path, before, digest, should_cancel):
        started.add(path)
        active.add(path)
        try:
            if path == rows[0].asset.path:
                class CancelAfterBlock:
                    def update(self, block):
                        digest.update(block)
                        stop.set()
                return original(path, before, CancelAfterBlock(), should_cancel)
            assert stop.wait(3)
            return original(path, before, digest, should_cancel)
        finally:
            active.remove(path)

    monkeypatch.setattr(fingerprints, "_hash_member", read)
    with pytest.raises(fingerprints.FingerprintCancelled):
        evidence.build_reclassification_contexts(rows, face_path=None, should_cancel=stop.is_set)
    assert not active and rows[0].asset.path in started
    assert started <= {r.asset.path for r in rows[:8]}


def test_proof_and_mixed_sources_stay_on_caller(tmp_path, monkeypatch):
    rows = album(tmp_path)
    hardware(monkeypatch, 8)
    caller = get_ident()
    calls = []
    original = evidence.source_matches_saved

    def verify(row, **kwargs):
        assert get_ident() == caller
        calls.append(row.asset.asset_id)
        return original(row, **kwargs)

    class Proof:
        def covers(self, row):
            assert get_ident() == caller
            return row is not rows[3]

    monkeypatch.setattr(evidence, "source_matches_saved", verify)
    result = evidence.build_reclassification_contexts(rows, face_path=None, source_proof=Proof())
    assert not calls and [k for k, v in result.items() if not v.source_valid] == ["3.ARW"]
    rows[0].asset = replace(rows[0].asset, media_type="JPG")
    result = evidence.build_reclassification_contexts(rows, face_path=None)
    assert calls == list(result)


@pytest.mark.parametrize("cores,refilter,durations,expected", [
    (14, True, [1e-7, 1e-7], [4, 8, 8]),
    # 756 then 1332 bytes, about 7% faster per byte: below the 10% cut.
    (14, True, [1e-7, 1.65e-7], [4, 8, 4]),
    (14, True, [1.0], [4, 4]),
    (8, True, [], [4]),
    (14, False, [], [4]),
])
def test_adaptive_raw_checks_every_member_once(tmp_path, monkeypatch, cores, refilter, durations, expected):
    rows = album(tmp_path, 129)
    hardware(monkeypatch, cores)
    baseline = evidence.build_reclassification_contexts(rows, face_path=None)
    batches = []
    pool = evidence.ThreadPoolExecutor
    def track_pool(*, max_workers, **kwargs):
        batches.append(max_workers)
        return pool(max_workers=max_workers, **kwargs)

    monkeypatch.setattr(evidence, "ThreadPoolExecutor", track_pool)
    ticks = iter(t for duration in durations for t in (0, duration))
    monkeypatch.setattr(evidence, "perf_counter", lambda: next(ticks), raising=False)
    metrics = {}
    with perf_run() as counters:
        result = evidence.build_reclassification_contexts(
            rows, face_path=None, hash_metrics=metrics, refilter=refilter)
    assert batches == expected and metrics["hash_workers"] == expected[-1]
    assert list(result.items()) == list(baseline.items())
    size = sum(fp["size_bytes"] for row in rows for fp in row.source_fingerprints.values())
    assert counters.snapshot() == {"hash_calls|purpose=verify": 258, "logical_bytes|purpose=verify": size}
    settings = CullingSettings(duplicate_sensitivity=0)
    def decisions(contexts):
        return decision_snapshot(CachedReclassifier().reclassify(rows, settings, contexts=contexts), settings)
    assert decisions(result) == decisions(baseline)


def test_adaptive_rejects_stale_and_honors_cancel(tmp_path, monkeypatch):
    rows = album(tmp_path, 128)
    hardware(monkeypatch, 14)
    for i in (24, 47, 48, 127):
        path = rows[i].asset.companions[0] if i % 2 else rows[i].asset.path
        st = path.stat()
        path.write_bytes(b"x" * st.st_size)
        os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
    ticks = iter([0, 1e-7, 0, 1e-8] * 2)
    monkeypatch.setattr(evidence, "perf_counter", lambda: next(ticks), raising=False)
    metrics = {}
    result = evidence.build_reclassification_contexts(rows, face_path=None, hash_metrics=metrics, refilter=True)
    assert metrics["hash_workers"] == 4 and metrics["hash_probe_workers"] == 8
    assert [i for i, ctx in enumerate(result.values()) if not ctx.source_valid] == [24, 47, 48, 127]
    cancel = Event()
    original = evidence.source_matches_saved
    def verify(row, **kwargs):
        if row is rows[24]:
            cancel.set()
        return original(row, **kwargs)
    monkeypatch.setattr(evidence, "source_matches_saved", verify)
    with pytest.raises(fingerprints.FingerprintCancelled):
        evidence.build_reclassification_contexts(rows, face_path=None, refilter=True,
                                                 should_cancel=cancel.is_set)
