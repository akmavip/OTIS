from otis_culling import app


def test_frozen_startup_reports_a_stable_resource_code(monkeypatch, tmp_path):
    monkeypatch.setattr(app.sys, "_MEIPASS", str(tmp_path), raising=False)
    assert app.startup_resource_diagnostic() == (
        "STARTUP_RESOURCE_MISSING:UI_FONT_NUNITO,UI_FONT_LICENSE,FACE_MODEL,FACE_MANIFEST,FACE_LICENSE,APP_ICON,MIGRATIONS"
    )


def test_source_startup_resources_are_present():
    assert app.startup_resource_diagnostic() is None
