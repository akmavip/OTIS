"""The deferred writer should never have to scan large payloads for access order."""
from otis_culling.core import CullingSettings
from otis_culling.storage.analysis_checkpoints import AnalysisCheckpointStore


def test_deferred_access_index_and_publish_order(tmp_path):
    with AnalysisCheckpointStore(tmp_path/"checkpoint.db", None, None, CullingSettings(),
                                 "stub", defer_observations=True) as store:
        db = store.connection
        table = "pending_raw_observations"
        for query in ("SELECT MAX(last_access)", "SELECT COUNT(*), SUM(payload_bytes)",
                      "SELECT observation_key, payload_bytes"):
            suffix = " ORDER BY last_access, observation_key" if "observation_key" in query else ""
            plan = list(db.execute(f"EXPLAIN QUERY PLAN {query} FROM {table}{suffix}"))
            assert any("COVERING INDEX" in row[-1] for row in plan), plan
        keys = [f"{i:064x}" for i in range(3)]
        with store.batch_observations(size=2):
            for i in (0, 1, 0, 2):
                assert store._put_observation_payload(keys[i], {"i": i})
        assert not store.has_any_observation()
        assert not store.publish_observations(should_cancel=lambda: True)
        assert not store.has_any_observation()
        assert store.publish_observations()
        assert list(db.execute("SELECT observation_key,last_access FROM raw_observations_v1 "
                               "ORDER BY last_access")) == [(keys[1], 2), (keys[0], 3), (keys[2], 4)]
        assert db.execute("SELECT count(*) FROM sqlite_master WHERE name='pending_raw_access'").fetchone() == (0,)
