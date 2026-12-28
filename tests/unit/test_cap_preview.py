"""Compare direct V10 selections and freshly signed witnesses, without Qt or photo files."""
from copy import deepcopy
from itertools import combinations
from types import SimpleNamespace as NS

import pytest

from otis_culling.culling import lean_selector_v10 as v, preview_budget as pb
from otis_culling.workflows import reclassification_evidence as ev
from tests.test_keep_pose_logic import rec, settings
from otis_culling.domain.settings import KEEP_BUDGET_DEFAULTS_V9


def config():
    s = settings(KEEP_BUDGET_DEFAULTS_V9)
    s.decision_policy["shoot_options"] = dict.fromkeys(pb.CAPS, 1)
    s.decision_policy["shoot_options"].update(enabled=True, context_gap_s=30, context_max_span_s=180)
    return s


@pytest.mark.parametrize("people,cap", [(1,"solo_cap"), (2,"duo_cap"), (3,"group_cap"), (0,"static_cap")])
def test_cached_v10_reselects_and_resigns(people, cap, monkeypatch):
    ids = list("abcd")
    identity = NS(cached_only=True, validated_ids=set(ids))
    cfg = config()
    cache = pb.PreviewBudget("one")
    cache.quantity_config = pb.quantity_settings(cfg)
    pairs = list(combinations(ids, 2))
    retrieval = NS(pairs=pairs, deep_pairs=pairs, local_pairs=set(pairs), global_pairs=set(),
                   eligible_count=4, score_ops=6, dino_count=4)
    calls = []
    monkeypatch.setattr(v, "retrieve", lambda *args: calls.append(True) or retrieval)
    monkeypatch.setattr(v, "shoot_options", lambda policy: policy["shoot_options"])
    monkeypatch.setattr(v, "raw_quality_revision_enabled", lambda _: False)
    monkeypatch.setattr(v, "valid_source", lambda _: True)
    monkeypatch.setattr(v, "rank_editorial", lambda *args: ids if people else [])
    monkeypatch.setattr(v.LeanPairEvidence, "source", lambda *args, **kw: True)
    monkeypatch.setattr(v.LeanPairEvidence, "subject_view",
                        lambda *args: NS(static=not people, intended_ids=range(people)))

    def measure(self, a, b):
        key = tuple(sorted((a.asset.asset_id, b.asset.asset_id)))
        self.geometry[key] = NS(state="SAME")
        self.rosters[key] = NS(state="STATIC_OBSERVED" if not people else "COMPLETE_OBSERVED",
                               count_state="SAME", physical_route="test")
        return NS(state="ALTERNATIVE", reason="direct", content_basis="test")

    monkeypatch.setattr(v.LeanPairEvidence, "_editorial", measure)
    rows = [rec(k, i, people=people, sharp=100-i) for i, k in enumerate(ids)]
    for row in rows:
        row.asset.companions = ()
        row.source_fingerprints = {str(row.asset.path): {"sha256": "a"*64}}

    def select(active):
        current = deepcopy(rows)
        for row in current:
            profile = row.quality_evidence["policy_result"]["profile"]
            profile.update(version=cfg.decision_policy["version"],
                           shoot_options=cfg.decision_policy["shoot_options"].copy())
        with pb.preview_scope(active):
            v.apply_shoot_selector_v10(current, cfg, identity)
        return {r.asset.asset_id: r.quality_evidence.get(v.KEY) for r in current}

    first = select(cache)
    assert len(calls) == 1 and first["b"]["replacement_asset_id"] == "a"
    for limit in (3, 2, 4, 1):
        cfg.decision_policy["shoot_options"][cap] = limit
        calls.clear()
        actual = select(cache)
        assert cache.ranking_hit and not calls
        assert actual == select(None)
        assert sum(bool(m and m.get("replacement_asset_id")) for m in actual.values()) == 4-limit
    cfg.decision_policy["version"] += 1
    calls.clear()
    after_save = select(cache)
    assert not calls and after_save == select(None)
    assert after_save["b"]["proof"]["signatures"] != first["b"]["proof"]["signatures"]
    rows[0].sharpness = 2
    calls.clear()
    select(cache)
    assert calls


def test_quantity_guards(monkeypatch):
    cfg = config()
    cache = pb.PreviewBudget("one")
    cache.quantity_config = pb.quantity_settings(cfg)
    cache.validated_contexts = {"a": object()}
    rows = [rec("a", 0)]
    cache.bind(rows, 2)
    scope = NS(matches=lambda records, cancel: True)
    cancel = NS(is_cancelled=lambda: False)
    monkeypatch.setattr(ev, "source_stat_matches_saved", lambda r: True)
    cfg.decision_policy["shoot_options"]["group_cap"] = 3
    cfg.decision_policy["keep_budget"].update(pose_cap=2, decor_layout=False, enabled=False)
    def hit():
        return cache.quantity_contexts(rows, 2, cfg, scope, cancel, {})
    assert hit() is cache.validated_contexts
    cfg.decision_policy["shoot_options"]["context_gap_s"] = 21
    assert hit() is None
    cfg.decision_policy["shoot_options"]["context_gap_s"] = 30
    rows[0].decision.override = True
    assert hit() is None
    rows[0].decision.override = None
    monkeypatch.setattr(ev, "source_stat_matches_saved", lambda r: False)
    assert hit() is None


def test_empty_wal_is_not_a_new_revision(tmp_path, monkeypatch):
    from otis_culling.models import installed
    monkeypatch.setattr(installed, "model_directory", lambda: tmp_path)
    db = tmp_path / "test.db"
    db.write_bytes(b"db")
    stamp = pb.evidence_stamp(db)
    wal = tmp_path / "test.db-wal"
    wal.touch()
    assert pb.evidence_stamp(db) == stamp
    wal.write_bytes(b"frame")
    assert pb.evidence_stamp(db) != stamp
    wal.write_bytes(b"")
    db.write_bytes(b"changed")
    assert pb.evidence_stamp(db) != stamp


def test_scene_cache_detaches_and_guards_inputs():
    cfg = config()
    cache = pb.PreviewBudget("one")
    cache.quantity_config = pb.quantity_settings(cfg)
    source = rec("a", 0)
    service = NS(verify_ambiguous=None)
    calls = []

    def run():
        row = deepcopy(source)

        def compute():
            calls.append(True)
            row.quality_evidence["policy_result"]["profile"] = deepcopy(cfg.decision_policy)
            row.decision.group_id = "scene"
            return ("scene",)

        with pb.preview_scope(cache):
            assert pb.preview_scenes([row], cfg, service, compute) == ("scene",)
        return row

    first = run()
    assert not cache.scenes[1][0].thumbnail_png
    first.decision.group_id = "changed"
    cfg.decision_policy["shoot_options"]["solo_cap"] = 4
    second = run()
    assert cache.scene_hit and len(calls) == 1
    assert second.decision.group_id == "scene"
    assert second.quality_evidence["policy_result"]["profile"]["shoot_options"]["solo_cap"] == 4
    assert second.thumbnail_png == source.thumbnail_png
    source.decision.override = True
    run()
    source.thumbnail_png = b"changed"
    run()
    assert len(calls) == 3
