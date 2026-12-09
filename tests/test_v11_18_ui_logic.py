"""v11.18 non-Qt UI contracts (plan 2026-12-09-otis-v11-18-ui-run-and-forget)."""
from otis_culling.desktop.review_filters import (
    DEFAULT_KEEP_EXCLUSIONS, VARIANT_KEY, reset_keep_exclusions,
)
from otis_culling.desktop.thumb_steps import THUMB_STEPS, snap_thumbnail_width


def test_variants_shown_by_default_pd02():
    assert DEFAULT_KEEP_EXCLUSIONS == frozenset()
    assert reset_keep_exclusions(()) == frozenset()
    assert reset_keep_exclusions({VARIANT_KEY, "tag/SIMILAR_REVIEW"}) == frozenset()


def test_reset_preserves_owner_variant_choice_pd02():
    hidden = frozenset({VARIANT_KEY, "tag/SIMILAR_REVIEW"})
    assert reset_keep_exclusions(hidden, preserve_variant=True) == {VARIANT_KEY}
    assert reset_keep_exclusions({"tag/SIMILAR_REVIEW"}, preserve_variant=True) == frozenset()


def test_thumbnail_steps_pd04():
    assert THUMB_STEPS == (130, 188, 246, 304, 362, 420)
    cases = {130: 130, 194: 188, 210: 188, 230: 246, 217: 188, 999: 420, 0: 130, 420: 420}
    for width, expected in cases.items():
        assert snap_thumbnail_width(width) == expected, width
    assert snap_thumbnail_width("bad") == 188
