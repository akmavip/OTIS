from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_ui_font_has_a_registered_smooth_family_and_inter_fallback():
    app_source = (ROOT / "src" / "otis_culling" / "app.py").read_text(encoding="utf-8")
    theme_source = (ROOT / "src" / "otis_culling" / "desktop" / "theme.py").read_text(encoding="utf-8")
    assert (ROOT / "assets" / "fonts" / "NunitoSans-Variable.ttf").is_file()
    assert (ROOT / "assets" / "fonts" / "NunitoSans-OFL.txt").is_file()
    assert "NunitoSans-Variable.ttf" in app_source
    assert "NunitoSans-Variable.woff2" in app_source
    assert "set_ui_font_family(family)" in app_source
    assert 'UI_FONT_FAMILY = "Inter"' in theme_source
    assert "'{UI_FONT_FAMILY}'" in theme_source
