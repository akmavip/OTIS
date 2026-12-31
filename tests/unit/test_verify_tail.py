"""Final-pass latency contracts. No models or user data required."""
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from types import SimpleNamespace
import json
import threading

import pytest

from otis_culling.culling import keep_series as ks
from otis_culling.diagnostics import timing


def test_one_log_handle_visible_immediately_and_closed_on_error(tmp_path, monkeypatch):
    path = tmp_path / "run.jsonl"
    opened = []

    def observed(*args, **kwargs):
        handle = open(*args, **kwargs)
        opened.append(handle)
        return handle

    monkeypatch.setattr(timing, "open", observed, raising=False)
    with pytest.raises(RuntimeError):
        with timing.run_log(path):
            timing.mark("A")
            assert b'"A"' in path.read_bytes()
            ctx = copy_context()
            with ThreadPoolExecutor(1) as pool:
                pool.submit(ctx.run, timing.mark, "B").result()
            with timing.run_log(tmp_path / "other.jsonl"):
                timing.mark("C")
            timing.mark("D")
            raise RuntimeError()
    assert len(opened) == 2 and all(f.closed for f in opened)
    ctx.run(timing.mark, "LATE")
    assert [json.loads(line)["event"] for line in path.read_bytes().splitlines()] == ["A", "B", "D", "LATE"]
    assert opened[-1].closed


def test_log_failure_does_not_block_recovery(tmp_path):
    path = tmp_path / "later" / "run.jsonl"
    with timing.run_log(path):
        timing.mark("NO_DIRECTORY")
        path.parent.mkdir()
        timing.mark("RECOVERED")
    assert json.loads(path.read_bytes())["event"] == "RECOVERED"


def test_final_fast_prior_uses_only_pinned_before_after(tmp_path, monkeypatch):
    from otis_culling.core import CullingSettings, PhotoAsset, PhotoDecision
    from otis_culling.engine import PhotoAnalysis, analyze_asset
    from otis_culling.sources import verification
    path = tmp_path / "frame.jpg"
    path.write_bytes(b"pinned")
    roots = (str(tmp_path), None)
    asset = PhotoAsset("k", path, tmp_path, path.name, fast_roots=roots)
    saved = verification.capture_fast([path], roots)
    prior = PhotoAnalysis(asset, PhotoDecision("k"), thumbnail_png=b"preview", source_fingerprints=saved)
    prior.quality_evidence["samples"] = [{"pixels": [1, 2]}]
    original = verification.capture_fast
    calls = []
    def capture(*args, **kwargs):
        result = original(*args, **kwargs)
        calls.append(result)
        return result
    monkeypatch.setattr(verification, "capture_fast", capture)
    opts = CullingSettings(workflow_version=2, verify_images=False)
    def run():
        return analyze_asset(asset, opts, prior=prior, stat_verify_prior=True)
    result = run()
    assert calls == [saved, saved]
    assert result.status == "OK" and result.source_fingerprints == saved
    result.quality_evidence["samples"][0]["pixels"].append(3)
    assert prior.quality_evidence["samples"][0]["pixels"] == [1, 2]
    calls.clear()
    def swap(*args, **kwargs):
        value = capture(*args, **kwargs)
        if len(calls) == 2:
            value[str(path)]["file_id"] += 1
        return value
    monkeypatch.setattr(verification, "capture_fast", swap)
    with pytest.raises(ValueError, match=verification.CHANGED):
        run()


@pytest.mark.parametrize("physical,logical,ram,override,expected", [
    (14, 28, 6, None, 8), (6, 12, 6, None, 2), (14, 28, 3, None, 2),
    (14, 28, 6, "2", 2), (None, 32, 6, None, 4)])
def test_dino_shared_cpu_only_with_headroom(monkeypatch, physical, logical, ram, override, expected):
    import psutil
    monkeypatch.delenv("OTIS_DINO_WORKERS", raising=False)
    if override:
        monkeypatch.setenv("OTIS_DINO_WORKERS", override)
    monkeypatch.setattr(psutil, "cpu_count", lambda logical=True, n=logical: n if logical else physical)
    monkeypatch.setattr(psutil, "virtual_memory", lambda: SimpleNamespace(available=ram << 30, total=16 << 30))
    calls = []
    def load(threads):
        calls.append(threads)
        return object()
    monkeypatch.setattr(ks, "_open_dino", load)
    encoder = ks.SubjectEncoder(ks.Pixels(None))
    encoder.enable_shared_cpu()
    assert encoder.workers == expected
    if expected == 8:
        row = SimpleNamespace(thumbnail_png=b"x")
        encoder.prefetch(row, "layout")
        encoder.layout(row)
        encoder._pool.shutdown()
        barrier = threading.Barrier(8)
        def start(_):
            barrier.wait(timeout=5)
            return encoder._worker_session()
        with ThreadPoolExecutor(8) as pool:
            sessions = list(pool.map(start, range(8)))
        assert calls == [8] and all(s is sessions[0] for s in sessions)


@pytest.mark.parametrize("failure", ["shared_session", "thread_start"])
def test_dino_prefetch_failure_preserves_layout(monkeypatch, failure):
    import psutil
    monkeypatch.delenv("OTIS_DINO_WORKERS", raising=False)
    monkeypatch.setattr(psutil, "cpu_count", lambda logical=True: 24 if logical else 12)
    monkeypatch.setattr(psutil, "virtual_memory", lambda: SimpleNamespace(available=6 << 30, total=16 << 30))
    calls = []
    def load(threads=1):
        calls.append(threads)
        if failure == "shared_session" and threads == 8:
            raise RuntimeError("shared session unavailable")
        return object()
    monkeypatch.setattr(ks, "_open_dino", load)
    monkeypatch.setattr(ks, "_subject_cls", lambda session, rgb, box: rgb)
    encoder = ks.SubjectEncoder(SimpleNamespace(rgb=lambda row: row.thumbnail_png))
    encoder.enable_shared_cpu()
    assert encoder.workers == 8
    rows = [SimpleNamespace(thumbnail_png=bytes([i])) for i in range(3)]
    try:
        encoder.prefetch(rows[0], "layout")
        if failure == "thread_start":
            def fail(*args, **kwargs):
                raise RuntimeError("can't start new thread")
            monkeypatch.setattr(ThreadPoolExecutor, "submit", fail)
        for row in rows[1:]:
            encoder.prefetch(row, "layout")
        assert [encoder.layout(row) for row in rows] == [row.thumbnail_png for row in rows]
        assert encoder.stats["layout_encoded"] == 3
        assert not encoder._futures
        assert calls[0] == 8
        if failure == "shared_session":
            assert encoder.workers == 4 and all(n <= 4 for n in calls[1:])
        else:
            assert encoder.workers == 1 and calls == [8]
    finally:
        if encoder._pool is not None:
            encoder._pool.shutdown()
