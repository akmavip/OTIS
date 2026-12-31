"""Export destination settings and saved gallery presentation preferences."""
from __future__ import annotations

from ..sources.verification import VERIFY_KEY, enabled
import json
import re
import sqlite3
from pathlib import Path

from PySide6.QtCore import QSettings, QSignalBlocker, Qt, QUrl, Signal
from PySide6.QtGui import QBrush, QColor, QDesktopServices, QPainter, QPalette, QPixmap
from PySide6.QtWidgets import (
    QDialog, QFileDialog, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QPushButton, QWidget,
)


BACKGROUNDS = {'Checker', 'Dark', 'Light'}

# Owner 2026-12-26: the two performance checkboxes became one
# "Boost tốc độ lọc ảnh" toggle. Boost ON keeps the measured auto+max
# configuration (8 lanes on the owner PC, CPU target ~70%); OFF keeps
# auto balanced (6 lanes). Legacy keys stay written for downgrade safety.
def resolve_boost(stored):
    """stored: mapping of raw QSettings values by short key.

    Migration: an explicit boost value wins; fresh settings (no legacy
    keys either) default ON; otherwise only legacy auto+max both on
    becomes Boost on, every other legacy combination becomes off.
    """
    def as_bool(value, default):
        if type(value) is bool:
            return value
        if isinstance(value, str) and value in ("true", "false"):
            return value == "true"
        return default
    if "boost" in stored:
        return as_bool(stored["boost"], True)
    if "auto" not in stored and "max_resources" not in stored:
        return True
    return as_bool(stored.get("auto"), True) and as_bool(stored.get("max_resources"), False)


def boost_to_legacy(boost):
    """Planner inputs for a Boost state: (auto, max_resources)."""
    return True, bool(boost)


def _log_folder(path, connection):
    # A completed run links the trace to its own catalog entry, never the open gallery.
    try:
        with path.open("rb") as stream:
            # Refilter starts with the commit. Analysis ends with it. Bound reads
            # so opening the chooser does not load every album's complete trace.
            size = stream.seek(0, 2)
            start = 0 if path.name.startswith("v9-refilter-") else max(0, size - 65536)
            stream.seek(start)
            for line in reversed(stream.read(65536).splitlines()):
                if b'"RUN_COMMITTED"' not in line:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(row, dict) or row.get("event") != "RUN_COMMITTED":
                    continue
                if not isinstance(row.get("run_id"), str):
                    continue
                roots = connection.execute(
                    "SELECT source_root, raw_root FROM session_catalog WHERE run_id=?", (row["run_id"],)
                ).fetchone()
                if roots:
                    return " + ".join(Path(root).name for root in roots if root)
    except (OSError, ValueError, sqlite3.Error):
        pass
    return ""


def report_choices(traces, connection):
    from datetime import datetime

    choices = {}
    for modified, path in traces:
        kind = "Lọc lại" if path.name.startswith("v9-refilter-") else "Phân tích"
        when = datetime.fromtimestamp(modified).strftime("%d/%m/%Y %H:%M:%S")
        folder = _log_folder(path, connection) or "Chưa rõ thư mục"
        label = f"{folder} · {kind} · {when}"
        key = label
        number = 1
        while key in choices:
            number += 1
            key = f"{label} ({number})"
        choices[key] = path
    return choices


class GeneralSettingsDialog(QDialog):
    report_ready = Signal(str)

    def __init__(self, window):
        super().__init__(window)
        self.review = window
        self.store = QSettings(str(window.session_store.root / 'general-settings.ini'), QSettings.Format.IniFormat)
        self.view_buttons = dict(zip(('GRID', 'LARGE', 'LIST'),
                                     (window.view_grid_btn, window.view_large_btn, window.view_list_btn)))
        self.setObjectName('otisGeneralSettings')
        self.setWindowTitle('Cài đặt chung')
        from .otis_shell import icon
        from .switch_control import SettingsSwitch
        from .theme import dialog_card, dialog_layout
        layout, footer = dialog_layout(self, 600, 540)
        folder = dialog_card(layout)
        label = QLabel('Thư mục xuất ảnh')
        label.setObjectName('studioLabel')
        self.destination = QLineEdit()
        self.destination.setObjectName('gsDestinationRoot')
        self.destination.setAccessibleName(label.text())
        self.destination.setPlaceholderText('Cùng cấp với thư mục nguồn')
        self.destination.setReadOnly(True)
        label.setBuddy(self.destination)
        folder.addWidget(label)
        folder.addWidget(self.destination)
        self.destination.textChanged.connect(self.destination.setToolTip)

        def command(row, caption, name, slot):
            button = QPushButton(caption)
            button.setObjectName(name)
            button.setAutoDefault(False)
            button.setMinimumHeight(34)
            button.clicked.connect(slot)
            row.addWidget(button)
            return button

        paths = QHBoxLayout()
        folder.addLayout(paths)
        choose = command(paths, 'Chọn thư mục', 'gsChooseDestination', self.choose_destination)
        choose.setIcon(icon("folder"))
        command(paths, 'Về mặc định', 'gsResetDestination', lambda: self.set_destination(None))
        paths.addStretch()

        options = dialog_card(layout)
        self.boost_performance = SettingsSwitch('Boost tốc độ lọc ảnh')
        self.boost_performance.setObjectName('gsBoostPerformance')
        self.boost_performance.setToolTip('Bật: tự động tối ưu theo cấu hình máy ở mức cao nhất an toàn. Tắt: chế độ cân bằng, nhẹ máy hơn.')
        options.addWidget(self.boost_performance)
        self.prefer_gpu = SettingsSwitch("Tự động ưu tiên GPU")
        self.prefer_gpu.setObjectName("gsPreferGpu")
        gpu_hint = ("Dùng DirectML để phân vùng mặt khi có thể. Tắt để chỉ dùng CPU. "
                    "Áp dụng cho lượt mới và thư mục thêm sau khi lưu.")
        self.prefer_gpu.setToolTip(gpu_hint)
        self.prefer_gpu.setAccessibleDescription(gpu_hint)
        self.prefer_gpu.setChecked(True)
        self.prefer_gpu.toggled.connect(lambda on: self.prefer_gpu.setText(
            "Tự động ưu tiên GPU" if on else "Ưu tiên GPU đã tắt · Chỉ dùng CPU"))
        options.addWidget(self.prefer_gpu)
        self.verify_images = SettingsSwitch("Xác thực ảnh")
        self.verify_images.setObjectName("gsVerifyImages")
        options.addWidget(self.verify_images)
        explanation = ("Bật để kiểm tra nội dung bằng SHA-256. Tắt để giảm đọc đĩa khi lọc và sao chép. "
                       "Có thể bỏ sót ảnh đã sửa nhưng giữ nguyên thông tin tệp hoặc bản sao lỗi cùng dung lượng. "
                       "Lượt đang chạy giữ cài đặt lúc bắt đầu.")
        self.verify_images.setToolTip(explanation)
        self.verify_images.setAccessibleDescription(explanation)
        hint = QLabel("Đối chiếu nội dung bằng SHA-256. Lượt đang chạy giữ cài đặt ban đầu.")
        hint.setObjectName("studioHint")
        hint.setWordWrap(True)
        options.addWidget(hint)
        warning = QLabel("Có thể bỏ sót ảnh đã sửa hoặc bản sao lỗi cùng dung lượng.")
        warning.setObjectName("studioWarning")
        warning.setWordWrap(True)
        options.addWidget(warning)
        self.verify_images.toggled.connect(hint.setVisible)
        self.verify_images.toggled.connect(warning.setHidden)
        hint.hide()

        tools = QHBoxLayout()
        layout.addLayout(tools)
        self.report_button = command(tools, "Tạo và mở nhật ký lọc ảnh…", "gsReport", self._choose_report)
        self.report_button.setToolTip("Chọn lượt lọc theo thư mục và thời gian. Bản tiếng Việt có thể chứa tên tệp ảnh.")
        self.report_ready.connect(self._show_report)
        self.report_button.setIcon(icon("list"))
        storage = command(tools, "Quản lý bộ nhớ…", "gsStorage", self._show_storage)
        storage.setIcon(icon("layers"))
        footer.addStretch()
        command(footer, 'Hủy', 'gsCancel', self.reject)
        save = command(footer, 'Lưu', 'gsSave', self.save_destination)
        save.setMinimumSize(96, 38)
        self.notice = QLabel()
        self.notice.setObjectName('gsNotice')
        self.notice.setTextFormat(Qt.TextFormat.PlainText)
        self.notice.setWordWrap(True)
        self.notice.hide()
        self.notice.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.notice)

        try:
            saved_scale = int(self.store.value('appearance/scale', 100))
        except (ValueError, TypeError, OverflowError):
            saved_scale = 100
        self.scale = saved_scale if 50 <= saved_scale <= 110 else 100
        if window.launch_workflow_version >= 3:
            layout = window._compact_layout
            layout.restore_sidebar_width(self.store.value("gallery/sidebar-width"))
            window.sidebar_grip.dragged.connect(layout.drag_sidebar)
            window.sidebar_grip.resetRequested.connect(layout.reset_sidebar)
            window.sidebar_grip.committed.connect(self._save_sidebar_width)
            # INI booleans can be returned as strings after a restart.
            saved = self.store.value("gallery/sidebar-collapsed", False)
            self._show_sidebar(saved is True or saved == "true")
            window.sidebar_toggle.clicked.connect(self._toggle_sidebar)
        self._restore_gallery()
        window.grid.displayModeChanged.connect(self._gallery_mode_changed)
        window.thumb_slider.valueChanged.connect(self._gallery_width_changed)
        window.thumb_slider.sliderReleased.connect(lambda: self._gallery_width_changed(window.thumb_slider.value()))

    def _show_storage(self):
        from .storage_dialog import StorageDialog
        if not self.report_button.isEnabled() or self.review._active_workers(include_source_card=True):
            self.notice.setText("Hãy đợi tác vụ hoàn tất trước khi quản lý bộ nhớ.")
            self.notice.show()
            return
        dialog = StorageDialog(self)
        dialog.exec()
        dialog.deleteLater()

    def _choose_report(self):
        from ..diagnostics.readable_log import export_report

        if self.review._active_workers():
            self.notice.setText("Hãy đợi tác vụ hoàn tất hoặc dừng lọc trước khi tạo nhật ký.")
            self.notice.show()
            return
        folder = self.review.session_store.root / "diagnostics"
        try:
            traces = sorted(((p.stat().st_mtime, p) for p in folder.glob("v9-*.jsonl")
                             if p.is_file() and not p.is_symlink()), reverse=True)
        except OSError:
            self.notice.setText("Không đọc được thư mục nhật ký. Hãy kiểm tra quyền truy cập.")
            self.notice.show()
            return
        if not traces:
            self.notice.setText("Chưa có nhật ký lọc ảnh trên máy này.")
            self.notice.show()
            return
        choices = report_choices(traces, self.review.session_catalog.connection)
        selected, ok = QInputDialog.getItem(self, "Nhật ký lọc ảnh", "Chọn lượt lọc (mới nhất trước)",
                                             list(choices), 0, False)
        if not ok:
            return
        path = choices[selected]
        # Names come only from the loaded gallery, keyed by exact source-scoped asset ID.
        names = {r.asset.asset_id: r.asset.path.name for r in self.review.model.analyses}
        self.report_button.setEnabled(False)
        self.notice.setText("Đang tạo bản tiếng Việt từ nhật ký đã có…")
        self.notice.show()

        def convert():
            try:
                with path.open(encoding="utf-8-sig", errors="replace") as trace:
                    queued = any('"job_id"' in line for line in trace)
                result = str(export_report(path, {} if queued else names))
            except (OSError, ValueError):
                result = ""
            try:
                self.report_ready.emit(result)
            except RuntimeError:
                pass  # Window already closed.

        from .folder_queue_controller import pool_work
        from ..workflows.folder_scope import reserve_action
        pool_work("report", convert, reject=lambda: self.report_ready.emit(""),
                  reserve=lambda: reserve_action(self.review.session_catalog.connection, targets=(path.parent,)))

    def _show_report(self, path):
        self.report_button.setEnabled(True)
        if path:
            self.notice.setText("Đã lưu nhật ký tại " + path)
            if self.isVisible():
                QDesktopServices.openUrl(QUrl.fromLocalFile(path))
        else:
            self.notice.setText("Không tạo được nhật ký. Kiểm tra dung lượng và quyền ghi ổ đĩa.")
        self.notice.show()

    def verification_enabled(self):
        return enabled(self.store.value(VERIFY_KEY, True))

    def performance_boost(self):
        stored={}
        for key in ("boost","auto","max_resources"):
            full="performance/"+key
            if self.store.contains(full):
                stored[key]=self.store.value(full)
        return resolve_boost(stored)

    def performance_auto(self):
        # Boost on/off both keep automatic per-machine planning.
        return boost_to_legacy(self.performance_boost())[0]

    def performance_max_resources(self):
        return boost_to_legacy(self.performance_boost())[1]

    def show_settings(self):
        settings = self.review.session_store.load_settings()
        self.set_destination(settings.destination_root)
        self.prefer_gpu.setChecked(settings.use_gpu)
        self.boost_performance.setChecked(self.performance_boost())
        self.verify_images.setChecked(self.verification_enabled())
        self.open()
        self.destination.setFocus()

    def set_destination(self, path):
        self.destination_root = path
        self.destination.setText(str(path) if path is not None else '')
        self.destination.setCursorPosition(0)
        self.notice.hide()

    def choose_destination(self):
        folder = QFileDialog.getExistingDirectory(
            self, 'Chọn thư mục xuất ảnh', str(self.destination_root or Path.home()))
        if folder:
            self.set_destination(Path(folder))

    def save_destination(self):
        try:
            self.review.save_destination_root(self.destination_root, use_gpu=self.prefer_gpu.isChecked())
        except (ValueError, OSError, sqlite3.Error) as exc:
            self.notice.setText(str(exc))
            self.notice.show()
            return
        previous=self.performance_boost()
        previous_verify = self.verification_enabled()
        requested_verify = self.verify_images.isChecked()
        requested=self.boost_performance.isChecked()
        # Write the new key plus legacy keys so an older build reads the
        # same effective configuration (auto always on, max = boost).
        auto, max_resources = boost_to_legacy(requested)
        changes={VERIFY_KEY: requested_verify, 'performance/boost':requested,
                 'performance/auto':auto,
                 'performance/max_resources':max_resources}
        if not self._store(changes):
            # Export destination is already saved by its own transaction.
            # Do not report success for the preference when its write failed.
            prev_auto, prev_max = boost_to_legacy(previous)
            self.store.setValue(VERIFY_KEY, previous_verify)
            self.store.setValue('performance/boost',previous)
            self.store.setValue('performance/auto',prev_auto)
            self.store.setValue('performance/max_resources',prev_max)
            self.store.sync()
            self.notice.setText('Đã lưu thư mục xuất và lựa chọn GPU. Không lưu được Boost và Xác thực ảnh.')
            self.notice.show()
            return
        if previous_verify != requested_verify:
            self.review._verification_changed()
        self.accept()

    def _store(self, values):
        for key, value in values.items():
            self.store.setValue(key, value)
        self.store.sync()
        if self.store.status() == QSettings.Status.NoError:
            return True
        self.notice.setText('Không thể lưu cài đặt. Hãy kiểm tra quyền ghi thư mục dữ liệu.')
        self.notice.show()
        if not self.isVisible():
            self.review.statusBar().showMessage(self.notice.text(), 8000)
        return False

    def preview_background(self):
        key = self.store.value('appearance/background', 'Checker')
        return key if isinstance(key, str) and key in BACKGROUNDS else 'Checker'

    def apply_preview_background(self, dialog):
        background = self.preview_background()
        apply_preview_surface(dialog.scroll.viewport(), dialog.image_label, background)
        apply_preview_surface(dialog.peer_scroll.viewport(), dialog.peer_image, background)

    def apply_scale(self):
        factor = self.scale / 100
        for root in (self.review.centralWidget(), self):
            for widget in [root, *root.findChildren(QWidget)]:
                current = widget.styleSheet()
                if not current:
                    continue
                original = widget.property('otisUnscaledStyle')
                if original is None or widget.property('otisScaledStyle') != current:
                    original = current
                    widget.setProperty('otisUnscaledStyle', original)
                updated = _scaled_style(original, factor) if factor != 1 else original
                widget.setProperty('otisScaledStyle', updated)
                if updated != current:
                    widget.setStyleSheet(updated)

    def _save_sidebar_width(self):
        self._store({"gallery/sidebar-width": self.review._compact_layout.sidebar_width.preferred})

    def _show_sidebar(self, collapsed):
        self.review.sidebar.setVisible(not collapsed)
        label = "Mở thanh bên" if collapsed else "Thu thanh bên"
        self.review.sidebar_toggle.setAccessibleName(label)
        self.review.sidebar_toggle.setToolTip(label)

    def _toggle_sidebar(self):
        # Only an explicit click changes the saved preference. Window
        # minimization and the narrow-window layout are independent.
        collapsed = not self.review.sidebar.isHidden()
        self._show_sidebar(collapsed)
        self._store({"gallery/sidebar-collapsed": collapsed})

    def _restore_gallery(self):
        mode = self.store.value('gallery/view', self.review.grid.display_mode)
        if not isinstance(mode, str) or mode not in self.view_buttons:
            mode = 'GRID'
        if self.review.grid.display_mode != mode:
            self.view_buttons[mode].click()
        self._restore_width(mode)

    def _restore_width(self, mode):
        if mode != 'GRID':
            return
        from .thumb_steps import snap_thumbnail_width
        slider = self.review.thumb_slider
        current = self.review.grid.card_delegate.card_width
        # v11.18 PD-04: saved/default widths land on the nearest zoom step.
        width = snap_thumbnail_width(self.store.value('gallery/width-' + mode, current))
        with QSignalBlocker(slider):
            slider.setValue(width)
        if width != current:
            self.review.grid.set_thumbnail_size(width)

    def _gallery_mode_changed(self, mode):
        self._restore_width(mode)
        self._store({'gallery/view': mode})

    def _gallery_width_changed(self, _width=None):
        from .thumb_steps import snap_thumbnail_width
        mode = self.review.grid.display_mode
        if mode == 'GRID' and not self.review.thumb_slider.isSliderDown():
            # The slider snaps re-entrantly; store the settled step, not the raw drag value.
            self._store({'gallery/width-' + mode: snap_thumbnail_width(self.review.thumb_slider.value())})


# Scale only native text and control padding. Pixel geometry of photo canvases,
# thumbnail cells and face evidence remains tied to image coordinates.
_TEXT_METRICS = re.compile(r'(?<![\w-])(font-size|font|padding(?:-(?:top|right|bottom|left))?)(\s*:\s*)([^;}]+)')
_CSS_LENGTH = re.compile(r'(-?\d+(?:\.\d+)?)(px|pt)')


def _scaled_style(style, factor):
    def scale_declaration(match):
        def scale_length(length):
            return f'{round(float(length[1]) * factor)}{length[2]}'
        return match[1] + match[2] + _CSS_LENGTH.sub(scale_length, match[3])
    return _TEXT_METRICS.sub(scale_declaration, style)


def apply_preview_surface(viewport, image_label, background):
    if background == 'Checker':
        tile = QPixmap(24, 24)
        tile.fill(QColor('#323236'))
        painter = QPainter(tile)
        painter.fillRect(0, 0, 12, 12, QColor('#404045'))
        painter.fillRect(12, 12, 12, 12, QColor('#404045'))
        painter.end()
        brush = QBrush(tile)
    else:
        brush = QBrush(QColor('#eeece8' if background == 'Light' else '#101015'))
    palette = viewport.palette()
    for role in (QPalette.ColorRole.Window, QPalette.ColorRole.Base):
        palette.setBrush(role, brush)
    viewport.setPalette(palette)
    viewport.setAutoFillBackground(True)
    text = '#202024' if background == 'Light' else '#f2f0eb'
    image_label.setStyleSheet(f'background:transparent; color:{text};')


def install_general_settings(window, global_header_layout):
    """Attach after the review gallery, view controls and global header exist."""
    dialog = GeneralSettingsDialog(window)
    window.general_settings_dialog = dialog
    from .otis_shell import action
    button = action('Cài đặt chung', dialog.show_settings, glyph='gear')
    button.setObjectName('generalSettingsButton')
    if window.launch_workflow_version >= 3:
        from .otis_shell import header_palette, style_header_button
        style_header_button(button, 'gear', header_palette())
    global_header_layout.addWidget(button)
    window.general_settings_button = button
    if dialog.scale != 100:
        dialog.apply_scale()
    viewer = getattr(window, 'large_review', None)
    if viewer is not None:
        viewer.set_preview_background(dialog.preview_background())
    return dialog
