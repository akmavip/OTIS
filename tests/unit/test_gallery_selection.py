from copy import deepcopy
from pathlib import Path

from otis_culling.core import PhotoAsset, PhotoDecision
from otis_culling.desktop.review_filters import (
    BATCH_ACTIONS, MaskHistory, ReviewFilterIndex, VARIANT_KEY,
    eligible_keep_ids, select_export_records,
)
from otis_culling.engine import PhotoAnalysis


def test_gallery_batch_actions():
    assert BATCH_ACTIONS == {
        "ALL": ("keep", "reject", "variants"),
        "KEEP": ("reject", "variants"),
        "REVIEW": ("keep", "reject"),
        "REJECT": ("keep",),
        "RESERVE": ("keep",),
    }


def test_disjoint_selection_history():
    from otis_culling.desktop.review_filters import batch_variant_mask

    def photo(aid, state="VARIANT", override=None):
        root = Path("synthetic")
        asset = PhotoAsset(aid, root / (aid + ".jpg"), root, aid + ".jpg")
        return PhotoAnalysis(asset, PhotoDecision(aid, override=override), workflow_version=3,
                             quality_evidence={"burst_v3": {"state": state}})

    rows = [photo("a", override=True), photo("b"), photo("c"), photo("d"),
            photo("plain", state=""), photo("reject", override=False), photo("review", state="REVIEW")]
    original = deepcopy(rows)
    index = ReviewFilterIndex()
    for row in rows:
        index.update(row)
    before = frozenset({"BLUR", "variant:c"})
    selected = frozenset({"a", "d", "plain", "reject", "review"})
    after = batch_variant_mask(index, "ALL", selected, before)
    assert after == {"BLUR", "variant:c", "variant:a", "variant:d"}
    assert batch_variant_mask(index, "KEEP", {"a", "d"}, before) == after
    assert eligible_keep_ids(index, before) == {"a", "b", "d", "plain"}
    assert eligible_keep_ids(index, after) == {"b", "plain"}
    assert [r.asset.asset_id for r in select_export_records(
        rows, keep=True, excluded_keys=after, expected_keep_ids={"b", "plain"}
    )] == ["b", "plain"]
    assert rows == original
    for tab in ("REJECT", "REVIEW", "RESERVE"):
        assert batch_variant_mask(index, tab, selected, before) == before
    for ids in ({"a"}, {"plain", "reject", "review"}, {"plain", "c"}, {"a", "missing"}):
        assert batch_variant_mask(index, "ALL", ids, before) == before
    assert batch_variant_mask(None, "ALL", selected, before) == before
    assert batch_variant_mask(index, "ALL", selected, {VARIANT_KEY}) == {VARIANT_KEY}
    assert batch_variant_mask(index, "ALL", selected, after) == after

    history = MaskHistory()
    history.record(before, after)
    history.record(after, after)
    history.review_committed(False, False)
    assert not history.pending(True)
    history.review_committed(True, False)
    assert history.pending(True) and history.step(True) == before
    assert history.pending(False) and history.step(False) == after
    assert not history.pending(False)
    history.review_committed(False, True)
    assert not history.pending(True)
