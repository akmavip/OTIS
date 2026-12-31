"""Bounded, display-only decoding. Workers receive immutable PNG bytes, never records."""
from collections import OrderedDict
from time import monotonic

import psutil
from PySide6.QtCore import QBuffer, QIODevice, QObject, QThreadPool, Qt, Signal, Slot
from PySide6.QtGui import QImage, QColor, QImageReader

from ..ui import original_removed_image


def display_budget(total_gib, available_gib):
    tier = 384 if total_gib >= 60 else 256 if total_gib >= 30 else 128 if total_gib >= 15 else 64
    return max(24, min(tier, int(available_gib * 32)))


def decode(png, original):
    buffer = QBuffer()
    buffer.setData(png)
    buffer.open(QIODevice.OpenModeFlag.ReadOnly)
    reader = QImageReader(buffer, b"png")
    reader.setAutoDetectImageFormat(False)
    image = reader.read()
    if not original and not image.isNull():
        return original_removed_image(image, QColor("#0a0b0f"))
    return image


class DisplayDecoder(QObject):
    finished = Signal(object, object)

    def __init__(self, delegate):
        super().__init__(delegate)
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(2)
        self.active = {}
        self.pending = OrderedDict()
        self.warm = OrderedDict()
        self.next_check = 0
        self.finished.connect(self._accept, Qt.ConnectionType.QueuedConnection)

    def refresh_budget(self):
        if monotonic() >= self.next_check:
            self.next_check = monotonic() + 5
            try:
                memory = psutil.virtual_memory()
            except (OSError, psutil.Error):
                return
            self.parent().max_cache_bytes = display_budget(
                memory.total / 2**30, memory.available / 2**30) * 2**20
            self.parent().trim_cache()

    def request(self, key, row, *, ahead=False):
        if key in self.active:
            if not ahead:
                self.active[key] = row
            return
        if key in self.pending:
            if not ahead:
                self.pending[key] = row
            return
        if not ahead:
            self.warm.pop(key, None)
        queue = self.warm if ahead else self.pending
        queue[key] = row
        self._pump()

    def _pump(self):
        delegate = self.parent()
        model = delegate.parent().model()
        while len(self.active) < 2 and (self.pending or self.warm):
            key, row = (self.pending or self.warm).popitem(last=False)
            item = model.get(model.index(row, 0))
            if item is None or not item.thumbnail_png or delegate.image_key(item) != key or key in delegate.cache:
                continue
            self.active[key] = row
            self.pool.start(lambda k=key, data=item.thumbnail_png: self._run(k, data))

    def _run(self, key, png):
        try:
            image = decode(png, key[1])
        except Exception:
            image = QImage()
        try:
            self.finished.emit(key, image)
        except RuntimeError:
            pass  # The view closed during decoding.

    @Slot(object, object)
    def _accept(self, key, image):
        row = self.active.pop(key)
        delegate = self.parent()
        grid = delegate.parent()
        index = grid.model().index(row, 0)
        item = grid.model().get(index)
        if item is not None and item.thumbnail_png and delegate.image_key(item) == key:
            if image.isNull():
                delegate.bad_png.add(key)
            else:
                delegate.store_image(key, image)
            rect = grid.visualRect(index)
            if grid.viewport().rect().intersects(rect):
                grid.viewport().update(rect)
        self._pump()
