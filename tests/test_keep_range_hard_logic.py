"""Non-Qt tests: hard 25-30% range fit (owner 2026-12-25 fix package, part 1)."""
from types import SimpleNamespace

import pytest

from otis_culling.core import policy_disposition
from otis_culling.culling import keep_budget as kb
from otis_culling.culling import keep_series as ks
from otis_culling.domain.settings import KEEP_BUDGET_DEFAULTS_V9 as V9
from tests.test_keep_pose_logic import FakeEncoder, by_sharpness, kept, rec, settings


@pytest.fixture(autouse=True)
def fake_encoder(monkeypatch):
    monkeypatch.setattr(ks, "SubjectEncoder", FakeEncoder)


def row(aid, role, series, *, cause=None, signal=None, sharp=50, pose=None, override=None):
    quality = {"policy_result": {"profile": {"delivery_selector_version": 4}, "rules": []},
               kb.KEY6: dict(version=9, role=role, cause=cause, signal=signal, anchor_id=None,
                             anchor_name=None, series_id=series, pose_id=pose or series + "-p1")}
    return SimpleNamespace(asset=SimpleNamespace(asset_id=aid), sharpness=sharp, status="OK",
                           decision=SimpleNamespace(asset_id=aid, override=override, issues=(), auto_keep=True),
                           quality_evidence=quality)


def reject_row(aid, reason, *, sharp=50, override=None, rules=()):
    quality = {"policy_result": {"profile": {"id": "otis", "mode": "less_review", "policy_version": 1,
                                             "version": 1, "delivery_selector_version": 4},
                                 "action": "reject", "winning": reason, "rules": list(rules)},
               "burst_v3": {}}
    return SimpleNamespace(asset=SimpleNamespace(asset_id=aid), sharpness=sharp, status="OK",
                           decision=SimpleNamespace(asset_id=aid, override=override, issues=(), auto_keep=False),
                           quality_evidence=quality)


def ranked(rows):
    return sorted(rows, key=lambda r: (-r.sharpness, r.asset.asset_id))


def mark(role, cause=None, signal=None, anchor=None, series_id=None, pose_id=None):
    m = kb._marker2(role, cause, signal, anchor, version=9)
    m.update(series_id=series_id, pose_id=pose_id)
    return m


def hard(candidates, records, total):
    return kb._hard_range(candidates, records, total, dict(V9), ranked, mark, lambda: False)


def keeps(rows):
    return sorted(r.asset.asset_id for r in rows
                  if r.quality_evidence.get(kb.KEY6, {}).get("role") not in (None, "reserve"))


def test_excess_cut_to_ceiling_pose_dup_first_table_last():
    # total 100 -> hi 30. 34 keeps: cut 4. Pose-duplicate weakest first, table last.
    rows = [row(f"k{i:02d}", "keep", f"s{i:02d}", sharp=100 - i) for i in range(30)]
    rows += [row("dup1", "keep", "s00", sharp=1), row("dup2", "keep", "s01", sharp=2),
             row("solo", "keep", "s99", sharp=0), row("tbl", "table", "s98", sharp=0)]
    out = hard(rows, rows, 100)
    assert len(keeps(rows)) == 30 and out["range_removed"] == 4 and out["fit_over"] == 0
    assert "tbl" in keeps(rows)                      # table cut last: survives here
    assert "dup1" not in keeps(rows) and "dup2" not in keeps(rows)
    dropped = [r for r in rows if r.quality_evidence[kb.KEY6]["role"] == "reserve"]
    assert all(r.quality_evidence[kb.KEY6]["cause"] == "RANGE" for r in dropped)


def test_range_trimming_scores_static_warnings_at_most_once(monkeypatch):
    calls = []
    original = kb._fit_warnings
    def count(r):
        calls.append(r.asset.asset_id)
        return original(r)
    monkeypatch.setattr(kb, "_fit_warnings", count)
    rows = [row(str(i), "keep", str(i // 3), sharp=i) for i in range(40)]
    hard(rows, rows, 40)
    assert len(keeps(rows)) == 12
    assert len(calls) == len(set(calls))


def test_excess_never_cuts_manual_and_reports_series_table_lost():
    rows = [row("man", "protected", "s0", sharp=0, override=True)]
    rows += [row(f"k{i}", "keep", f"s{i+1}", sharp=50 - i) for i in range(5)]
    rows += [row("tbl", "table", "s9", sharp=0)]
    out = hard(rows, rows, 6)                        # hi = 1: cut all droppable, manual stays
    assert keeps(rows) == ["man"] and out["fit_over"] == 0
    assert out["range_table_lost"] == 1 and out["range_series_lost"] >= 3


def test_shortage_promotes_reserve_then_redundant_reject_not_severe_or_review():
    # total 100 -> lo 25. 20 keeps + 3 reserves + rejects: need 5 more.
    rows = [row(f"k{i:02d}", "keep", f"s{i:02d}", sharp=90) for i in range(20)]
    rows += [row("r1", "reserve", "s00", cause="POSE", sharp=80),
             row("r2", "reserve", "s01", cause="MOMENT", sharp=70),
             row("r3", "reserve", "s02", cause="SIMILAR", signal="REPRESENTATIVE", sharp=60)]
    extra = [reject_row("same1", "SAME_MOMENT", sharp=95),
             reject_row("same2", "SAME_MOMENT", sharp=85),
             reject_row("blur", "BLUR", sharp=99),
             reject_row("eyes", "EYES_CLOSED", sharp=98),
             reject_row("manrej", "SAME_MOMENT", sharp=97, override=False)]
    out = hard(rows, rows + extra, 100)
    assert out["range_added"] == 5 and out["fit_short"] == 0
    promoted = {r.asset.asset_id for r in extra
                if policy_disposition(r.status, r.decision, r.quality_evidence)[0] == "keep"}
    assert promoted == {"same1", "same2"}


def test_shortage_reports_short_when_only_severe_left():
    rows = [row("k1", "keep", "s1")]
    extra = [reject_row("blur", "BLUR"), reject_row("eyes", "EYES_CLOSED")]
    out = hard(rows, rows + extra, 100)
    assert out["range_added"] == 0 and out["fit_short"] == 24


def test_through_apply_range_hard_and_refilter_deterministic():
    rows = [rec(f"p{i}", i * 3600, sharp=100 - i) for i in range(20)]  # far apart: many series
    summary = kb.apply_keep_budget(rows, settings(V9), rank=by_sharpness)
    assert summary["fit_mode"] == "range"
    assert len(kept(rows)) == 6                       # floor(30% * 20)
    first = kept(rows)
    summary2 = kb.apply_keep_budget(rows, settings(V9), rank=by_sharpness)  # refilter, stored evidence
    assert kept(rows) == first and summary2["keep_after"] == 6
    assert "25" in kb.budget_status(rows)


def test_range_off_keeps_content_behaviour():
    rows = [rec(f"p{i}", i * 3600, sharp=100 - i) for i in range(20)]
    summary = kb.apply_keep_budget(rows, settings(V9, fit_mode="content"), rank=by_sharpness)
    assert "range_removed" not in summary or summary.get("range_removed") in (0, None)
