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
    assert "QFontDatabase.addApplicationFont" in app_source
    assert "QFont.Weight.Medium" in app_source
    assert 'UI_FONT_FAMILY = "Inter"' in theme_source
    assert "'{UI_FONT_FAMILY}'" in theme_source


def test_legacy_styles_are_migrated_to_the_bundled_nunito_family():
    source_root = ROOT / "src" / "otis_culling"
    hardcoded = []
    for path in source_root.rglob("*.py"):
        if path.name in {"app.py", "theme.py"}:
            continue
        text = path.read_text(encoding="utf-8")
        if "'Inter'" in text or '"Inter"' in text:
            hardcoded.append(path)
    assert hardcoded == []
