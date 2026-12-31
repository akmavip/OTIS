from collections import Counter
from io import BytesIO
from threading import get_ident
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image

from otis_culling.culling import keep_series as ks
from otis_culling.sources.fingerprints import FingerprintCancelled


def records():
    stream = BytesIO()
    Image.new("RGB", (120, 80), "red").save(stream, "PNG")
    return [SimpleNamespace(asset=SimpleNamespace(asset_id=str(i)), quality_evidence={},
                            thumbnail_png=stream.getvalue()) for i in range(20)]


def test_parallel_thumbnail_looks_publish_in_order_and_fallback_on_caller(monkeypatch):
    rows = records()
    rows[5].thumbnail_png = b"bad"
    pixels = ks.Pixels(None)
    coordinator = get_ident()
    original = ks.look_from_rgb
    expected = original(rows[0], pixels.rgb(rows[0]))
    calls = []
    def tracked(row, rgb):
        calls.append(get_ident())
        return original(row, rgb)
    def fallback(row):
        assert get_ident() == coordinator
        assert row is rows[5]
        return None, "look_missing"
    monkeypatch.setattr(ks, "look_from_rgb", tracked)
    monkeypatch.setattr(pixels, "fetch", fallback)
    memo = SimpleNamespace(looks={"0": expected}, stats=Counter())
    result, stats = ks.collect_looks(rows, None, pixels=pixels, memo=memo)
    assert calls and coordinator not in calls
    assert list(result) == [id(r) for r in rows if r is not rows[5]]
    assert stats["look_missing"] == 1 and stats["look_thumbnail"] == 19
    assert memo.stats["look_hits"] == 1 and len(memo.looks) == 19
    for look in result.values():
        np.testing.assert_array_equal(look.background, expected.background)


def test_cancel_does_not_publish_pending_looks():
    memo = SimpleNamespace(looks={}, stats=Counter())
    with pytest.raises(FingerprintCancelled):
        ks.collect_looks(records(), None, lambda: True, memo=memo)
    assert not memo.looks


def test_thread_unavailable_uses_serial_path(monkeypatch):
    from concurrent.futures import ThreadPoolExecutor

    def unavailable(*args, **kwargs):
        raise RuntimeError("thread unavailable")

    monkeypatch.setattr(ThreadPoolExecutor, "submit", unavailable)
    rows = records()
    result, stats = ks.collect_looks(rows, None)
    assert list(result) == [id(r) for r in rows]
    assert stats["look_thumbnail"] == len(rows)


def test_cancellation_between_results_stops_publication():
    memo = SimpleNamespace(looks={}, stats=Counter())
    with pytest.raises(FingerprintCancelled):
        ks.collect_looks(records(), None, lambda: len(memo.looks) == 2, memo=memo)
    assert list(memo.looks) == ["0", "1"]
