"""Native OTIS review workspace. Commands still use MainWindow's workflow methods."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import os

from PySide6.QtCore import QByteArray, QDir, QEvent, QModelIndex, QObject, QRect, QSortFilterProxyModel, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QIcon, QKeySequence, QPainter, QPixmap, QShortcut, QStandardItem, QStandardItemModel
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QFileSystemModel, QHBoxLayout, QLabel, QLineEdit,
    QProgressBar, QPushButton, QScrollArea, QSizePolicy, QSlider, QStackedLayout, QTreeView,
    QStyle, QStyleOptionButton, QStyleOptionComboBox, QStyleOptionViewItem, QStylePainter, QStyledItemDelegate,
    QVBoxLayout, QWidget,
)

from ..photo_grid import PhotoGrid
from .live_lanes import LiveLanePanel
from .progress_page import progress_value
from ..workflows.events import RunPhase
from .switch_control import SwitchControl


BUTTON_STYLE = """
QPushButton {
    color:#d5dbe3; background:#20242c; border:1px solid #343b47;
    border-radius:5px; padding:4px 9px; font:600 12px 'Segoe UI';
}
QPushButton:hover { background:#2d333d; border-color:#505866; }
QPushButton:pressed { background:#171b22; }
QPushButton[otisRole="primary"] {
    background:#d7b66d; color:#211a0d; border-color:#d7b66d; font-weight:600;
}
QPushButton[otisRole="primary"]:hover { background:#e7c886; }
QPushButton[otisRole="ghost"], QPushButton[otisRole="segment"] {
    background:transparent; color:#aeb7c5; border:1px solid transparent; padding:3px 6px;
}
QPushButton[otisRole="ghost"]:hover, QPushButton[otisRole="segment"]:hover {background:#292f39;}
QPushButton[otisRole="segment"]:checked {
    background:#30291b; border:1px solid #75603a; color:#ecd39f;
}
QPushButton#otisNeedsReview {color:#ecc38b; font-weight:600;}
QPushButton#otisNeedsReview:checked {background:#40321e; border-color:#b28950;}
QPushButton[otisRole="reject"] {color:#f2a5aa; background:#352128; border-color:#66393f;}
QPushButton:disabled, QPushButton[otisRole="primary"]:disabled {
    background:#1a1e24; color:#939ca9; border-color:#2e333c;
}
QPushButton[otisRole="ghost"]:disabled {background:transparent; border-color:transparent;}
QPushButton:focus {border:2px solid #e9cb8a;}
"""

ROOT_STYLE = """
QWidget#root {background:#0b0d11;}
QLabel {color:#e5e7eb; font:12px 'Segoe UI'; background:transparent;}
QWidget#otisHeader {background:#16191f; border-bottom:1px solid #2d323c;}
QLabel#otisWordmark {font:700 17px 'Segoe UI'; color:#f0f1f3;}
QWidget#otisSidebar {background:#101318; border-right:1px solid #292e37;}
QTreeView {background:#101318; color:#b9c1cd; border:0; outline:0; font:12px 'Segoe UI';}
QTreeView::item {height:25px; padding:0px 2px; border-radius:4px;}
QTreeView::item:selected {background:#30291b; color:#ecd39f;}
QLabel#otisSideHeading {font:600 13px 'Segoe UI'; color:#dde2e9;}
QLabel#otisTitle {font:600 21px 'Segoe UI'; color:#f0f1f3;}
QLabel#otisMuted, QLabel#otisFooterStatus {color:#a6aebc; font:12px 'Segoe UI';}
QLabel#otisStats {color:#a7b0bd; font:11px 'Segoe UI';}
QLineEdit, QComboBox {
    background:#1c2027; color:#d6dce5; border:1px solid #343b46;
    border-radius:5px; padding:4px 7px; font:12px 'Segoe UI'; selection-background-color:#705a34;
}
QComboBox QAbstractItemView, QMenu {background:#20252d; color:#d6dce5; selection-background-color:#54472e;}
QLineEdit#otisSourcePath {background:#101318; border-color:#252a33;}
QWidget#otisSegments {background:#1c2027; border-radius:5px;}
QWidget#otisToolbar {border-bottom:1px solid #282d36;}
QWidget#otisProgress {background:#1a1e25; border:1px solid #333a45; border-radius:7px;}
QProgressBar {background:#2b313a; border:0; border-radius:3px;}
QProgressBar::chunk {background:#d7b66d; border-radius:3px;}
QSlider::groove:horizontal {height:3px; background:#454b55; border-radius:1px;}
QSlider::sub-page:horizontal {background:#ad925c;}
QSlider::handle:horizontal {background:#dec48a; width:11px; margin:-4px 0; border-radius:5px;}
QWidget#otisBatch {background:#171b21; border-top:1px solid #494232;}
QWidget#otisFooter {border-top:1px solid #232831;}
QLabel#otisEmptyTitle {font:600 16px 'Segoe UI'; color:#c6ccd6;}
QScrollBar:vertical {background:#13161b; width:9px;}
QScrollBar::handle:vertical {background:#3a414d; border-radius:4px; min-height:20px;}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {height:0;}
"""

# The line icons use the same shapes as the approved workspace.
_PATHS = {
    "folder": "M3 9V5a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v1M3 9h19l-3 11H3z",
    "transfer": "M3 8V5h7l2 3h9v12H3zM8 14h8m-3-3 3 3-3 3",
    "undo": "m9 4-6 5 6 5M3 9h11a6 6 0 0 1 0 12",
    "redo": "m15 4 6 5-6 5M21 9H10a6 6 0 0 0 0 12",
    "layers": "m12 3 9 5-9 5-9-5zM3 12l9 5 9-5M3 16l9 5 9-5",
    "sliders": "M4 3v7M4 14v7M12 3v12M12 19v2M20 3v2M20 9v12M1 10h6v4H1zM9 15h6v4H9zM17 5h6v4h-6z",
    "refresh": "M20 7a9 9 0 0 0-15 0L2 10M2 4v6h6M4 17a9 9 0 0 0 15 0l3-3M22 20v-6h-6",
    "gear": ("m10 3-1 2-2 1-2-.4-2 3 1.5 2v2.8l-1.5 2 2 3 2-.4 2 1 1 2h4l1-2 "
             "2-1 2 .4 2-3-1.5-2v-2.8l1.5-2-2-3-2 .4-2-1-1-2z "
             "M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0"),
    "grid": "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
    "image": "M3 3h18v18H3zM3 16l5-5 5 5 3-3 5 5M16 8h.3",
    "list": "M8 5h13M8 12h13M8 19h13M2 4h2v2H2zM2 11h2v2H2zM2 18h2v2H2z",
    "check": "m5 12 4 4L19 6",
    "close": "m6 6 12 12M6 18 18 6",
    "bell": "M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9m-9 12a3 3 0 0 0 6 0",
    "forward": "m10 5 7 7-7 7",
    "back": "m14 5-7 7 7 7",
    "play": "m8 4 12 8-12 8z",
}


@lru_cache(maxsize=48)
def icon(name, color="#b5becb"):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
           f'<path d="{_PATHS[name]}" fill="none" stroke="{color}" stroke-width="1.7" '
           'stroke-linecap="round" stroke-linejoin="round"/></svg>')
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    QSvgRenderer(QByteArray(svg.encode())).render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(2)
    return QIcon(pixmap)


def button(text, on_click=None, secondary=False):
    control = QPushButton(text)
    control.setProperty("otisRole", "default" if secondary else "primary")
    control.setAccessibleName(text)
    control.setCursor(Qt.CursorShape.PointingHandCursor)
    control.setMinimumHeight(30)
    control.setStyleSheet(BUTTON_STYLE)
    if on_click is not None:
        control.clicked.connect(on_click)
    return control


def action(label, callback=None, *, glyph=None, role="default", icon_only=False):
    control = button(label, callback, secondary=role != "primary")
    control.setProperty("otisRole", role)
    control.setToolTip(label)
    if glyph:
        color = "#211a0d" if role == "primary" else "#d7b66d"
        control.setIcon(icon(glyph, color))
        control.setIconSize(QSize(15, 15))
    if icon_only:
        control.setText("")
        control.setFixedWidth(30)
    return control


def row(name="", *, margins=(0, 0, 0, 0), spacing=6):
    frame = QWidget()
    frame.setObjectName(name)
    layout = QHBoxLayout(frame)
    layout.setContentsMargins(*margins)
    layout.setSpacing(spacing)
    return frame, layout


def segments(parent_layout, controls, *, spacing=1):
    frame, layout = row("otisSegments", margins=(2, 2, 2, 2), spacing=spacing)
    group = QButtonGroup(frame)
    for control in controls:
        control.setCheckable(True)
        control.setMinimumHeight(25)
        group.addButton(control)
        layout.addWidget(control)
    parent_layout.addWidget(frame)
    return frame


def make_header(window, outer):
    frame, header = row("otisHeader", margins=(20, 0, 18, 0))
    frame.setFixedHeight(46)
    wordmark = QLabel('OTIS<span style="color:#e8d2a0;font-weight:400">_CULLING</span>')
    wordmark.setObjectName("otisWordmark")
    wordmark.setAccessibleName("OTIS_CULLING")
    if window.launch_workflow_version >= 3:
        from .brand import application_icon
        logo = QLabel()
        logo.setObjectName("otisBrandIcon")
        logo.setAccessibleName("OTIS_CULLING")
        logo.setPixmap(application_icon().pixmap(34, 34))
        header.addWidget(logo)
    else:
        header.addWidget(wordmark)  # the legacy header has no icon, so it keeps the name
    header.addStretch()
    from .background_tasks import NotificationBell
    window.notification_bell = NotificationBell(window.task_manager, window)
    window.notification_bell.activated.connect(window._activate_notification)
    window.notification_bell.setVisible(window.launch_workflow_version >= 3)
    header.addWidget(window.notification_bell)
    outer.addWidget(frame)
    return header


class SourceDirectoryProxy(QSortFilterProxyModel):
    """Filter dot-prefixed directory basenames, including nested folders."""

    def filterAcceptsRow(self, source_row, source_parent):
        fs = self.sourceModel()
        index = fs.index(source_row, 0, source_parent)
        return not fs.fileName(index).startswith(".")


class SourceTree(QTreeView):
    """Only an explicit confirmation emits a source directory."""

    sourceSelected = Signal(QModelIndex)

    def can_confirm(self):
        proxy = self.model()
        index = proxy.mapToSource(self.currentIndex())
        fs = proxy.sourceModel()
        return index.isValid() and bool(fs.filePath(index)) and fs.isDir(index)

    def confirm_selection(self):
        if self.can_confirm():
            self.sourceSelected.emit(self.currentIndex())

    def expand_startup_path(self, window):
        """Expand a single local ancestor chain, without setting current selection."""
        def local_path(path):
            if not path or not path.is_absolute() or any(p.startswith(".") for p in path.parts):
                return False
            if os.name == "nt":
                # Do not probe UNC or mapped network shares at startup.
                if len(path.drive) != 2 or not path.drive.endswith(":"):
                    return False
                import ctypes
                if ctypes.windll.kernel32.GetDriveTypeW(str(Path(path.anchor))) not in (2, 3):
                    return False
            try:
                return path.is_dir()
            except OSError:
                return False

        home = Path.home()
        runs = window.session_catalog.list_runs()
        latest = runs[0] if runs else None
        candidates = (latest.source_root, latest.raw_root) if latest else ()
        target = next((p for p in candidates if local_path(p)), None)
        recent = target is not None
        fallback = (list(reversed(home.parents)) + [home])[:4] if local_path(home) else []
        chain = (list(reversed(target.parents)) + [target])[:16] if recent else list(fallback)
        if not chain:
            return
        fs = self.model().sourceModel()
        timer = QTimer(self)
        timer.setInterval(150)
        attempts = 0

        def stop(*_):
            timer.stop()
            chain.clear()
            try:
                fs.directoryLoaded.disconnect(advance)
            except (RuntimeError, TypeError):
                pass

        def advance(*_):
            nonlocal attempts, recent
            if not chain or getattr(window, "_close_pending", False):
                stop()
                return
            if attempts >= 40:
                if recent and fallback:
                    # A valid disk path may still be hidden or inaccessible to the model.
                    chain[:] = fallback
                    recent = False
                    attempts = 0
                else:
                    stop()
                    return
            attempts += 1
            index = self.model().mapFromSource(fs.index(str(chain[0])))
            if not index.isValid():
                return
            self.expand(index)
            chain.pop(0)
            if not chain:
                stop()

        timer.timeout.connect(advance)
        fs.directoryLoaded.connect(advance)
        self.collapsed.connect(stop)
        self.sourceSelected.connect(stop)
        self.pressed.connect(stop)
        timer.start()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if not event.isAutoRepeat():
                self.confirm_selection()
            event.accept()
            return
        super().keyPressEvent(event)


def make_sidebar(window, body):
    sidebar = QWidget()
    sidebar.setObjectName("otisSidebar")
    side = QVBoxLayout(sidebar)
    side.setContentsMargins(14, 16, 14, 14)
    side.setSpacing(8)
    title = QLabel("This PC")
    title.setObjectName("otisSideHeading")
    side.addWidget(title)

    window.folder_model = QFileSystemModel(window)
    window.folder_model.setFilter(QDir.Filter.AllDirs | QDir.Filter.Drives | QDir.Filter.NoDotAndDotDot)
    window.folder_model.setRootPath("")
    window.tree = SourceTree()
    window.folder_proxy = SourceDirectoryProxy(window.tree)
    window.folder_proxy.setSourceModel(window.folder_model)
    window.tree.setModel(window.folder_proxy)
    window.tree.setAccessibleName("This PC")
    window.tree.setHeaderHidden(True)
    window.tree.setIndentation(13)
    window.tree.setUniformRowHeights(True)
    for column in (1, 2, 3):
        window.tree.hideColumn(column)
    window.tree.sourceSelected.connect(window._tree_clicked)
    if window.launch_workflow_version >= 3:
        window.tree.expand_startup_path(window)
    side.addWidget(window.tree, 1)

    history, history_row = row()
    history_row.addWidget(QLabel("Đã lọc"))
    history_row.addStretch()
    window.history_button = action("Xem tất cả", window.open_history, role="ghost")
    window.history_button.setAccessibleName("Xem tất cả phiên đã lọc")
    history_row.addWidget(window.history_button)
    side.addWidget(history)
    window.recovery_button = action("Khôi phục giao dịch…", window.open_recovery)
    window.recovery_button.setParent(sidebar)
    window.recovery_button.hide()
    body.addWidget(sidebar)
    return sidebar, side


def make_heading(window, layout):
    frame, heading = row(spacing=5)
    frame.setMinimumHeight(49)
    title = QLabel("Lọc ảnh")
    title.setObjectName("otisTitle")
    heading.addWidget(title)
    heading.addStretch()
    window.undo_button = action("Hoàn tác", window.undo_review, glyph="undo", role="ghost", icon_only=True)
    window.redo_button = action("Làm lại", window.redo_review, glyph="redo", role="ghost", icon_only=True)
    for control, sequence in ((window.undo_button, QKeySequence.StandardKey.Undo),
                              (window.redo_button, QKeySequence.StandardKey.Redo)):
        control.setToolTip(f"{control.accessibleName()} ({QKeySequence(sequence).toString()})")
        QShortcut(sequence, window, activated=control.click)
        heading.addWidget(control)
    from .merge_review import open_active_merge_review
    window.merge_button = action("Nhóm cần ghép (0)", lambda: open_active_merge_review(window), role="ghost")
    window.group_button = action("Nhóm trùng", window.open_group_review, glyph="layers", role="ghost")
    window.group_button.setToolTip("Mở nhóm của ảnh đang chọn để so các tấm và đổi ảnh đại diện.")
    window.settings_button = action("Cài đặt lọc", glyph="sliders")
    window.analyze_button = action("Phân tích", window.start_analysis, glyph="play")
    window.analyze_button.setEnabled(False)
    window.rescan_button = action("Lọc lại", glyph="refresh")
    window.transfer_button = action("Chuyển ảnh đạt", glyph="transfer", role="primary")
    window.transfer_button.setEnabled(False)
    for control in (window.group_button, window.merge_button, window.settings_button, window.analyze_button,
                    window.rescan_button, window.transfer_button):
        heading.addWidget(control)
    window.errors_button = action("Kiểm tra lỗi", window.open_errors)
    window.errors_button.setParent(frame)
    window.errors_button.hide()
    layout.addWidget(frame)


def make_sourcebar(window, layout):
    frame, pathbar = row(spacing=6)
    frame.setMinimumHeight(36)
    window.back_button = action("Quay lại", window.back_to_home, glyph="back", icon_only=True, role="ghost")
    window.browse_button = action("Duyệt thư mục…", window._browse, glyph="folder", role="ghost")
    window.path_entry = QLineEdit()
    window.path_entry.setObjectName("otisSourcePath")
    window.path_entry.setPlaceholderText("Chọn thư mục JPG hoặc RAW…")
    window.path_entry.setMinimumWidth(75)
    window.path_entry.returnPressed.connect(window._path_entered)
    pathbar.addWidget(window.back_button)
    pathbar.addWidget(window.browse_button)
    pathbar.addWidget(window.path_entry, 1)
    window.source_count = QLabel()
    window.source_count.setObjectName("otisMuted")
    pathbar.addWidget(window.source_count)
    window.raw_folder_label = QLabel()
    window.raw_folder_label.setObjectName("otisMuted")
    window.raw_folder_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    pathbar.addWidget(window.raw_folder_label, 1)
    window.raw_folder_button = action("RAW…", window._browse_raw)
    window.raw_folder_button.setAccessibleName("Chọn thư mục RAW riêng")
    pathbar.addWidget(window.raw_folder_button)
    window.mode = QComboBox()
    window.mode.addItems(["JPG + RAW", "Chỉ RAW"])
    if window.launch_workflow_version >= 3:
        window.mode.addItem("JPG + RAW · Hai thư mục")
    window.mode.setCurrentIndex(1 if window.settings.source_mode == "RAW_ONLY" else 0)
    window.mode.currentIndexChanged.connect(window._source_mode_changed)
    window.mode.setToolTip("Chế độ ảnh nguồn")
    window._refresh_raw_source_label()
    pathbar.addWidget(window.mode)
    layout.addWidget(frame)
    if window.launch_workflow_version >= 3:
        from .profile_editor import ProfileController
        controls, profile_layout = row(spacing=6)
        window.profiles = ProfileController(window, profile_layout)
        profile_layout.addStretch(1)
        layout.addWidget(controls)


_FILTER_SECTION = Qt.ItemDataRole.UserRole + 1
_FILTER_LABEL = Qt.ItemDataRole.UserRole + 2
_FILTER_COUNT = Qt.ItemDataRole.UserRole + 3
_FILTER_INCLUDED = Qt.ItemDataRole.UserRole + 4


class TagFilterProxy(QSortFilterProxyModel):
    def __init__(self, parent):
        super().__init__(parent)
        self.selected_key = "ANY"
        self.excluded_keys = frozenset()
        self.setSortRole(_FILTER_COUNT)
        self.setFilterRole(_FILTER_COUNT)

    def select(self, key):
        if self.selected_key != key:
            self.selected_key = key
            self.invalidateFilter()

    def filterAcceptsRow(self, source_row, parent):
        index = self.sourceModel().index(source_row, 0, parent)
        count = index.data(_FILTER_COUNT)
        key = index.data(Qt.ItemDataRole.UserRole)
        return count is None or count > 0 or key == self.selected_key or key in self.excluded_keys

    def set_exclusions(self, keys):
        keys = frozenset(keys)
        if keys != self.excluded_keys:
            self.excluded_keys = keys
            self.invalidateFilter()

    def lessThan(self, left, right):
        def order(index):
            count = index.data(_FILTER_COUNT)
            return (index.data(_FILTER_SECTION), count is not None, -(count or 0),
                    (index.data(_FILTER_LABEL) or "").casefold(), index.data(Qt.ItemDataRole.UserRole) or "")
        return order(left) < order(right)


class TagCheckboxDelegate(QStyledItemDelegate):
    """Paint a distinct checkbox at the right of the reason/tag popup row."""

    @staticmethod
    def checkbox_rect(rect):
        return QRect(rect.right() - 21, rect.center().y() - 8, 17, 17)

    def paint(self, painter, option, index):
        included = index.data(_FILTER_INCLUDED)
        if included is None:
            super().paint(painter, option, index)
            return
        text_option = QStyleOptionViewItem(option)
        text_option.rect = option.rect.adjusted(0, 0, -27, 0)
        super().paint(painter, text_option, index)
        checkbox = QStyleOptionButton()
        checkbox.rect = self.checkbox_rect(option.rect)
        checkbox.state = QStyle.StateFlag.State_Enabled | (
            QStyle.StateFlag.State_On if included else QStyle.StateFlag.State_Off)
        widget = option.widget or self.parent()
        widget.style().drawPrimitive(QStyle.PrimitiveElement.PE_IndicatorCheckBox, checkbox, painter, widget)


class FilterPicker(QComboBox):
    """Keep the compact menu caption stable while retaining its actual selected key."""

    CAPTION = "Thêm bộ lọc…"

    def paintEvent(self, event):
        painter = QStylePainter(self)
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        option.currentText = self.CAPTION
        painter.drawComplexControl(QStyle.ComplexControl.CC_ComboBox, option)
        painter.drawControl(QStyle.ControlElement.CE_ComboBoxLabel, option)


class GalleryFilterControls(QObject):
    """Maintain stable section headings and rank choices by the selected category counts."""

    def __init__(self, window):
        from .review_filters import HIDDEN_CODES, HIDDEN_GALLERY_SIGNS, LABELS, QUICK_FILTERS, SIGN_ALIASES
        super().__init__(window.detail_filter)
        self.window = window
        self.picker = window.detail_filter
        self.source_model = QStandardItemModel(self.picker)
        self.proxy_model = TagFilterProxy(self.picker)
        self.proxy_model.setSourceModel(self.source_model)
        self.picker.setModel(self.proxy_model)
        self.popup_view = self.picker.view()
        self.popup_view.setItemDelegate(TagCheckboxDelegate(self.popup_view))
        self.popup_view.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.popup_view.installEventFilter(self)
        self.popup_view.viewport().installEventFilter(self)
        self._items = {}
        self.labels = dict(window._issue_button_labels)
        self.buttons = dict(window.issue_buttons)
        self.category = None
        self.chip_categories = {}
        self.last_counts = {}
        any_item = QStandardItem("Thêm bộ lọc…")
        any_item.setData("ANY", Qt.ItemDataRole.UserRole)
        any_item.setData(0, _FILTER_SECTION)
        self.source_model.appendRow(any_item)
        self._items["ANY"] = any_item
        # Overview chips are broader predicates than tag/CODE in review_filters.
        # Mirror their EXACT keys in the menu instead of aliasing their export masks.
        self._add_heading("Lọc nhanh · giống thanh bên ngoài", 1)
        for key, label in window._issue_button_labels.items():
            if key != "ANY":
                self._add_choice(key, label, section=1)
        for kind, heading, section in (("why", "Lý do chính · mỗi ảnh một lý do", 2),
                                       ("tag", "Dấu hiệu · một ảnh có thể có nhiều", 3)):
            self._add_heading(heading, section)
            for code in sorted(LABELS, key=LABELS.get):
                if code in SIGN_ALIASES or (kind == "tag" and code in HIDDEN_CODES):
                    continue
                if code in HIDDEN_GALLERY_SIGNS and (kind == "tag" or code != "REPRESENTATIVE"):
                    continue
                label = "Chọn từ nhóm trùng" if code == "REPRESENTATIVE" else LABELS[code]
                self._add_choice(f"{kind}/{code}", label, section=section)
        for category, codes in QUICK_FILTERS.items():
            for code in codes:
                key = "tag/" + code
                chip = action(LABELS[code], lambda checked=False, value=key: window.set_issue_filter(value), role="segment")
                chip.setCheckable(True)
                chip.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
                chip.setProperty("filterKey", key)
                chip.hide()
                window.quick_filter_strip.layout().addWidget(chip)
                window.extra_signs.append(chip)
                self.buttons[key] = chip
                self.chip_categories[key] = category
        self.proxy_model.sort(0)
        for chip in window.issue_buttons.values():
            chip.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            chip.setToolTip("Số ảnh riêng biệt trong mục đang chọn. Một ảnh có thể có nhiều dấu hiệu.")
        self.checkboxes = {}
        strip = window.quick_filter_strip.layout()
        for key, chip in self.buttons.items():
            if key == "ANY" or self.chip_categories.get(key, "KEEP") != "KEEP":
                continue
            check = QCheckBox()
            check.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            check.setChecked(True)
            check.setAccessibleName("Xuất ảnh · " + self.labels.get(key, key))
            check.setToolTip("Bỏ tích để ẩn ảnh Đạt có dấu hiệu này và không COPY ảnh đó.")
            check.toggled.connect(lambda included, k=key: self._toggle_exclusion(k, included))
            check.hide()
            strip.insertWidget(strip.indexOf(chip) + 1, check)
            self.checkboxes[key] = check
        self.reset_button = action("Đặt lại", lambda: self._set_exclusions(frozenset()), role="ghost")
        self.reset_button.setAccessibleName("Đặt lại tag xuất ảnh Đạt")
        self.reset_button.hide()
        self.reset_button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        window.issue_strip.layout().addWidget(self.reset_button)

    def _set_exclusions(self, keys):
        w = self.window
        if self.category != "KEEP" or not w.analysis_finished or w._history_loading:
            w._refresh_issue_counts()
            return
        w.model.set_excluded_keep_keys(keys)
        w._refresh_issue_counts()
        w.otis_actions._refresh_outcomes()
        w.otis_actions._refresh_gates()

    def _toggle_exclusion(self, key, included):
        keys = set(self.window.model.excluded_keep_keys)
        if included:
            keys.discard(key)
        else:
            keys.add(key)
        self._set_exclusions(keys)

    def eventFilter(self, watched, event):
        if self.category == "KEEP":
            typ = event.type()
            if watched is self.popup_view.viewport() and typ in (
                    QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease, QEvent.Type.MouseButtonDblClick):
                if event.button() == Qt.MouseButton.LeftButton:
                    pos = event.position().toPoint()
                    index = self.popup_view.indexAt(pos)
                    included = index.data(_FILTER_INCLUDED)
                    if included is not None and TagCheckboxDelegate.checkbox_rect(self.popup_view.visualRect(index)).contains(pos):
                        if typ == QEvent.Type.MouseButtonRelease:
                            self._toggle_exclusion(index.data(Qt.ItemDataRole.UserRole), not included)
                        return True
            if watched is self.popup_view and typ == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Space:
                index = self.popup_view.currentIndex()
                included = index.data(_FILTER_INCLUDED)
                if included is not None:
                    self._toggle_exclusion(index.data(Qt.ItemDataRole.UserRole), not included)
                    return True
        return super().eventFilter(watched, event)

    def _add_heading(self, label, section):
        header = QStandardItem(label)
        header.setEnabled(False)
        header.setSelectable(False)
        header.setData(section, _FILTER_SECTION)
        self.source_model.appendRow(header)

    def _add_choice(self, key, label, *, section=None):
        item = QStandardItem(f"{label} · 0")
        item.setData(key, Qt.ItemDataRole.UserRole)
        item.setData(section if section is not None else (2 if key.startswith("why/") else 3), _FILTER_SECTION)
        item.setData(label, _FILTER_LABEL)
        item.setData(0, _FILTER_COUNT)
        self._items[key] = item
        self.labels[key] = label
        self.source_model.appendRow(item)

    def source_index_for(self, key):
        item = self._items.get(key)
        return item.index() if item is not None else QModelIndex()

    def proxy_row_for(self, key):
        return self.proxy_model.mapFromSource(self.source_index_for(key)).row()

    def select_key(self, key):
        self.proxy_model.select(key)
        self.picker.setCurrentIndex(max(0, self.proxy_row_for(key)))
        active = self.labels.get(key, key)
        tooltip = "Mỗi ảnh có một lý do chính. Một ảnh có thể có nhiều dấu hiệu."
        if key != "ANY":
            tooltip += "\nĐang xem: " + active
        self.picker.setToolTip(tooltip)
        self.picker.setAccessibleDescription("Đang xem: " + active)

    def refresh(self, category, index):
        for key in sorted(index.extra_keys - self._items.keys()):
            kind, code = key.split("/", 1)
            label = ("Lý do · " if kind == "why" else "Dấu hiệu · ") + code
            self._add_choice(key, label)
        if self.category != category:
            for key, owner in self.chip_categories.items():
                self.buttons[key].setVisible(category == owner)
            self.category = category
        counts = index.counts[category]
        excluded = self.window.model.excluded_keep_keys
        # Only the overview label follows the export mask; tag and outcome counts
        # stay anchored to the original result so excluded tags can be restored.
        any_count = counts["ANY"]
        if category == "KEEP" and excluded:
            from .review_filters import eligible_keep_ids
            any_count = len(eligible_keep_ids(index, excluded))
        editable = category == "KEEP" and self.window.analysis_finished and not self.window._history_loading
        self.proxy_model.set_exclusions(excluded if category == "KEEP" else ())
        self.reset_button.setVisible(category == "KEEP")
        self.reset_button.setEnabled(editable and bool(excluded))
        for key, label in self.labels.items():
            count = any_count if key == "ANY" else counts[key]
            checkbox_visible = editable and key != "ANY" and (count > 0 or key in excluded)
            if (item := self._items.get(key)) is not None and key != "ANY":
                included = key not in excluded if checkbox_visible else None
                if item.data(_FILTER_INCLUDED) != included:
                    item.setData(included, _FILTER_INCLUDED)
                    item.setData("Tích để xuất ảnh · " + ("đang bật" if included else "đang tắt") if included is not None else "", Qt.ItemDataRole.AccessibleDescriptionRole)
            if (check := self.checkboxes.get(key)) is not None:
                check.setVisible(checkbox_visible)
                was = check.blockSignals(True)
                check.setChecked(key not in excluded)
                check.blockSignals(was)
            if self.last_counts.get(key) == count:
                continue
            self.last_counts[key] = count
            if key != "ANY" and (item := self._items.get(key)) is not None:
                item.setData(count, _FILTER_COUNT)
                item.setText(f"{label} · {count}")
            if key in self.buttons:
                button = self.buttons[key]
                title = f"{label} {count}"
                button.setText(title)
                button.setToolTip(title)
                button.setAccessibleName(title)
                button.setMinimumWidth(button.sizeHint().width())
        # The button is fixed-width; the menu itself has space for full labels and checks.
        metrics = self.popup_view.fontMetrics()
        widest = max(metrics.horizontalAdvance(self.source_model.item(row).text())
                     for row in range(self.source_model.rowCount()))
        screen = self.picker.screen()
        available = screen.availableGeometry().width() - 32 if screen else widest + 60
        self.popup_view.setMinimumWidth(max(self.picker.width(), min(widest + 60, available)))


def make_toolbar(window, layout):
    frame = QWidget()
    frame.setObjectName("otisToolbar")
    window.gallery_toolbar = frame
    controls = QVBoxLayout(frame)
    controls.setContentsMargins(0, 4, 0, 6)
    controls.setSpacing(4)
    bar = QHBoxLayout()
    controls.addLayout(bar)

    window.all_btn = action("Tất cả 0", lambda: window.set_filter("ALL"), role="segment")
    window.rej_btn = action("Lỗi 0", lambda: window.set_filter("REJECT"), role="segment")
    window.keep_btn = action("Đạt 0", lambda: window.set_filter("KEEP"), role="segment")
    window.review_btn = action("Cần duyệt 0", lambda: window.set_filter("REVIEW"), role="segment")
    window.review_btn.setObjectName("otisNeedsReview")
    compact = window.launch_workflow_version >= 3
    if compact:
        segments(bar, [window.keep_btn, window.review_btn, window.rej_btn], spacing=8)
        window.all_btn.setParent(frame)
        window.all_btn.hide()
    else:
        segments(bar, [window.all_btn, window.review_btn, window.rej_btn, window.keep_btn])
    window._issue_button_labels = {"ANY": "Mọi ảnh", "BLUR": "Mờ / rung", "EYES_CLOSED": "Mắt", "DUPLICATE": "Trùng / cùng khoảnh khắc"}
    window.issue_buttons = {
        code: action(label, lambda checked=False, value=code: window.set_issue_filter(value), role="segment")
        for code, label in window._issue_button_labels.items()
    }
    evidence = QHBoxLayout()
    controls.addLayout(evidence)
    if compact:
        window.issue_strip, issue_layout = row("otisSegments", margins=(2, 2, 2, 2))
        evidence.addWidget(window.issue_strip, 1)
        quick_holder, quick_layout = row(spacing=0)
        window.quick_filter_strip = segments(quick_layout, window.issue_buttons.values(), spacing=4)
        quick_layout.addStretch(1)
        quick_scroll = QScrollArea()
        quick_scroll.setWidgetResizable(True)
        quick_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        quick_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        quick_scroll.setStyleSheet("QScrollArea { background:transparent; border:0; }"
                                   "QScrollBar:horizontal { height:8px; background:#171b21; }"
                                   "QScrollBar::handle:horizontal { background:#454b55; min-width:24px; border-radius:4px; }"
                                   "QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width:0; }")
        quick_scroll.setWidget(quick_holder)
        issue_layout.addWidget(quick_scroll, 1)
    else:
        window.issue_strip = segments(evidence, window.issue_buttons.values())
        window.quick_filter_strip = window.issue_strip
    evidence_label = QLabel("Dấu hiệu")
    evidence_label.setObjectName("otisMuted")
    window.quick_filter_strip.layout().insertWidget(0, evidence_label)
    window.issue_strip.setAccessibleName("Dấu hiệu trong nhóm ảnh đang xem")
    window.detail_filter = FilterPicker() if compact else QComboBox()
    window.detail_filter.setAccessibleName("Lọc theo lý do chính hoặc từng dấu hiệu")
    if compact:
        window.detail_filter.setFixedWidth(max(152, window.detail_filter.fontMetrics().horizontalAdvance(FilterPicker.CAPTION) + 44))
    else:
        window.detail_filter.setMaximumWidth(310)
    window.detail_filter.setToolTip("Mỗi ảnh có một lý do chính. Một ảnh có thể có nhiều dấu hiệu.")
    window.detail_filter.activated.connect(lambda i: window.set_issue_filter(window.detail_filter.itemData(i) or "ANY"))
    window.extra_signs = []
    if compact:
        window.filter_controls = GalleryFilterControls(window)
        chip_height = max(chip.sizeHint().height() for chip in window.filter_controls.buttons.values())
        quick_scroll.setFixedHeight(chip_height + 6 + quick_scroll.horizontalScrollBar().sizeHint().height())
    window.context_count = QLabel()
    window.context_count.setObjectName("otisMuted")
    if compact:
        # Only the quick chips can scroll/shrink. Reset and picker stay at the right.
        window.issue_strip.layout().addWidget(window.context_count)
        window.issue_strip.layout().addWidget(window.detail_filter)
    else:
        window.issue_strip.layout().addWidget(window.detail_filter)
        evidence.addWidget(window.context_count)
        evidence.addStretch()
    bar.addStretch()
    window.show_results_toggle = SwitchControl("Hiện kết quả lọc")
    window.show_results_toggle.setToolTip("Chỉ đổi hiển thị, không đổi kết quả phân tích")
    window.show_results_toggle.toggled.connect(window.set_show_filter_results)
    bar.addWidget(window.show_results_toggle)
    window.thumb_slider = QSlider(Qt.Orientation.Horizontal)
    window.thumb_slider.setRange(130, 420)
    window.thumb_slider.setValue(194)
    window.thumb_slider.setFixedWidth(70)
    window.thumb_slider.setToolTip("Kích thước ảnh thu nhỏ")
    window.thumb_slider.valueChanged.connect(lambda value: window.grid.set_thumbnail_size(value))
    bar.addWidget(window.thumb_slider)
    window.view_grid_btn = action("Lưới", lambda: window.grid.set_display_mode("GRID"), glyph="grid", role="segment")
    window.view_large_btn = action("Xem lớn", lambda: window.grid.set_display_mode("LARGE"), glyph="image", role="segment")
    window.view_list_btn = action("Danh sách", lambda: window.grid.set_display_mode("LIST"), glyph="list", role="segment")
    segments(bar, (window.view_grid_btn, window.view_large_btn, window.view_list_btn))
    layout.addWidget(frame)


def make_progress(window, layout):
    window.progress_panel, progress = row("otisProgress", margins=(10, 7, 8, 7))
    window.phase_label = QLabel("Quét thư mục")
    window.phase_label.setWordWrap(True)
    progress.addWidget(window.phase_label)
    window.progress_bar = QProgressBar()
    window.progress_bar.setRange(0, progress_value(100.))
    window.progress_bar.setValue(progress_value(0.))
    window.progress_bar.setTextVisible(False)
    window.progress_bar.setFixedHeight(6)
    progress.addWidget(window.progress_bar, 1)
    window.review_now_button = action("Duyệt ngay", window._review_now, glyph="image")
    window.review_now_button.setVisible(window.launch_workflow_version >= 3)
    window.review_now_button.setEnabled(False)
    progress.addWidget(window.review_now_button)
    window.pause_button = action("Tạm dừng", window.pause_analysis)
    window.resume_button = action("Tiếp tục", window.resume_analysis)
    window.cancel_button = action("Dừng", window.cancel_analysis, role="reject")
    for control in (window.pause_button, window.resume_button, window.cancel_button):
        control.setEnabled(False)
        progress.addWidget(control)
    layout.addWidget(window.progress_panel)
    window.live_lanes = LiveLanePanel(window, deferred=window.launch_workflow_version >= 3)
    window.live_lanes.setVisible(False)
    window.live_lanes.laneSelected.connect(window.set_issue_filter)
    window.live_lanes.thumbnailRequested.connect(window._request_live_thumbnail)
    window.live_lanes.openRequested.connect(window._open_live_photo)
    layout.addWidget(window.live_lanes, 1)


def make_gallery(window, layout):
    frame = QWidget()
    window.gallery_frame = frame
    stack = QStackedLayout(frame)
    stack.setStackingMode(QStackedLayout.StackingMode.StackAll)
    stack.setContentsMargins(0, 0, 0, 0)
    window.grid = PhotoGrid(window.model)
    window.grid.set_show_results(False)
    window.grid.keepRequested.connect(window.toggle_keep)
    window.grid.keep_only_keyboard = window.launch_workflow_version >= 3
    window.grid.keepOnlyRequested.connect(lambda key: window.set_manual_choice(key, True, single=True))
    window.grid.rejectOnlyRequested.connect(lambda key: window.set_manual_choice(key, False, single=True))
    window.grid.manualDecisionRequested.connect(window.set_manual_choice)
    window.grid.openRequested.connect(window.open_photo)
    window.grid.groupRequested.connect(window.open_group_review)
    window.grid.issueRequested.connect(window.open_issue_evidence)
    stack.addWidget(window.grid)
    window.empty_panel = QWidget()
    window.empty_panel.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
    empty = QVBoxLayout(window.empty_panel)
    empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
    picture = QLabel()
    picture.setAlignment(Qt.AlignmentFlag.AlignCenter)
    picture.setPixmap(icon("folder", "#a38c5e").pixmap(32, 32))
    window.empty_title = QLabel()
    window.empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
    window.empty_title.setObjectName("otisEmptyTitle")
    window.empty_hint = QLabel()
    window.empty_hint.setObjectName("otisMuted")
    window.empty_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
    for item in (picture, window.empty_title, window.empty_hint):
        empty.addWidget(item)
    stack.addWidget(window.empty_panel)
    from .large_review import install_large_review
    install_large_review(window, stack)
    stack.setCurrentWidget(window.empty_panel)
    layout.addWidget(frame, 1)

    window.batch_bar, batch = row("otisBatch", margins=(12, 5, 12, 5))
    window.selected_count = QLabel()
    batch.addWidget(window.selected_count)
    batch.addStretch()
    window.batch_keep_btn = action("Giữ lại", lambda: window.bulk_set_selected(True), glyph="check")
    window.batch_reject_btn = action("Bỏ", lambda: window.bulk_set_selected(False), glyph="close", role="reject")
    batch.addWidget(window.batch_keep_btn)
    batch.addWidget(window.batch_reject_btn)
    batch.addStretch()
    window.clear_selection_button = action("Bỏ chọn", window.grid.clearSelection, role="ghost")
    batch.addWidget(window.clear_selection_button)
    layout.addWidget(window.batch_bar)

    frame, footer = row("otisFooter", margins=(0, 4, 0, 2), spacing=8)
    window.status_label = QLabel("Chọn một thư mục ảnh để bắt đầu.")
    window.status_label.setObjectName("otisFooterStatus")
    window.status_label.setMinimumWidth(0)
    window.status_label.setWordWrap(True)
    footer.addWidget(window.status_label, 1)
    window.footer_stats = QLabel()
    window.footer_stats.setObjectName("otisStats")
    footer.addWidget(window.footer_stats)
    layout.addWidget(frame)


class ShellState(QObject):
    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.sync)
        # Native QEvent wrappers in this filter reproducibly crashed Qt during
        # repeated window/worker lifetimes. Observe only the five cheap flags
        # in the GUI thread; model/layout work happens only when they change.
        self._closed = False
        self._state_signature = None
        self._state_timer = QTimer(self)
        self._state_timer.setInterval(40)
        self._state_timer.timeout.connect(self._observe_state)
        self._state_timer.start()
        window.model.modelReset.connect(self.filters)
        window.model.modelReset.connect(self.selection)
        window.model.modelReset.connect(self.schedule)
        window.model.rowsInserted.connect(self.empty)
        window.model.rowsRemoved.connect(self.empty)
        window.grid.displayModeChanged.connect(self.view)
        window.grid.selectionModel().selectionChanged.connect(self.selection)
        window.path_entry.textChanged.connect(self.schedule)

    def schedule(self, *_):
        if not self._closed:
            self.timer.start(0)

    def _flags(self):
        w = self.window
        return (w.pause_button.isEnabled(), w.resume_button.isEnabled(),
                w.cancel_button.isEnabled(), w.analyze_button.isEnabled(),
                w.live_lanes.isHidden())

    def _observe_state(self):
        if not self._closed and self._flags() != self._state_signature:
            self.sync()

    def shutdown(self):
        self._closed = True
        self.timer.stop()
        self._state_timer.stop()

    def filters(self):
        if self._closed:
            return
        w = self.window
        for key, control in (("ALL", w.all_btn), ("REVIEW", w.review_btn), ("REJECT", w.rej_btn), ("KEEP", w.keep_btn)):
            control.setChecked(w.model.active_filter == key)
        for key, control in w.issue_buttons.items():
            control.setChecked(w.model.issue_filter == key)
        for control in w.extra_signs:
            control.setChecked(w.model.issue_filter == control.property("filterKey"))
        w.issue_strip.setVisible(bool(w.model.analyses) and
                                 (w.launch_workflow_version < 3 or w.model.active_filter != "ALL"))

    def view(self, mode):
        if self._closed:
            return
        w = self.window
        for name, control in (("GRID", w.view_grid_btn), ("LARGE", w.view_large_btn), ("LIST", w.view_list_btn)):
            control.setChecked(mode == name)
        w.thumb_slider.setEnabled(mode == "GRID")
        if mode == "GRID":
            previous = w.thumb_slider.blockSignals(True)
            w.thumb_slider.setValue(w.grid.card_delegate.card_width)
            w.thumb_slider.blockSignals(previous)

    def selection(self, *_):
        if self._closed:
            return
        w = self.window
        count = len(w.grid.selectedIndexes())
        w.selected_count.setText(f"Đã chọn {count} ảnh")
        w.batch_bar.setVisible(count > 0 and w.live_lanes.isHidden())

    def empty(self, *_):
        if self._closed:
            return
        w = self.window
        hidden = w.model.rowCount() > 0 or not w.live_lanes.isHidden()
        w.empty_panel.setVisible(not hidden)
        if hidden:
            return
        w.gallery_frame.layout().setCurrentWidget(w.empty_panel)
        if w.model.analyses:
            title, hint = "Không có ảnh phù hợp", "Thay đổi bộ lọc để xem các ảnh khác."
        elif w.preview_complete:
            title, hint = "Thư mục chưa có ảnh", "Chọn thư mục khác hoặc đổi chế độ JPG / RAW."
        elif w.launch_workflow_version >= 3 and w._has_selected_sources():
            title, hint = "Đã chọn thư mục", "Bấm Phân tích để quét và phân tích ảnh."
        elif w.launch_workflow_version >= 3 and w._selected_source_folder() is not None:
            title, hint = "Chọn đủ nguồn ảnh", "Chọn cả thư mục JPG và thư mục RAW."
        elif w.launch_workflow_version < 3 and (w.source_folder is not None or w.raw_folder is not None):
            title, hint = "Đang quét thư mục", ""
        else:
            title, hint = "Chọn thư mục ảnh", "Chọn thư mục ở thanh bên hoặc nhập đường dẫn phía trên."
        w.empty_title.setText(title)
        w.empty_hint.setText(hint)

    def sync(self):
        if self._closed:
            return
        self._state_signature = self._flags()
        w = self.window
        jpg, raw = w._selected_source_roots()
        has_source = jpg is not None or raw is not None or w._active_source_folder() is not None
        analyzing = w.cancel_button.isEnabled()
        scanning = has_source and not w.preview_complete and w._preview_worker is not None and w._preview_worker.isRunning()
        progress_page = not w.live_lanes.isHidden()
        w.gallery_toolbar.setVisible(not progress_page)
        w.gallery_frame.setVisible(not progress_page)
        w.batch_bar.setVisible(not progress_page and bool(w.grid.selectedIndexes()))
        w.back_button.setVisible(has_source)
        w.browse_button.setText("" if has_source else "Duyệt thư mục…")
        w.raw_folder_label.setVisible(w._show_raw_source_label(w.width()))
        w.raw_folder_label.setToolTip(w.raw_folder_label.text())
        w.raw_folder_button.setToolTip(str(raw) if raw else "Chọn thư mục RAW riêng")
        w.path_entry.setToolTip(w.path_entry.text())
        if w.launch_workflow_version >= 3:
            show_rescan = w.analysis_finished and w._selected_source_matches_run()
            w.analyze_button.setVisible(not show_rescan)
            w.rescan_button.setVisible(show_rescan)
        else:
            w.analyze_button.setVisible(not w.analysis_finished and not analyzing)
            w.rescan_button.setVisible(w.analysis_finished)
        w.pause_button.setVisible(w.pause_button.isEnabled())
        w.resume_button.setVisible(w.resume_button.isEnabled())
        w.cancel_button.setVisible(analyzing)
        finished = (w.analysis_finished and not w._history_active
                    and w.live_progress.current_phase == RunPhase.COMPLETE)
        w.progress_panel.setVisible(analyzing or scanning or w.resume_button.isEnabled() or finished)
        self.empty()

    def counts(self, total, kept, rejected, review):
        if self._closed:
            return
        from .merge_review import update_merge_button
        w = self.window
        update_merge_button(w)
        formats = Counter(record.asset.media_type for record in w.model.analyses)
        w.source_count.setText("  ·  ".join(f"{name} {n}" for name, n in sorted(formats.items())))
        w.source_count.setVisible(bool(total))
        w.footer_stats.setText(f"{total} ảnh · {kept} đạt · {rejected} lỗi · {review} cần duyệt")
        w.footer_stats.setVisible(bool(total) and not w.status_label.text().startswith(("Đã lọc ", "Đã mở lại ")))
        self.filters()
        self.selection()
        self.sync()


def build_shell(window):
    root = QWidget()
    root.setObjectName("root")
    root.setStyleSheet(ROOT_STYLE)
    window.setCentralWidget(root)
    outer = QVBoxLayout(root)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.setSpacing(0)
    global_header = make_header(window, outer)
    body_frame, body = row(spacing=0)
    outer.addWidget(body_frame, 1)
    sidebar, side = make_sidebar(window, body)
    content = QWidget()
    content.setMinimumWidth(0)
    layout = QVBoxLayout(content)
    layout.setSpacing(4)
    layout.setContentsMargins(22, 4, 22, 6)
    body.addWidget(content, 1)
    make_heading(window, layout)
    make_sourcebar(window, layout)
    make_toolbar(window, layout)
    make_progress(window, layout)
    make_gallery(window, layout)
    window._shell_state = ShellState(window)
    window._shell_state.view(window.grid.display_mode)
    from .accessibility import CompactReviewLayout
    window._compact_layout = CompactReviewLayout(window, sidebar, layout)
    return side, global_header
