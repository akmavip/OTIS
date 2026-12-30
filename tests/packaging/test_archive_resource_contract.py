import pytest

from tools.package_windows import verify_archive_resource_entries


ASSETS = {
    "face_landmarker.task": "hash",
    "face_landmarker.task.manifest.json": "hash",
}


def _entries():
    return {
        "PySide6/Qt6/bin/Qt6Core.dll",
        "PySide6/Qt6/bin/Qt6Gui.dll",
        "PySide6/Qt6/bin/Qt6Widgets.dll",
        "PySide6/Qt6/plugins/platforms/qwindows.dll",
        "assets/fonts/Inter-Variable-Latin.woff2",
        "assets/fonts/NunitoSans-Variable.ttf",
        "assets/fonts/NunitoSans-OFL.txt",
        "otis_culling/desktop/assets/otis.ico",
        "otis_culling/storage/migrations/001_init.sql",
        "assets/models/face_landmarker.task",
        "assets/models/face_landmarker.task.manifest.json",
    }


def test_archive_resource_verifier_accepts_complete_ui_payload():
    report = verify_archive_resource_entries(_entries(), ASSETS)
    assert report["qt_platform_plugin"] and report["qt_dlls"]
    assert report["font"] and report["icon"] and report["migrations"] and report["models"]


def test_archive_resource_verifier_rejects_missing_qt_platform_plugin():
    entries = _entries()
    entries.remove("PySide6/Qt6/plugins/platforms/qwindows.dll")
    with pytest.raises(RuntimeError, match="platforms/qwindows.dll"):
        verify_archive_resource_entries(entries, ASSETS)


def test_archive_resource_verifier_rejects_missing_nunito_font():
    entries = _entries()
    entries.remove("assets/fonts/NunitoSans-Variable.ttf")
    with pytest.raises(RuntimeError, match="NunitoSans-Variable.ttf"):
        verify_archive_resource_entries(entries, ASSETS)
