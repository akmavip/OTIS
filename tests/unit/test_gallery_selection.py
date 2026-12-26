from otis_culling.desktop.review_filters import BATCH_ACTIONS, MaskHistory, VARIANT_KEY, scoped_mask


def test_gallery_batch_actions():
    assert BATCH_ACTIONS == {
        "KEEP": ("reject", "variants"),
        "REVIEW": ("keep", "reject"),
        "REJECT": ("keep",),
        "RESERVE": ("keep",),
    }


def test_disjoint_selection_history():
    before = frozenset({"BLUR"})
    after = scoped_mask(before, VARIANT_KEY, set("abcd"), {"a", "d", "e"}, included=False)
    assert after == {"BLUR", "variant:a", "variant:d"}
    history = MaskHistory()
    history.record(before, after)
    history.review_committed(False, False)
    assert not history.pending(True)
    history.review_committed(True, False)
    assert history.pending(True) and history.step(True) == before
    assert history.pending(False) and history.step(False) == after
    assert not history.pending(False)
    history.review_committed(False, True)
    assert not history.pending(True)
