from pathlib import Path
import re

from otis_culling.desktop.result_icons import (
    CORNER_RESULT_ICON_SIZE,
    RESULT_ICON_SIZE,
    RESULT_SVG,
    corner_result_state,
)


ICON_ROOT = Path(__file__).parents[1] / "assets" / "icons" / "corner-status"
EXPECTED = {
    "KEEP": "#8CD9B2",
    "REVIEW": "#EAC589",
    "REJECT": "#F09D9D",
    "RESERVE": "#A8C7FF",
}


def test_corner_assets_and_embedded_vectors_share_the_locked_contract():
    assert RESULT_ICON_SIZE == 20
    assert CORNER_RESULT_ICON_SIZE == 36
    assert set(RESULT_SVG) == set(EXPECTED)
    for state, color in EXPECTED.items():
        asset = (ICON_ROOT / f"{state}.svg").read_text(encoding="utf-8")
        embedded = RESULT_SVG[state].decode("utf-8")
        assert color in asset
        assert color in embedded
        assert 'width="36"' in asset
        assert 'height="36"' in asset

    reject = (ICON_ROOT / "REJECT.svg").read_text(encoding="utf-8")
    assert re.search(r"M11\.5 11\.5 24\.5 24\.5M24\.5 11\.5 11\.5 24\.5", reject)
    assert "Ã—" not in reject


def test_corner_result_state_precedence_is_independent_of_result_visibility():
    assert corner_result_state(reserve=True, review=True, outcome=False) == "RESERVE"
    assert corner_result_state(reserve=False, review=True, outcome=True) == "REVIEW"
    assert corner_result_state(reserve=False, review=False, outcome=True) == "KEEP"
    assert corner_result_state(reserve=False, review=False, outcome=False) == "REJECT"
    assert corner_result_state(reserve=False, review=False, outcome=None) is None


def test_compact_delegate_keeps_badge_and_selected_control_independent():
    source = (Path(__file__).parents[1] / "src" / "otis_culling" / "photo_grid.py").read_text(encoding="utf-8")
    assert "self._paint_corner_result(painter, inner, corner_state)" in source
    assert "if compact and (selected or focused):" in source
    assert "self._paint_grid_caption(painter, inner, item.asset.path, selected, keyboard_focus,\n                                         high_contrast, None)" in source
    assert 'keep = QRect(inner.right() - 145, inner.y() + 5, 67, 27)' in source
    assert 'expand = QRect(inner.right() - 72, inner.y() + 5, 23, 23)' in source


def test_corner_icon_is_limited_to_all_filter_and_grid_spacing_is_8px():
    source = (Path(__file__).parents[1] / "src" / "otis_culling" / "photo_grid.py").read_text(encoding="utf-8")
    assert "GRID_SPACING = 8" in source
    assert "if compact and index.model().active_filter == \"ALL\" and corner_state is not None:" in source
    assert "self.setSpacing(GRID_SPACING if mode == \"GRID\" else 4)" in source
    assert "grid.spacing()" in source
