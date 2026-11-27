"""OTIS gallery actions backed by the native session, review and transfer services."""
from __future__ import annotations

import os
import sqlite3
import stat
from pathlib import Path
from weakref import WeakSet

from PySide6.QtCore import QObject, QThread, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QPainter, QPixmap
from PySide6.QtWidgets import (
    QButtonGroup, QDialog, QDialogButtonBox, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QMenu, QPushButton, QSizePolicy, QStyle,
    QToolButton, QVBoxLayout,
)

from ..core import record_outcome
from ..storage.transactions import atomic_write
from .otis_shell import icon


SIDEBAR_STYLE = """
QPushButton#otis-pinned, QPushButton#otis-unpinned, QToolButton#otis-pin-folder {
    background:transparent; color:#a3afc2; border:1px solid transparent;
    border-radius:4px; font:11px 'Segoe UI'; padding:3px 7px;
}
QPushButton#otis-pinned:checked, QPushButton#otis-unpinned:checked {
    background:#262d38; color:#dce1e9;
}
QToolButton#otis-pin-folder:focus, QPushButton#otis-pinned:focus,
QPushButton#otis-unpinned:focus, QListWidget#otis-folder-results:focus,
QPushButton#otis-history-card:focus {border:1px solid #d7b66d;}
QLineEdit#otis-folder-search {min-height:25px; padding:4px 8px;}
QListWidget#otis-folder-results {background:#101318; color:#c1c9d5; border:0; font:12px 'Segoe UI';}
QListWidget#otis-folder-results::item {height:28px; padding:0 5px;}
QListWidget#otis-folder-results::item:selected {background:#282d36; color:#ecd39f;}
QPushButton#otis-history-card {background:#1a1e25; border:1px solid #353c47; border-radius:5px;}
QPushButton#otis-history-card:hover {background:#20252c;}
QLabel#otis-history-counts {font:11px 'Segoe UI'; color:#a6b5c7;}
"""


class FolderResults(QListWidget):
    """Use the same explicit Enter handling as the native source tree."""
    openPinnedRequested = Signal()

    def __init__(self):
        super().__init__()
        self.pinned_mode = False

    def keyPressEvent(self, event):
        if self.pinned_mode and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if not event.isAutoRepeat():
                self.openPinnedRequested.emit()
            event.accept()
            return
        super().keyPressEvent(event)


class SourceFolders(QObject):
    """Keep the live tree and lazily expand pinned directories without scanning photos."""
    PATH_ROLE = Qt.ItemDataRole.UserRole
    DEPTH_ROLE = PATH_ROLE + 1
    EXPANDED_ROLE = PATH_ROLE + 2
    OFFSET_ROLE = PATH_ROLE + 3
    CHILDREN_ROLE = PATH_ROLE + 4
    PAGE_SIZE = 200

    def __init__(self, window, side):
        super().__init__(window)
        self.window = window
        side.parentWidget().setStyleSheet(SIDEBAR_STYLE)
        self.tree = window.tree
        self.fs = window.folder_model
        self.db = window.session_store.connection
        self.catalog_paths = ()
        self.current_roots = ()
        self.current_source = None
        self.pins = {}
        self.pinned_only = False

        position = side.indexOf(self.tree)
        tabs = QHBoxLayout()
        tabs.setSpacing(3)
        self.group = QButtonGroup(self)
        self.pinned = QPushButton("Ghim")
        self.unpinned = QPushButton("Chưa ghim")
        for button, name, pinned in (
            (self.pinned, "otis-pinned", True),
            (self.unpinned, "otis-unpinned", False),
        ):
            button.setObjectName(name)
            button.setCheckable(True)
            button.setAccessibleName(button.text())
            self.group.addButton(button)
            button.clicked.connect(lambda checked, value=pinned: self.set_tab(value))
            tabs.addWidget(button)
        self.unpinned.setChecked(True)
        tabs.addStretch()
        self.pin = QToolButton()
        self.pin.setFixedSize(25, 25)
        self.pin.setObjectName("otis-pin-folder")
        self.pin.clicked.connect(self.toggle_pin)
        tabs.addWidget(self.pin)
        self.open_pin_button = QPushButton("Mở thư mục")
        self.open_pin_button.clicked.connect(self.open_current_pin)
        self.open_pin_button.hide()
        tabs.addWidget(self.open_pin_button)
        side.insertLayout(position, tabs)

        self.search = QLineEdit()
        self.search.setObjectName("otis-folder-search")
        self.search.setClearButtonEnabled(True)
        self.search.setPlaceholderText("Lọc thư mục")
        self.search.setAccessibleName("Lọc thư mục")
        side.insertWidget(position + 1, self.search)
        self.results = FolderResults()
        self.results.setObjectName("otis-folder-results")
        self.results.setAccessibleName("Thư mục nguồn phù hợp")
        self.results.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.results.itemClicked.connect(self._choose_result)
        self.results.itemActivated.connect(self._choose_result)
        self.results.itemDoubleClicked.connect(self.toggle_pin_row)
        self.results.openPinnedRequested.connect(self.open_current_pin)
        self.results.currentItemChanged.connect(self._update_pin)
        side.insertWidget(position + 2, self.results, 1)
        self.empty = QLabel()
        self.empty.setWordWrap(True)
        self.empty.setAlignment(Qt.AlignmentFlag.AlignTop)
        side.insertWidget(position + 3, self.empty, 1)
        self.search.textChanged.connect(self.render)
        self.fs.directoryLoaded.connect(self._directory_loaded)
        self._read_pins()
        self.render()

    def _read_pins(self):
        if self.db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='otis_folder_pins'"
        ).fetchone():
            saved = dict(self.db.execute("SELECT path_key, path FROM otis_folder_pins"))
            changed = self.pins.keys() ^ saved.keys()
            parents = {Path(saved.get(key) or self.pins[key]).parent for key in changed}
            self.pins = saved
            for path in parents:
                self._hide_pinned_rows(self.fs.index(str(path)))

    @staticmethod
    def _key(path):
        return os.path.normcase(str(path))

    def _pin_target(self):
        if self.pinned_only and self.results.currentItem() is not None:
            value = self.results.currentItem().data(self.PATH_ROLE)
            return Path(value) if value else None
        return self.active_source()

    def active_source(self):
        return self.window._selected_source_folder()

    def _update_pin(self, *_):
        path = self._pin_target()
        pinned = path is not None and self._key(path) in self.pins
        label = "Bỏ ghim thư mục" if pinned else "Ghim thư mục đang chọn"
        self.pin.setIcon(icon("pin", "#d7b66d" if pinned else "#a3afc2"))
        self.pin.setToolTip(label)
        self.pin.setAccessibleName(label)
        self.pin.setEnabled(path is not None)
        self.open_pin_button.setEnabled(self.pinned_only and self.results.currentItem() is not None)

    def toggle_pin(self):
        path = self._pin_target()
        if path is None:
            return
        key = self._key(path)
        adding = key not in self.pins
        try:
            with atomic_write(self.db):
                self.db.execute(
                    "CREATE TABLE IF NOT EXISTS otis_folder_pins "
                    "(path_key TEXT PRIMARY KEY, path TEXT NOT NULL)"
                )
                if adding:
                    self.db.execute("INSERT OR IGNORE INTO otis_folder_pins VALUES (?,?)",
                                    (key, str(path)))
                else:
                    self.db.execute("DELETE FROM otis_folder_pins WHERE path_key=?", (key,))
            self._read_pins()
        except sqlite3.Error:
            self.window.status_label.setText("Không thể lưu danh sách thư mục đã ghim.")
            return
        self.set_tab(adding)

    def set_tab(self, pinned):
        self.pinned_only = pinned
        self.open_pin_button.setVisible(pinned)
        self.results.pinned_mode = pinned
        (self.pinned if pinned else self.unpinned).setChecked(True)
        self._read_pins()
        self.render()

    def set_sources(self, roots):
        source = self.active_source()
        if self.current_roots == roots and self.current_source == source:
            return
        self.current_roots = roots
        self.current_source = source
        if source is not None and source.is_dir():
            # Follow selections outside the user's home, including removable drives.
            home = Path.home()
            root = home if source != home and source.is_relative_to(home) else source.parent
            current_root = Path(self.fs.filePath(self.tree.rootIndex()))
            if (self.window.launch_workflow_version < 3 or source == current_root
                    or not source.is_relative_to(current_root)):
                self.tree.setRootIndex(self.fs.setRootPath(str(root)))
            current = self.fs.index(str(source))
            self.tree.setCurrentIndex(current)
            self.tree.scrollTo(current)
        self.render()

    def _hide_pinned_rows(self, parent):
        for row in range(self.fs.rowCount(parent)):
            index = self.fs.index(row, 0, parent)
            self.tree.setRowHidden(row, parent, self._key(self.fs.filePath(index)) in self.pins)

    def _directory_loaded(self, path):
        self._hide_pinned_rows(self.fs.index(path))
        if self.search.text().strip() and not self.pinned_only:
            self.render()

    def _search_paths(self):
        paths = [*self.current_roots, *self.catalog_paths]
        parent_indexes = [self.tree.rootIndex()]
        while parent_indexes:
            parent = parent_indexes.pop()
            for row in range(self.fs.rowCount(parent)):
                index = self.fs.index(row, 0, parent)
                paths.append(Path(self.fs.filePath(index)))
                if self.tree.isExpanded(index):
                    parent_indexes.append(index)
        return paths

    def render(self, *_):
        query = self.search.text().strip().casefold()
        listing = bool(query) or self.pinned_only
        self.tree.setVisible(not listing)
        self.results.clear()
        if listing:
            paths = (map(Path, self.pins.values()) if self.pinned_only else self._search_paths())
            unique = {self._key(path): path for path in paths if path}
            source = self.active_source()
            for key, path in sorted(unique.items(), key=lambda pair: pair[0]):
                if not self.pinned_only and key in self.pins:
                    continue
                if query not in str(path).casefold():
                    continue
                if self.pinned_only:
                    item = self._pin_item(path, 0)
                else:
                    item = QListWidgetItem(self.tree.style().standardIcon(QStyle.StandardPixmap.SP_DirIcon),
                                           path.name or str(path))
                    item.setToolTip(str(path))
                    item.setData(self.PATH_ROLE, str(path))
                self.results.addItem(item)
                if path == source:
                    self.results.setCurrentItem(item)
        self.results.setVisible(listing and self.results.count() > 0)
        self.empty.setText("Chưa có thư mục được ghim." if self.pinned_only and not self.pins
                           else "Không có thư mục phù hợp.")
        self.empty.setVisible(listing and not self.results.count())
        self._update_pin()

    def _choose_result(self, item):
        if not self.pinned_only:
            self.select(item)

    @staticmethod
    def _is_reparse(info):
        return bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)

    def _pin_caption(self, item):
        path = Path(item.data(self.PATH_ROLE))
        mark = "\u25be " if item.data(self.EXPANDED_ROLE) else "\u25b8 "
        item.setText("    " * item.data(self.DEPTH_ROLE) + mark + (path.name or str(path)))

    def _pin_item(self, path, depth):
        item = QListWidgetItem(self.tree.style().standardIcon(QStyle.StandardPixmap.SP_DirIcon), "")
        item.setData(self.PATH_ROLE, str(path))
        item.setData(self.DEPTH_ROLE, depth)
        item.setData(self.EXPANDED_ROLE, False)
        item.setToolTip(str(path))
        self._pin_caption(item)
        return item

    def _children(self, path):
        # Explicitly refuse symlinks/junctions even if is_dir() would follow them.
        if path.is_symlink() or self._is_reparse(path.lstat()):
            raise OSError("REPARSE_POINT")
        children = []
        with os.scandir(path) as entries:
            for entry in entries:
                if entry.name.startswith(".") or entry.is_symlink():
                    continue
                if not entry.is_dir(follow_symlinks=False):
                    continue
                if self._is_reparse(entry.stat(follow_symlinks=False)):
                    continue
                children.append(entry.path)
        return sorted(children, key=lambda p: (Path(p).name.casefold(), Path(p).name))

    def _insert_pin_page(self, parent, position, offset):
        children = parent.data(self.CHILDREN_ROLE) or []
        depth = parent.data(self.DEPTH_ROLE) + 1
        end = min(len(children), offset + self.PAGE_SIZE)
        for value in children[offset:end]:
            self.results.insertItem(position, self._pin_item(Path(value), depth))
            position += 1
        if end < len(children):
            more = QListWidgetItem("    " * depth + "Xem th\u00eam\u2026")
            more.setData(self.DEPTH_ROLE, depth)
            more.setData(self.OFFSET_ROLE, end)
            self.results.insertItem(position, more)

    def _more_pin_children(self, item):
        row = self.results.row(item)
        offset = item.data(self.OFFSET_ROLE)
        depth = item.data(self.DEPTH_ROLE)
        if row < 0 or type(offset) is not int or type(depth) is not int:
            return
        parent = None
        for i in range(row - 1, -1, -1):
            candidate = self.results.item(i)
            if candidate.data(self.DEPTH_ROLE) == depth - 1:
                parent = candidate
                break
        if parent is None or not parent.data(self.EXPANDED_ROLE):
            return
        self.results.takeItem(row)
        self._insert_pin_page(parent, row, offset)
        if row < self.results.count():
            self.results.setCurrentRow(row)
        self._update_pin()

    def toggle_pin_row(self, item):
        if not self.pinned_only or item is None:
            return
        if item.data(self.PATH_ROLE) is None:
            self._more_pin_children(item)
            return
        row = self.results.row(item)
        if row < 0:
            return
        depth = item.data(self.DEPTH_ROLE)
        if item.data(self.EXPANDED_ROLE):
            while row + 1 < self.results.count():
                following = self.results.item(row + 1)
                if following.data(self.DEPTH_ROLE) <= depth:
                    break
                self.results.takeItem(row + 1)
            item.setData(self.EXPANDED_ROLE, False)
            item.setData(self.CHILDREN_ROLE, None)
        else:
            path = Path(item.data(self.PATH_ROLE))
            try:
                children = self._children(path)
            except OSError as exc:
                self.window.status_label.setText(
                    f"Kh\u00f4ng th\u1ec3 m\u1edf th\u01b0 m\u1ee5c {path}: {exc}")
                return
            item.setData(self.CHILDREN_ROLE, children)
            item.setData(self.EXPANDED_ROLE, True)
            self._insert_pin_page(item, row + 1, 0)
        self._pin_caption(item)
        self._update_pin()

    def open_current_pin(self):
        if not self.pinned_only:
            return
        item = self.results.currentItem()
        if item is None:
            return
        if item.data(self.PATH_ROLE) is None:
            self._more_pin_children(item)
        else:
            self.select(item)

    def select(self, item):
        value = item.data(self.PATH_ROLE) if item is not None else None
        if not value:
            return
        path = Path(value)
        busy = self.window._active_workers()
        if self.window.launch_workflow_version >= 3:
            busy = [w for w in busy if w not in (self.window._analysis_worker, self.window._preview_worker)]
        if busy or self.window._close_pending:
            self.window.status_label.setText("Đợi tác vụ hiện tại kết thúc trước khi đổi nguồn.")
            return
        if not path.is_dir():
            self.window.status_label.setText(f"Không tìm thấy thư mục {path}.")
            return
        if self.window.launch_workflow_version < 3 and path == self.active_source():
            return
        self.window._select_active_source(path)


class GalleryActions(QObject):
    def __init__(self, window, side):
        super().__init__(window)
        self.window = window
        self.folders = SourceFolders(window, side)
        self.menu = QMenu(window.settings_button)
        self.menu.setObjectName("otis-filter-menu")
        self.menu.setMinimumWidth(235)
        self.menu.setStyleSheet(
            "QMenu{background:#20252d;color:#dce1e9;border:1px solid #3c434e;padding:5px;}"
            "QMenu::item{padding:7px 14px;border-radius:3px;}"
            "QMenu::item:selected{background:#303742;}"
            "QMenu::item:disabled{color:#7f8999;}"
            "QMenu::separator{height:1px;background:#363e48;margin:5px;}"
        )
        self.menu_actions = {}
        for name, label, slot in (
            ("analyze", "Phân tích lại", self.analyze),
            ("source", "Mở thư mục đang lọc", self.open_source),
            ("source-folders", "Thư mục JPG / RAW…", self.choose_sources),
            ("settings", "Cài đặt lọc…", lambda: window.open_settings()),
            ("errors", "Kiểm tra lỗi…", lambda: window.open_errors()),
            ("report", "Lưu báo cáo lỗi", lambda: window.export_error_report()),
            ("return", "Trả ảnh đạt về chỗ cũ", self.recover),
        ):
            if name == "return":
                self.menu.addSeparator()
            action = self.menu.addAction(label)
            action.setObjectName("otis-filter-" + name)
            action.triggered.connect(slot)
            self.menu_actions[name] = action
        if window.launch_workflow_version >= 3:
            from PySide6.QtWidgets import QWidgetAction
            profiles = window.profiles
            switch = self.menu.addAction("Lọc theo gu cá nhân")
            switch.setCheckable(True)
            switch.setChecked(profiles.store.personal_enabled())
            selectors = QWidgetAction(self.menu)
            selectors.setDefaultWidget(profiles.selectors)
            self.menu.addAction(selectors)
            editor = self.menu.addAction("Thiết lập gu…", lambda: profiles.edit(0))
            rules = self.menu.addAction("Quyết định theo gu…", lambda: profiles.edit(1))

            def show_controls(enabled):
                for control in (selectors, editor, rules):
                    control.setVisible(enabled)
                profiles.update_status()

            def toggle_personal(enabled):
                profiles.store.set_personal_enabled(enabled)
                show_controls(enabled)

            show_controls(switch.isChecked())
            switch.toggled.connect(toggle_personal)
            from .studio_menu import add_scene_actions
            add_scene_actions(self.menu, window)
        self.menu.aboutToShow.connect(self.prepare_menu)
        window.settings_button.setMenu(self.menu)
        window.rescan_button.clicked.connect(self.analyze)
        window.transfer_button.clicked.connect(self.transfer)

        self.latest = None
        self.history_run = None
        self.history_card = QPushButton()
        self.history_card.setObjectName("otis-history-card")
        self.history_card.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.history_card.clicked.connect(self.reopen_latest)
        card = QVBoxLayout(self.history_card)
        card.setContentsMargins(9, 6, 9, 6)
        card.setSpacing(3)
        self.history_thumbs = QLabel()
        self.history_title = QLabel()
        self.history_title.setTextFormat(Qt.TextFormat.PlainText)
        self.history_counts = QLabel()
        self.history_counts.setWordWrap(True)
        self.history_counts.setObjectName("otis-history-counts")
        for widget in (self.history_thumbs, self.history_title, self.history_counts):
            widget.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            widget.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            card.addWidget(widget)
        side.addWidget(self.history_card)
        self.thumb_key = None
        self.counts = (0, 0)
        self.review_count = 0
        self.watched_workers = WeakSet()
        self.stale_targets = set()
        window.recovery_button.setText("Khôi phục mọi giao dịch…")
        window.recovery_button.setAccessibleName(window.recovery_button.text())
        side.addWidget(window.recovery_button)
        self.refresh_recovery()

        self.model_update = QTimer(self)
        self.model_update.setSingleShot(True)
        self.model_update.setInterval(40)
        self.model_update.timeout.connect(self.refresh)
        for signal in (window.model.modelReset, window.model.rowsInserted,
                       window.model.rowsRemoved, window.model.dataChanged):
            signal.connect(self._queue_model_update)
        # Worker handles can be replaced after a counter refresh (history hydration,
        # settings, transfer). This checks only the flags; it never scans the model.
        self.gate_timer = QTimer(self)
        self.gate_timer.setInterval(150)
        self.gate_timer.timeout.connect(self._refresh_gates)
        self.gate_timer.start()
        self.refresh_history()
        self.refresh()

    def _queue_model_update(self, *_):
        if not self.window._close_pending and self.window.analysis_finished and not self.model_update.isActive():
            self.model_update.start()

    def _idle(self):
        w = self.window
        return not (w._close_pending or w._history_loading or w._source_refresh_timer.isActive() or w._active_workers())

    def _has_preview(self):
        w = self.window
        return bool(w.preview_complete and self.folders.active_source() and w.model.analyses
                    and w.analyze_button.isEnabled())

    def can_analyze(self):
        w = self.window
        if w.launch_workflow_version >= 3:
            return w._has_selected_sources() and self._idle()
        return self._has_preview() and self._idle()

    def _can_choose_sources(self):
        return not self.window._close_pending and (
            self.window.launch_workflow_version >= 3 or self._idle()
        )

    def refresh_recovery(self):
        from .transfer_dialog import has_recovery_transactions
        self.window.recovery_button.setVisible(
            has_recovery_transactions(self.window.session_store.root / "transfer_journals"))

    def _is_stale(self, record):
        return (record.asset.asset_id in self.window._history_stale_ids
                or "METRICS_CACHE_STALE_REANALYZE" in record.diagnostics)

    def mark_stale(self, record):
        self.stale_targets.add(record_outcome(record))
        self._refresh_gates()

    def _refresh_outcomes(self, kept=None, rejected=None, review=None):
        w = self.window
        if kept is not None and rejected is not None and review is not None and not w.analysis_finished:
            self.review_count = review
            self.counts = kept, rejected
            self.stale_targets.clear()
            return
        counts = {True: 0, False: 0}
        review_count = 0
        stale = set()
        for row in w.model.analyses:
            target = record_outcome(row)
            if target is not None:
                counts[target] += 1
                if w.analysis_finished and self._is_stale(row):
                    stale.add(target)
            elif row.status == "OK":
                review_count += 1
        self.review_count = review_count
        self.counts = counts[True], counts[False]
        self.stale_targets = stale

    def _has_saved_run(self):
        w = self.window
        return bool(w.analysis_finished and w._active_catalog_run_id and w._active_source_folder())

    def can_transfer(self):
        if not self._has_saved_run() or not self._idle():
            return False
        self._refresh_outcomes()
        self._refresh_gates()
        keep = self.window.settings.transfer_target == "KEEP"
        if keep in self.stale_targets:
            self.window.status_label.setText(self.window.transfer_button.toolTip())
            return False
        return self.counts[0 if keep else 1] > 0

    def _refresh_gates(self):
        w = self.window
        if w._close_pending:
            return
        workers = w._active_workers()
        for worker in workers:
            if isinstance(worker, QThread) and worker not in self.watched_workers:
                self.watched_workers.add(worker)
                worker.finished.connect(self._refresh_gates)
        idle = not workers and not w._history_loading and not w._source_refresh_timer.isActive()
        if w.launch_workflow_version >= 3:
            available = w._has_selected_sources() and idle
            w.analyze_button.setEnabled(available)
            w.rescan_button.setEnabled(available and w._selected_source_matches_run())
        else:
            w.rescan_button.setEnabled(self._has_preview() and idle)
        keep = w.settings.transfer_target == "KEEP"
        count = self.counts[0 if keep else 1]
        label = f"Chuyển ảnh {'đạt' if keep else 'lỗi'} · {count}"
        if w.transfer_button.text() != label:
            w.transfer_button.setText(label)
            w.transfer_button.setAccessibleName(label)
        stale = keep in self.stale_targets
        reason = ("Có ảnh đã thay đổi trong nhóm này. Hãy phân tích lại trước khi chuyển."
                  if stale else label)
        w.transfer_button.setToolTip(reason)
        w.transfer_button.setAccessibleDescription(reason)
        w.transfer_button.setEnabled(idle and count > 0 and not stale and self._has_saved_run())
        w.recovery_button.setEnabled(idle)
        self.history_card.setEnabled(not w._other_history_workers() if w.launch_workflow_version >= 3 else idle)

    def prepare_menu(self):
        self.refresh()
        self.menu_actions["analyze"].setEnabled(self.can_analyze())
        source = self.window._active_source_folder()
        self.menu_actions["source"].setEnabled(bool(source and source.is_dir()))
        self.menu_actions["source-folders"].setEnabled(self._can_choose_sources())
        self.menu_actions["return"].setEnabled(self._idle() and source is not None)
        self.refresh_recovery()

    def refresh(self, *, kept=None, rejected=None, review=None):
        self.model_update.stop()
        w = self.window
        if w._close_pending:
            return
        self._refresh_outcomes(kept, rejected, review)
        self._refresh_gates()
        self.folders.set_sources(tuple(path for path in w._selected_source_roots() if path))
        if self.history_run != w._active_catalog_run_id:
            self.refresh_history()
        else:
            self._render_history()

    def refresh_history(self):
        w = self.window
        if w._close_pending:
            return
        runs = w.session_catalog.list_runs()
        self.history_run = w._active_catalog_run_id
        self.latest = runs[0] if runs else None
        paths = tuple(dict.fromkeys(path for run in runs for path in (run.source_root, run.raw_root)
                                    if path is not None))
        if paths != self.folders.catalog_paths:
            self.folders.catalog_paths = paths
            self.folders.render()
        self._render_history()

    def _render_history(self):
        entry = self.latest
        self.history_card.setVisible(entry is not None)
        if entry is None:
            return
        path = entry.source_root or entry.raw_root
        title = (path.name or str(path)) if path else entry.created_at_utc[:10]
        active = self.window.analysis_finished and entry.run_id == self.window._active_catalog_run_id
        kept = self.counts[0] if active else entry.kept
        rejected = self.counts[1] if active else entry.rejected
        review = self.review_count if active else entry.review_count
        summary = f"{entry.total} ảnh · {kept} ảnh đạt\n{rejected} lỗi · {review} cần duyệt"
        self.history_title.setText(title)
        self.history_counts.setText(summary)
        self.history_card.setToolTip(str(path or title))
        self.history_card.setAccessibleName(f"Mở phiên {title}, {summary}")
        # Only use verified thumbnails already hydrated by the session. The history
        # catalog stores metadata, so opening the app never decodes arbitrary originals.
        rows = self.window.model.analyses[:4] if active else []
        key = (entry.run_id, tuple((r.asset.asset_id, id(r.thumbnail_png)) for r in rows))
        if self.thumb_key == key:
            return
        self.thumb_key = key
        strip = QPixmap(156, 32)
        strip.fill(Qt.GlobalColor.transparent)
        painter = QPainter(strip)
        count = 0
        for record in rows:
            image = QPixmap()
            if record.thumbnail_png and image.loadFromData(record.thumbnail_png):
                crop = image.scaled(38, 32, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                    Qt.TransformationMode.SmoothTransformation)
                painter.drawPixmap(count * 39, 0, crop, (crop.width() - 38) // 2,
                                   (crop.height() - 32) // 2, 38, 32)
                count += 1
        painter.end()
        self.history_thumbs.setPixmap(strip)
        self.history_thumbs.setVisible(count > 0)
        self.history_card.setMinimumHeight(100 if count else 64)

    def reopen_latest(self):
        if not self._idle():
            return
        self.refresh_history()
        entry = self.latest
        if entry is None:
            return
        if any(path is not None and not path.is_dir() for path in (entry.source_root, entry.raw_root)):
            self.window.open_history()
        else:
            self.window.reopen_history_entry(entry)

    def analyze(self):
        w = self.window
        if self.can_analyze():
            fast = (w.analysis_finished and w._active_catalog_run_id is not None and w.launch_workflow_version >= 3
                    and w._selected_source_matches_run() and len(w._preview_assets) == len(w.model.analyses))
            if not fast or w.refilter_saved_run() is False:
                w.start_analysis()
        self._refresh_gates()

    def transfer(self):
        if self.can_transfer():
            self.window.open_transfer()
        self.refresh()

    def recover(self):
        if self._idle() and self.window._active_source_folder() is not None:
            self.window.open_recovery(album_only=True)

    def open_source(self):
        source = self.window._active_source_folder()
        if not source or not source.is_dir() or not QDesktopServices.openUrl(QUrl.fromLocalFile(str(source))):
            self.window.status_label.setText("Không thể mở thư mục nguồn.")

    def choose_sources(self):
        w = self.window
        if not self._can_choose_sources():
            return
        dlg = QDialog(w)
        dlg.setObjectName("otis-source-chooser")
        dlg.setWindowTitle("Thư mục JPG / RAW")
        dlg.setMinimumWidth(360)
        dlg.setStyleSheet(
            "QDialog{background:#161a20;} QLabel{color:#dce1e9;}"
            "QPushButton{background:#272d36;color:#dce1e9;border:1px solid #414956;"
            "border-radius:4px;padding:6px 12px;}"
        )
        body = QVBoxLayout(dlg)
        choice = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        choice.button(QDialogButtonBox.StandardButton.Close).setText("Đóng")
        choice.rejected.connect(dlg.reject)
        jpg, raw = w._selected_source_roots()
        options = (("JPG", jpg, w._browse_jpg), ("RAW", raw, w._browse_raw))
        if w.launch_workflow_version >= 3 and w.mode.currentIndex() != 2:
            options = (options[w.mode.currentIndex()],)
        for label, path, browse in options:
            name = QLabel(str(path) if path else "Chưa chọn")
            name.setTextFormat(Qt.TextFormat.PlainText)
            name.setWordWrap(True)
            button = QPushButton(f"Chọn thư mục {label}…")
            button.setObjectName("otis-choose-" + label.lower())
            def choose(checked=False, action=browse):
                dlg.accept()
                if self._can_choose_sources():
                    action()
            button.clicked.connect(choose)
            body.addWidget(name)
            body.addWidget(button)
        body.addWidget(choice)
        dlg.exec()
        dlg.deleteLater()


def install_actions(window, side: QVBoxLayout):
    window.otis_actions = GalleryActions(window, side)
    from .studio_preferences import install_studio_action
    install_studio_action(window)
    return window.otis_actions
