from types import SimpleNamespace
from unittest.mock import Mock

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QPushButton, QProgressBar, QWidget

from otis_culling.app import MainWindow
from otis_culling.core import CullingSettings
from otis_culling.desktop.errors_page import ErrorDialog
from otis_culling.desktop.folder_queue_panel import FolderPicker
from otis_culling.desktop.history_dialog import HistoryDialog
from otis_culling.desktop.organization_dialog import MultiRootOrganizationDialog
from otis_culling.desktop.preferences_dialog import PreferencesDialog
from otis_culling.desktop.transfer_dialog import TransferBusyDialog, TransferPlanDialog
from otis_culling.storage.session_catalog import SessionCatalog


def test_group_update_does_not_attach_tooltip_to_progress_panel():
    lanes = Mock()
    window = SimpleNamespace(
        _accept_analysis_event=lambda: True, _live_detail_dialog=None, live_lanes=lanes,
        settings=SimpleNamespace(workflow_version=3), _live_run_id="run", _live_generation=2,
        _schedule_live_update=Mock())
    MainWindow._analysis_live_groups(window, [])
    lanes.setToolTip.assert_not_called()
    lanes.load_results.assert_called_once_with([], run_id="run", generation=2)
    window._schedule_live_update.assert_called_once()


def _surface(dialog):
    assert dialog.windowFlags() & Qt.WindowType.FramelessWindowHint
    assert dialog.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    surface = dialog.findChild(QFrame, "studioSurface")
    assert surface is not None
    return surface


def test_transfer_has_one_dynamic_title_and_a_guarded_busy_surface(qapp, tmp_path):
    dialog = TransferPlanDialog(source_root=tmp_path, records=[], app_data_dir=tmp_path / "data")
    surface = _surface(dialog)
    assert surface.findChildren(QLabel, "studioTitle") == [dialog.heading]
    close = surface.findChild(QPushButton, "studioClose")
    dialog.heading.ensurePolished()
    assert dialog.heading.font().weight() == 700
    dialog._set_transfer_busy(True)
    assert not close.isEnabled()
    dialog._set_transfer_busy(False)
    assert close.isEnabled()
    dialog._show_step(True)
    assert dialog.heading.text() == "Xác nhận chuyển ảnh"
    assert not dialog.table.isHidden()
    dialog._show_step(False)
    assert dialog.table.isHidden()
    busy = TransferBusyDialog(dialog, "Đang kiểm tra")
    assert _surface(busy).findChild(QProgressBar).maximum() == 0
    assert not busy.findChild(QPushButton, "studioClose")
    dialog.deleteLater()


def test_folder_picker_uses_studio_frame_and_keeps_two_folder_guard(qapp):
    window = QWidget()
    picker = FolderPicker(window, None)
    assert _surface(picker).findChild(QLabel, "studioTitle").text() == picker.windowTitle()
    assert not picker.submit.isEnabled()
    for count in (1, 2):
        picker.snapshots = [object()] * count
        picker._refresh_selection()
        assert picker.submit.isEnabled() == (count == 2)
    window.deleteLater()


def test_auxiliary_dialogs_use_studio_headers(qapp, tmp_path):
    catalog = SessionCatalog(tmp_path / "test.db")
    parent = QWidget()
    try:
        entry = catalog.record_run(tmp_path, None, source_mode="JPG_PLUS_RAW",
                                   records=[], settings=CullingSettings())
        for dialog in (
            ErrorDialog(code="TEST", message="Test", details={}, app_data_dir=tmp_path, parent=parent),
            MultiRootOrganizationDialog(catalog, parent),
            PreferencesDialog(catalog, entry.run_id, parent),
            HistoryDialog(catalog, parent),
        ):
            panel = dialog.panel if isinstance(dialog, HistoryDialog) else _surface(dialog)
            assert panel.findChild(QLabel, "studioTitle").text() == dialog.windowTitle()
            assert panel.findChild(QPushButton, "studioClose").accessibleName() == "Đóng"
    finally:
        parent.deleteLater()
        catalog.close()
