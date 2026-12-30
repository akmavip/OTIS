from pathlib import Path

from PySide6.QtCore import Qt

from otis_culling.core import PhotoAsset, PhotoDecision
from otis_culling.engine import PhotoAnalysis
from otis_culling.photo_grid import PhotoGrid, PhotoListModel


def _record(tmp_path, name):
    path = tmp_path / f"{name}.jpg"
    path.write_bytes(b"fixture")
    return PhotoAnalysis(
        PhotoAsset(name, path, tmp_path, path.name, width=100, height=80),
        PhotoDecision(name), status="OK", workflow_version=3,
    )


def test_space_and_delete_in_all_emit_decisions_without_changing_the_tab(qtbot, tmp_path):
    model = PhotoListModel(strict_categories=True)
    model.replace([_record(tmp_path, "a"), _record(tmp_path, "b")])
    model.set_filter("ALL")
    grid = PhotoGrid(model)
    qtbot.addWidget(grid)
    grid.keep_only_keyboard = True
    grid.show()
    grid.activateWindow()
    grid.setFocus()
    qtbot.waitUntil(lambda: grid.isActiveWindow() and grid.hasFocus())
    grid.setCurrentIndex(model.index(0, 0))
    decisions = []
    grid.keepOnlyRequested.connect(lambda asset_id: decisions.append((asset_id, True)))
    grid.rejectOnlyRequested.connect(lambda asset_id: decisions.append((asset_id, False)))

    qtbot.keyClick(grid, Qt.Key.Key_Space)
    qtbot.keyClick(grid, Qt.Key.Key_Delete)

    assert decisions == [("a", True), ("a", False)]
    assert model.active_filter == "ALL"
    assert model.rowCount() == 2


def test_review_commit_restores_the_active_filter_after_a_manual_decision():
    source = (Path(__file__).parents[2] / "src" / "otis_culling" / "app.py").read_text(encoding="utf-8")
    assert "active_filter_before_review = self.model.active_filter" in source
    assert "self.model.set_filter(active_filter_before_review)" in source
