from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_ui_font_prefers_segoe_ui_variable_with_safe_fallbacks():
    app_source = (ROOT / "src" / "otis_culling" / "app.py").read_text(encoding="utf-8")
    theme_source = (ROOT / "src" / "otis_culling" / "desktop" / "theme.py").read_text(encoding="utf-8")
    assert (ROOT / "assets" / "fonts" / "NunitoSans-Variable.ttf").is_file()
    assert (ROOT / "assets" / "fonts" / "NunitoSans-OFL.txt").is_file()
    assert "Segoe UI Variable" in app_source
    assert "SegUIVar.ttf" in app_source
    assert "NunitoSans-Variable.ttf" in app_source
    assert "set_ui_font_family(family)" in app_source
    assert "QFontDatabase.addApplicationFont" in app_source
    assert "QFont.Weight.Medium" in app_source
    assert 'UI_FONT_FAMILY = "Segoe UI Variable"' in theme_source
    assert 'font:700 20px' in theme_source
    assert "'{UI_FONT_FAMILY}'" in theme_source


def test_legacy_styles_are_migrated_to_the_segoe_ui_variable_family():
    source_root = ROOT / "src" / "otis_culling"
    hardcoded = []
    for path in source_root.rglob("*.py"):
        if path.name in {"app.py", "theme.py"}:
            continue
        text = path.read_text(encoding="utf-8")
        if "Nunito Sans" in text or "'Inter'" in text or '"Inter"' in text:
            hardcoded.append(path)
    assert hardcoded == []


def test_primary_ui_styles_use_medium_body_and_bold_titles():
    from otis_culling.desktop import theme

    source_root = ROOT / "src" / "otis_culling" / "desktop"
    styles = "\n".join(path.read_text(encoding="utf-8") for path in source_root.rglob("*.py"))
    assert "font:500 13px 'Segoe UI Variable'" in styles
    assert f"QLabel#studioTitle {{font:700 20px '{theme.UI_FONT_FAMILY}';}}" in theme.review_style(theme.STUDIO)
    assert "font:700 16pt 'Segoe UI Variable'" in styles
