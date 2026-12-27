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
