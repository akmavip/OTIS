from io import BytesIO
from pathlib import Path
from copy import deepcopy

from PIL import Image
from PySide6.QtGui import QImage

from otis_culling.core import PhotoAsset, PhotoDecision, disposition
from otis_culling.engine import PhotoAnalysis
from otis_culling.photo_grid import PhotoGrid, PhotoListModel
from otis_culling.desktop.display_decode import display_budget


def make_row(i):
    data = BytesIO()
    Image.new("RGB", (80, 60), (i, 20, 90)).save(data, "PNG")
    asset = PhotoAsset(str(i), Path(f"{i}.jpg"), Path("."), f"{i}.jpg")
    return PhotoAnalysis(asset, PhotoDecision(str(i), auto_keep=True), status="OK",
                         thumbnail_png=data.getvalue())


def test_memory_bounds():
    assert display_budget(8, 4) == 64
    assert display_budget(32, 12) == 256
    assert display_budget(64, 1) <= 32


def test_background_decode_and_stale_result(qtbot):
    model = PhotoListModel()
    grid = PhotoGrid(model)
    qtbot.addWidget(grid)
    rows = [make_row(i) for i in range(12)]
    model.replace(rows)
    delegate = grid.card_delegate
    before = deepcopy([(r.decision, r.quality_evidence, disposition(r), r.thumbnail_png) for r in rows])
    row = model.get(model.index(0))
    assert delegate.display_image(row, 0).isNull()
    qtbot.waitUntil(lambda: bool(delegate.cache))
    assert delegate.display_image(row, 0) == QImage.fromData(row.thumbnail_png, "PNG")
    assert before == [(r.decision, r.quality_evidence, disposition(r), r.thumbnail_png) for r in rows]
    delegate.invalidate(row.asset.asset_id)
    delegate.display_image(row, 0)
    row.thumbnail_png = make_row(99).thumbnail_png
    qtbot.waitUntil(lambda: not delegate.decoder.active)
    assert not delegate.cache
    delegate.display_image(row, 0)
    qtbot.waitUntil(lambda: bool(delegate.cache))
    assert delegate.display_image(row, 0).pixelColor(0, 0).red() == 99


def test_directional_warm_only_uses_present_bytes(qtbot):
    model = PhotoListModel()
    grid = PhotoGrid(model)
    qtbot.addWidget(grid)
    model.replace([make_row(i) for i in range(50)])
    delegate = grid.card_delegate
    model.get(model.index(5)).thumbnail_png = b""
    grid._ahead_rows = range(8, 2, -1)
    grid._warm_display()
    qtbot.waitUntil(lambda: not delegate.decoder.active)
    assert {k[0] for k in delegate.cache} == {
        model.get(model.index(i)).asset.asset_id for i in (8, 7, 6, 4, 3)}
    assert not model.get(model.index(5)).thumbnail_png


def test_history_reads_bounded_and_cancelled(monkeypatch):
    import threading
    from types import SimpleNamespace
    from otis_culling.desktop.history_load_worker import HistoryThumbnailWorker, ThumbnailService

    active = peak = 0
    barrier = threading.Barrier(2, timeout=3)
    lock = threading.Lock()
    def get(self, row, *, cancel):
        nonlocal active, peak
        if cancel.is_cancelled():
            from otis_culling.desktop.history_load_worker import FingerprintCancelled
            raise FingerprintCancelled()
        with lock:
            active += 1
            peak = max(peak, active)
        barrier.wait()
        with lock:
            active -= 1
        return SimpleNamespace(png=row.thumbnail_png)
    monkeypatch.setattr(ThumbnailService, "get_verified", get)
    worker = HistoryThumbnailWorker("run", 1, [make_row(i) for i in range(8)])
    worker.retain_visible(["0", "1", "2", "3"])
    results = []
    worker.resultReady.connect(lambda key, status, png: results.append((key, status)))
    worker.run()
    assert peak == 2
    assert sorted(results) == [(str(i), "READY") for i in range(4)]


def test_switch_gallery_while_decoding(qtbot):
    model = PhotoListModel()
    grid = PhotoGrid(model)
    qtbot.addWidget(grid)
    delegate = grid.card_delegate
    rows = [make_row(i) for i in range(6)]
    model.replace(rows)
    for i in range(len(rows)):
        delegate.display_image(model.get(model.index(i)), i)
    assert len(delegate.decoder.active) == 2
    model.replace([make_row(87)])
    delegate.display_image(model.get(model.index(0)), 0)
    qtbot.waitUntil(lambda: not delegate.decoder.active)
    assert [k[0] for k in delegate.cache] == ["87"]


def test_history_waits_for_all_visible_pixels_across_partial_paints(qtbot):
    from unittest.mock import MagicMock
    from otis_culling.app import MainWindow

    model = PhotoListModel()
    model.replace([make_row(i) for i in range(2)])
    grid = PhotoGrid(model)
    qtbot.addWidget(grid)
    grid.resize(1000, 600)
    grid.doItemsLayout()
    window = MagicMock()
    window.grid = grid
    window.model = model
    window._close_pending = window._history_ready_emitted = False
    window._history_load_worker = window._history_pending_entry = None
    window._history_generation = 9
    window._history_terminal = set()
    window._history_pixels = set()
    window._history_demand = ()
    assert len(grid.history_visible_ids()) == 2
    MainWindow._history_viewport_painted(window, 9, [("0", True), ("1", False)])
    assert not window._history_ready_emitted
    MainWindow._history_viewport_painted(window, 8, [("1", True)])
    assert not window._history_ready_emitted
    MainWindow._history_viewport_painted(window, 9, [("1", True)])
    assert window._history_ready_emitted


def test_same_pixels_and_format_as_original_decoder():
    from otis_culling.desktop.display_decode import decode
    from otis_culling.ui import original_removed_image
    from PySide6.QtGui import QColor

    for mode in ("RGB", "L", "RGBA", "P"):
        image = Image.new("RGBA", (65, 51), (31, 53, 202, 141)).convert(mode)
        data = BytesIO()
        image.save(data, "PNG")
        png = data.getvalue()
        original = QImage.fromData(png, "PNG")
        decoded = decode(png, True)
        assert decoded.format() == original.format() and decoded == original
        assert decode(png, False) == original_removed_image(original, QColor("#0a0b0f"))
    assert decode(b"invalid PNG", True).isNull()


def test_invalid_png_stops_retry_and_recovers_after_replacement(qtbot):
    model = PhotoListModel()
    row = make_row(3)
    row.thumbnail_png = b"bad"
    model.replace([row])
    grid = PhotoGrid(model)
    qtbot.addWidget(grid)
    delegate = grid.card_delegate
    delegate.display_image(row, 0)
    qtbot.waitUntil(lambda: bool(delegate.bad_png))
    assert delegate.display_image(row, 0).isNull()
    assert not delegate.decoder.active and not delegate.cache
    row.thumbnail_png = make_row(4).thumbnail_png
    delegate.display_image(row, 0)
    qtbot.waitUntil(lambda: bool(delegate.cache))
    assert delegate.display_image(row, 0).pixelColor(0, 0).red() == 4
