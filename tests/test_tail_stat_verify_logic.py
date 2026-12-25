"""Non-Qt tests: serial-tail cut (owner 2026-12-25 fix package, part 3).

Final verify and delivery source checks use size+mtime against the
fingerprints hashed earlier in the same run; any size/mtime/family change
falls back to a full SHA-256 capture, so a source changed mid-run is still
detected.
"""
import inspect
import os
from types import SimpleNamespace

from otis_culling import engine
from otis_culling.sources.fingerprints import capture_source_fingerprints
from otis_culling.workflows.reclassification_evidence import source_stat_matches_saved


def _record(path, fingerprints):
    return SimpleNamespace(asset=SimpleNamespace(path=path, companions=()),
                           source_fingerprints=fingerprints)


def test_stat_match_unchanged_and_detects_change(tmp_path):
    f = tmp_path / "a.ARW"
    f.write_bytes(b"x" * 1000)
    saved = capture_source_fingerprints([f])
    assert source_stat_matches_saved(_record(f, saved)) is True
    f.write_bytes(b"y" * 1001)                       # size changed
    assert source_stat_matches_saved(_record(f, saved)) is False
    f.write_bytes(b"y" * 1000)                       # same size, mtime changed
    st = f.stat()
    os.utime(f, ns=(st.st_atime_ns, st.st_mtime_ns + 1_000_000))
    assert source_stat_matches_saved(_record(f, saved)) is False
    assert source_stat_matches_saved(_record(f, {})) is False
    assert source_stat_matches_saved(_record(tmp_path / "gone.ARW", saved)) is False


def test_analyze_asset_accepts_stat_verify_prior():
    assert "stat_verify_prior" in inspect.signature(engine.analyze_asset).parameters


def test_final_pass_uses_stat_verify():
    import pathlib
    src = pathlib.Path(engine.__file__).parent / "workflows" / "stream_analysis.py"
    assert "stat_verify_prior=final" in src.read_text(encoding="utf-8")
