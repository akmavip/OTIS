"""Focused source proof, lifetime, metadata and post-publication negatives."""
from copy import deepcopy
import os
from types import SimpleNamespace as NS
from threading import Event

import pytest

from otis_culling.core import PhotoAsset
from otis_culling.sources.fingerprints import capture_source_fingerprints, FingerprintCancelled
from otis_culling.workflows import verified_apply as va
from otis_culling.culling.preview_budget import PreviewBudget
from tests.test_keep_pose_logic import rec


def row_at(path):
    path.write_bytes(b"read only sample")
    return NS(asset=PhotoAsset(path.name, path, path.parent, path.name),
              source_fingerprints=capture_source_fingerprints([path]))


def test_content_not_size_or_mtime(tmp_path):
    row = row_at(tmp_path / "test.ARW")
    path = row.asset.path
    stat = path.stat()
    path.write_bytes(b"x" * stat.st_size)
    os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    released = Event()
    proof = va.SourceProof([row], pin=lambda _: released.set)
    proof.start()
    assert proof.done.wait(5)
    with pytest.raises(ValueError):
        proof.claim(lambda: False, {})
    assert released.is_set() and not proof.covers(row)


def test_companions_and_expiry(tmp_path):
    row = row_at(tmp_path / "test.ARW")
    companion = row_at(tmp_path / "test.xmp")
    row.asset.companions = (companion.asset.path,)
    with pytest.raises(ValueError):
        va.SourceProof([row])
    row.source_fingerprints.update(companion.source_fingerprints)
    released = []
    proof = va.SourceProof([row], pin=lambda p: lambda: released.append(p), lifetime=.1)
    proof.start()
    assert proof.done.wait(5)
    proof.timer.join(2)
    assert set(released) == {row.asset.path, companion.asset.path}
    assert not proof.claim(lambda: False, {}) and not proof.covers(row)


def test_cancel_pending(tmp_path):
    row = row_at(tmp_path / "test.ARW")
    entered, go, released = Event(), Event(), Event()

    def pin(_):
        entered.set()
        go.wait(4)
        return released.set

    proof = va.SourceProof([row], pin=pin)
    proof.start()
    assert entered.wait(2)
    try:
        with pytest.raises(FingerprintCancelled):
            proof.claim(lambda: True, {})
    finally:
        go.set()
    assert proof.done.wait(5) and released.is_set()
    assert not proof.covers(row)


@pytest.mark.skipif(os.name != "nt", reason="Windows source handle")
def test_windows_pin_until_commit(tmp_path):
    rows = [row_at(tmp_path / f"{i}.ARW") for i in range(8)]
    proof = va.SourceProof(rows)
    proof.start()
    try:
        assert proof.done.wait(5)
        metrics = {}
        assert proof.claim(lambda: False, metrics)
        assert metrics["background_ready"] and metrics["hash_files"] == len(rows)
        assert all(proof.covers(r) for r in rows)
        with pytest.raises(PermissionError):
            with rows[0].asset.path.open("r+b"):
                pass
        other = deepcopy(rows[0])
        other.source_fingerprints[str(other.asset.path)]["sha256"] = "0"*64
        assert not proof.covers(other)
    finally:
        proof.close()
    with rows[0].asset.path.open("r+b"):
        pass


def test_keep_only_verified_quantity_inputs():
    r = rec("x", 1)
    clone = deepcopy(r)
    clone.decision.revision += 1
    clone.quality_evidence["keep_budget_v6"] = {"role": "keep"}
    assert va.unchanged_measurements([r], [clone])
    clone.decision.override = False
    assert not va.unchanged_measurements([r], [clone])
    clone.decision.override = None
    clone.quality_evidence["merge_protected"] = True
    assert not va.unchanged_measurements([r], [clone])
    cache = PreviewBudget("one")
    cache.validated_contexts = {"x": object()}
    cache.bind([r], 1)
    old = cache.quantity
    cache.bind([r], 1, preserve_quantity=True)
    assert cache.quantity is old
    cache.bind([r], 2, preserve_quantity=True)
    assert cache.quantity is not old
