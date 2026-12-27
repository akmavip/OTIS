"""Exercise the commit boundary with an isolated catalog and path-free receipts."""
from copy import deepcopy
import json
import pytest

from otis_culling.core import CullingSettings
from otis_culling.diagnostics.refilter_parity import decision_snapshot
from otis_culling.diagnostics.timing import mark_committed
from otis_culling.storage.session_catalog import SessionCatalog
from otis_culling.storage.transactions import atomic_write
from otis_culling.sources.fingerprints import FingerprintCancelled
from tests.integration.test_reclassification_snapshot_persistence import sample_record


def test_commit_reopen_and_cancel(tmp_path, monkeypatch):
    monkeypatch.setenv("OTIS_REFILTER_QA", "1")
    source = tmp_path / "private-source"
    source.mkdir()
    rows = [sample_record(source, name) for name in ("a", "b")]
    rows[0].decision.set_manual(True)
    rows[1].quality_evidence["merge_protected"] = True
    from otis_culling.otis_profiles import (factory_snapshot, snapshot_settings,
                                            enable_raw_quality_revision)
    settings = enable_raw_quality_revision(snapshot_settings(
        CullingSettings(workflow_version=3), factory_snapshot("less_review")))
    db = SessionCatalog(tmp_path / "store" / "sessions.db")
    try:
        entry = db.record_run(source, None, source_mode="JPG_PLUS_RAW", records=rows, settings=settings)
        run = entry.run_id

        def commit(kind, cancel=False):
            before = db.load_run(run)
            updated = deepcopy(before)
            for row in updated:
                row.decision.revision += 1
            with atomic_write(db.connection):
                db.update_decisions(run, updated, expected_revisions={
                    r.asset.asset_id: r.decision.revision for r in before}, persist_analysis=True)
                db.update_run_settings(run, settings)
                if cancel:
                    raise FingerprintCancelled()
            mark_committed(tmp_path / "receipt.jsonl", kind=kind, run_id=run, generation=2,
                           trace_id=kind, records=updated, settings=settings)
            assert decision_snapshot(db.load_run(run), settings) == decision_snapshot(updated, settings)
            return updated

        first = commit("refilter")
        receipt = tmp_path / "refilter-parity-refilter.json"
        data = receipt.read_bytes()
        assert b"private-source" not in data and len(json.loads(data)["photos"]) == 2
        with pytest.raises(FingerprintCancelled):
            commit("aborted", True)
        assert not (tmp_path / "refilter-parity-aborted.json").exists()
        assert [r.decision.revision for r in db.load_run(run)] == [r.decision.revision for r in first]
        commit("apply")
        assert receipt.read_bytes() == data
        assert json.loads((tmp_path / "refilter-parity-apply.json").read_bytes())["photos"] == json.loads(data)["photos"]
        db.close()
        db = SessionCatalog(tmp_path / "store" / "sessions.db")
        saved, reopened, restored = db.load_run_snapshot(run)
        assert saved.kept == entry.kept and restored == settings
        assert reopened[0].decision.override and reopened[1].quality_evidence["merge_protected"]
    finally:
        db.close()
