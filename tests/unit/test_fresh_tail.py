"""Fresh V10 overlap must preserve directional proof and checkpoint contracts."""
import threading
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace

import pytest

from otis_culling.culling import lean_pair_v10 as pairs
from otis_culling.culling.lean_selector_v10 import apply_shoot_selector_v10
from otis_culling.storage import analysis_checkpoints as checkpoints
from otis_culling.workflows.adaptive_prefetch import RunStrategy
from test_v10_lean_culling import rows4, settings4, V10Identity


def test_checkpoint_does_not_copy_json_trees(tmp_path, monkeypatch):
    row = rows4(tmp_path)[0]
    row.decision.issues.update({"Z", "A"})
    row.decision.restored_override = True
    row.asset = replace(row.asset, preview_roots=("private",), companions=(tmp_path / "a.xmp",))
    before = deepcopy(row)
    legacy = checkpoints.asdict(row)
    legacy.pop("thumbnail_png")
    legacy["asset"].pop("preview_roots")
    legacy["asset"].pop("fast_roots")
    legacy["asset"].update(path=str(row.asset.path), root=str(row.asset.root),
                           companions=[str(path) for path in row.asset.companions])
    legacy["decision"].pop("restored_override")
    legacy["decision"]["issues"] = sorted(row.decision.issues)
    legacy["phash"] = row.phash.hex() if row.phash is not None else None
    expected = checkpoints._json(legacy)
    original = checkpoints.asdict

    def reject_recursive_copy(value):
        assert value is not row
        return original(value)

    monkeypatch.setattr(checkpoints, "asdict", reject_recursive_copy)
    assert checkpoints._encode(row) == expected
    assert row == before and row.decision.restored_override
    restored = checkpoints._decode(expected)
    assert not restored.thumbnail_png and not restored.asset.preview_roots
    assert restored.asset.companions == row.asset.companions
    assert restored.decision.issues == row.decision.issues


def test_fresh_geometry_parallel_same_proofs_and_source_checks(tmp_path, monkeypatch):
    monkeypatch.setenv("OTIS_ORB_CACHE_BYTES", str(128 << 20))
    rows = rows4(tmp_path, 6)
    settings = replace(settings4(), source_mode="RAW_ONLY")
    main = threading.get_ident()
    checks = []
    threads = set()
    proofs = []
    original = pairs.direct_geometry
    stat = pairs.source_stat_matches_saved

    def geometry(*args, **kwargs):
        threads.add(threading.get_ident())
        return original(*args, **kwargs)

    def source(row):
        assert threading.get_ident() == main
        checks.append(row.asset.asset_id)
        return stat(row)

    class Trace:
        def emit(self, *args, **kwargs):
            assert threading.get_ident() == main
            proofs.append((args, kwargs))
        pair_once = emit

    monkeypatch.setattr(pairs, "direct_geometry", geometry)
    monkeypatch.setattr(pairs, "source_stat_matches_saved", source)
    monkeypatch.setattr("otis_culling.workflows.adaptive_prefetch.hardware_budget",
                        lambda: SimpleNamespace(available_bytes=6 << 30, physical_cores=8))

    def run(strategy):
        records = deepcopy(rows)
        checks.clear()
        proofs.clear()
        threads.clear()
        apply_shoot_selector_v10(records, settings, V10Identity(), trace=Trace(), strategy=strategy)
        records[0].quality_evidence["delivery_summary_v9"].pop("elapsed_ms")
        return records, checks.copy(), proofs.copy()

    reference = run(None)
    assert threads == {main} and checks
    assert run(RunStrategy(True, True, parallel_analysis=True)) == reference
    assert threads - {main}


@pytest.mark.parametrize("case", ["memory", "budget", "dependencies", "cached", "thread", "cancel"])
def test_window_guard_and_cleanup(case, tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from itertools import combinations
    from otis_culling.culling.lean_selector_v10 import _ordered_pairs
    from otis_culling.sources.fingerprints import FingerprintCancelled

    rows = rows4(tmp_path, 6)
    settings = replace(settings4(), source_mode="RAW_ONLY")
    evidence = pairs.LeanPairEvidence(rows, settings, V10Identity(), 12)
    evidence.orb_cache_bytes = 128 << 20
    evidence.cached = case == "cached"
    keys = list(combinations(sorted(evidence.rows), 2))[:10]
    sets = {}
    if case == "dependencies":
        sets["legacy"] = rows
        for row in rows:
            row.quality_evidence["burst_v3"] = {"set_id": "legacy"}
    if case == "budget":
        evidence.attempts = 11
    monkeypatch.setattr("otis_culling.workflows.adaptive_prefetch.hardware_budget",
                        lambda: SimpleNamespace(available_bytes=(1 if case == "memory" else 6) << 30,
                                                physical_cores=8))
    if case == "thread":
        def unavailable(*args, **kwargs):
            raise RuntimeError("can't start new thread")
        monkeypatch.setattr(ThreadPoolExecutor, "submit", unavailable)
    elif case == "cancel":
        calls = iter([False, True])
        evidence.cancel = lambda: next(calls, True)
    else:
        monkeypatch.setattr(evidence, "prepare_backgrounds", lambda *_: pytest.fail("unexpected work"))
    it = _ordered_pairs(keys, set(keys), sets, evidence, RunStrategy(True, True, parallel_analysis=True))
    if case == "cancel":
        with pytest.raises(FingerprintCancelled):
            list(it)
    else:
        assert list(it) == keys
    assert not evidence.features and not evidence.geometry
    assert not evidence._prepared_features and not evidence._prepared_geometry
    assert not any(t.name.startswith("otis-orb") for t in threading.enumerate())


def test_abandon_window_stops_geometry(tmp_path, monkeypatch):
    from itertools import combinations
    from otis_culling.culling.lean_selector_v10 import _ordered_pairs

    rows = rows4(tmp_path, 6)
    evidence = pairs.LeanPairEvidence(rows, replace(settings4(), source_mode="RAW_ONLY"), V10Identity(), 12)
    evidence.orb_cache_bytes = 128 << 20
    keys = list(combinations(sorted(evidence.rows), 2))[:10]
    monkeypatch.setattr("otis_culling.workflows.adaptive_prefetch.hardware_budget",
                        lambda: SimpleNamespace(available_bytes=6 << 30, physical_cores=8))
    entered = threading.Event()
    stopped = []

    def geometry(first, second, cancel=None, **kwargs):
        entered.set()
        if cancel is None:
            stopped.append(False)
            return
        for _ in range(100):
            if cancel():
                stopped.append(True)
                return
            threading.Event().wait(.005)
        stopped.append(False)

    monkeypatch.setattr(pairs, "direct_geometry", geometry)
    it = _ordered_pairs(keys, set(keys), {}, evidence, RunStrategy(True, True, parallel_analysis=True))
    assert next(it) == keys[0]
    assert entered.wait(2)
    it.close()
    assert stopped and all(stopped) and len(stopped) <= 4
    assert not evidence._prepared_geometry


@pytest.mark.parametrize("fail_at", [2, 5])
def test_partial_submit_reuses_completed_measurements(tmp_path, monkeypatch, fail_at):
    from concurrent.futures import Future
    from itertools import combinations
    from collections import Counter

    rows = rows4(tmp_path, 3)
    evidence = pairs.LeanPairEvidence(rows, settings4(), V10Identity(), 10)
    counts = Counter()

    class Pool:
        calls = 0

        def submit(self, fn, *args):
            self.calls += 1
            if self.calls == fail_at:
                raise RuntimeError("no worker")
            future = Future()
            future.set_result(fn(*args))
            return future

        def shutdown(self, **kwargs):
            pass

    extract, geometry = pairs.extract_background, pairs.direct_geometry

    def track_extract(row):
        counts[row.asset.asset_id] += 1
        return extract(row)

    def track_geometry(a, b, *args, **kw):
        counts[a.asset_id, b.asset_id] += 1
        return geometry(a, b, *args, **kw)

    monkeypatch.setattr(pairs, "extract_background", track_extract)
    monkeypatch.setattr(pairs, "direct_geometry", track_geometry)
    keys = list(combinations(sorted(evidence.rows), 2))
    assert not evidence.prepare_backgrounds(Pool(), keys)
    for a, b in keys:
        evidence.background_pair(evidence.rows[a], evidence.rows[b])
    assert len(counts) == 6 and set(counts.values()) == {1}
