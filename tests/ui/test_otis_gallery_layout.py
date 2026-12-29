import struct
from pathlib import Path

from PySide6.QtCore import Qt

from otis_culling.core import PhotoAsset, PhotoDecision
from otis_culling.desktop.otis_gallery_layout import GalleryRows, preview_ratio
from otis_culling.engine import PhotoAnalysis
from otis_culling.photo_grid import PhotoGrid, PhotoListModel


def photo(number, width, height):
    name = str(number)
    asset = PhotoAsset(name, Path(name + ".jpg"), Path("."), name + ".jpg",
                       width=width, height=height)
    return PhotoAnalysis(asset, PhotoDecision(name), status="OK")


def test_pending_and_rehydrated_aspects_come_from_memory():
    row = photo(0, 3000, 2000)
    assert preview_ratio(row) == 1.5
    row.thumbnail_png = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", 160, 240)
    assert preview_ratio(row) == 2 / 3
    assert preview_ratio(photo(1, 0, 0)) == 1


def test_rows_share_image_height_and_cache_layout_until_affected():
    calls = []
    ratios = [2 / 3, 1.5, 1, 1.5, 2 / 3] * 30

    def read(index):
        calls.append(index)
        return ratios[index]

    layout = GalleryRows(read, lambda index, width: 70)
    sizes = [layout.size(i, len(ratios), 720, 183) for i in range(len(ratios))]
    first_row = sizes[:layout.starts[1]]
    assert len(first_row) == 4
    assert abs(sum(width for width, _ in first_row) - 720) < 2
    assert sizes[1][0] > sizes[0][0]
    assert sizes[0][1] == sizes[1][1]
    initial = len(calls)
    for i in reversed(range(len(ratios))):
        assert layout.size(i, len(ratios), 720, 183) == sizes[i]
    assert len(calls) == initial
    layout.invalidate(len(ratios) - 2)
    ratios[-2] = 2.5
    layout.size(len(ratios) - 1, len(ratios), 720, 183)
    assert len(calls) - initial < 20
    assert layout.size(0, len(ratios), 720, 183) == sizes[0]


def test_mixed_aspect_native_gallery_preserves_hit_targets_and_reflows(qtbot):
    model = PhotoListModel()
    model.replace([photo(i, w, h) for i, (w, h) in enumerate(
        [(200, 300), (300, 200), (200, 200), (300, 200)] * 6)])
    grid = PhotoGrid(model)
    qtbot.addWidget(grid)
    grid.resize(730, 520)
    grid.show()
    qtbot.waitUntil(lambda: grid.visualRect(model.index(1, 0)).isValid())
    first, second = (grid.visualRect(model.index(i, 0)) for i in (0, 1))
    assert second.width() > first.width() * 1.5
    assert second.y() == first.y() and second.height() == first.height()
    assert second.left() > first.right()
    for i, ratio in ((0, 2 / 3), (1, 1.5)):
        image = grid.card_delegate.image_rect(grid.visualRect(model.index(i, 0)))
        assert abs(image.width() / image.height() - ratio) < .05
        assert grid.visualRect(model.index(i, 0)).height() - image.height() == 28
    controls = grid.card_delegate.card_action_rects(first)
    qtbot.mouseClick(grid.viewport(), Qt.MouseButton.LeftButton, pos=controls["select"].center())
    assert model.get(grid.selectedIndexes()[0]).asset.asset_id == "0"
    image = grid.card_delegate.image_rect(first)
    capture = grid.viewport().grab()
    pixels = capture.toImage()
    scale = capture.devicePixelRatio()
    # At fractional scale either edge can round to the adjacent device pixel.
    start = (image.bottom() + 1) * scale
    column = round(image.center().x() * scale)
    gold = [y for y in range(int(start) - 2, int(start + 2 * scale) + 3)
            if pixels.pixelColor(column, y).name() == "#efd3a1"]
    assert abs(len(gold) - 2 * scale) <= .5
    assert abs(gold[0] - start) <= .5
    assert gold == list(range(gold[0], gold[-1] + 1))
    grid.resize(520, 480)
    qtbot.waitUntil(lambda: grid.visualRect(model.index(1, 0)) != second)
    assert model.get(grid.selectedIndexes()[0]).asset.asset_id == "0"
