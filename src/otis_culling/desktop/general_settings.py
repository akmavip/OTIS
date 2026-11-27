"""Native general settings, scoped to the active culling profile."""
from __future__ import annotations

import re

from PySide6.QtCore import QSettings, QSignalBlocker, Qt, QUrl
from PySide6.QtGui import QBrush, QColor, QDesktopServices, QKeySequence, QPainter, QPalette, QPixmap
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QDialog, QFrame, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QPushButton, QScrollArea, QSizePolicy, QSlider, QStackedWidget,
    QVBoxLayout, QWidget,
)


TABS = (
    ('account', 'Tài khoản · Studio'), ('api', 'API / Kết nối'),
    ('appearance', 'Giao diện'), ('album', 'Cài đặt Album'),
    ('shortcuts', 'Phím tắt'), ('advanced', 'Nâng cao'),
)
SIZES = (('Small', 'Nhỏ', 194), ('Medium', 'Vừa', 250),
         ('Large', 'Lớn', 308), ('XLarge', 'Rất lớn', 400))
VIEWS = {'GRID': 'Lưới', 'LARGE': 'Xem lớn', 'LIST': 'Danh sách'}
BACKGROUNDS = {'Checker': 'Caro', 'Dark': 'Tối', 'Light': 'Sáng'}

STYLE = """
QDialog#otisGeneralSettings, QWidget#gsBody, QStackedWidget, QScrollArea {background:#111114; color:#ebe9e3;}
QWidget {font-family:'Segoe UI'; font-size:13px;}
QLabel {color:#e8e7e2; background:transparent;}
QLabel[gsRole='title'] {font-size:25px; font-weight:700;}
QLabel[gsRole='heading'] {color:#ebd8a5; font-weight:600; font-size:16px;}
QLabel[gsRole='note'] {color:#acaaa3; font-size:12px;}
QLabel[gsRole='warning'] {color:#e0bf88; font-size:12px;}
QFrame#gsCard, QFrame#gsSidebar {background:#19191d; border:1px solid #39373a; border-radius:9px;}
QFrame#gsRule {background:#303035; border:0;}
QListWidget {border:0; outline:0; background:#19191d; color:#d6d4cd;}
QListWidget::item {padding:9px 8px; border:1px solid transparent; border-radius:6px;}
QListWidget::item:selected {background:#3b3122; color:#f4cf82; border-color:#78623d;}
QListWidget::item:hover:!selected {background:#242427;}
QPushButton, QLineEdit, QComboBox {background:#252529; border:1px solid #49474a; border-radius:6px; padding:5px 9px; color:#eceae4;}
QPushButton:hover {background:#33302a; border-color:#a58b58;}
QPushButton:checked {background:#423620; color:#f6d491; border-color:#b09352;}
QPushButton[gsRole='primary'] {background:#ddbc77; color:#201a11; border-color:#ddbc77; font-weight:600;}
QPushButton:disabled, QLineEdit:disabled, QCheckBox:disabled, QComboBox:disabled {color:#a09d97; background:#202024; border-color:#37373b;}
QPushButton:focus, QLineEdit:focus, QListWidget:focus, QComboBox:focus {border:2px solid #dcb76a;}
QCheckBox {color:#e3dfd7; background:transparent;}
QScrollArea {border:0;}
"""


def _button(text, name, callback=None, role=''):
    button = QPushButton(text)
    button.setObjectName(name)
    button.setAccessibleName(text)
    button.setAutoDefault(False)
    if role:
        button.setProperty('gsRole', role)
    if callback is not None:
        button.clicked.connect(callback)
    return button


def _label(text, role=''):
    label = QLabel(text)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    if role:
        label.setProperty('gsRole', role)
    return label


class _Card(QFrame):
    def __init__(self, title):
        super().__init__()
        self.setObjectName('gsCard')
        self.rows = QVBoxLayout(self)
        self.rows.setContentsMargins(16, 12, 16, 12)
        self.rows.setSpacing(8)
        self.rows.addWidget(_label(title, 'heading'))

    def row(self, title, controls, note=''):
        rule = QFrame()
        rule.setObjectName('gsRule')
        rule.setFixedHeight(1)
        self.rows.addWidget(rule)
        line = QHBoxLayout()
        line.setSpacing(8)
        label = _label(title)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        line.addWidget(label, 1)
        for widget in controls:
            line.addWidget(widget)
        self.rows.addLayout(line)
        if note:
            self.rows.addWidget(_label(note, 'note'))
        if controls:
            label.setBuddy(controls[0])
        return label

    def unavailable(self, title, name, reason, options=None, *, checked=None):
        if checked is not None:
            control = QCheckBox()
            control.setChecked(checked)
        elif isinstance(options, tuple):
            control = QComboBox()
            control.addItems(options)
        else:
            control = _button(options or 'Chỉnh', name)
        control.setObjectName(name)
        control.setAccessibleName(title)
        control.setAccessibleDescription(reason)
        control.setToolTip(reason)
        control.setEnabled(False)
        self.row(title, [control], reason)
        return control


class GeneralSettingsDialog(QDialog):
    tab_ids = tuple(key for key, _ in TABS)

    def __init__(self, window):
        super().__init__(window)
        self.review = window
        self.store = QSettings(str(window.session_store.root / 'general-settings.ini'), QSettings.Format.IniFormat)
        self.setObjectName('otisGeneralSettings')
        self.setWindowTitle('Cài đặt chung')
        self.setWindowModality(Qt.WindowModality.WindowModal)
        self.view_buttons = dict(zip(VIEWS, (window.view_grid_btn, window.view_large_btn, window.view_list_btn)))
        self.setStyleSheet(STYLE)
        self.setMinimumSize(650, 440)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 15, 18, 15)
        layout.setSpacing(12)
        header = QHBoxLayout()
        header.addWidget(_label('Cài đặt', 'title'))
        header.addStretch()
        header.addWidget(_button('←  Quay lại Lọc ảnh', 'gsBack', self.reject))
        layout.addLayout(header)
        body = QHBoxLayout()
        body.setSpacing(14)
        layout.addLayout(body, 1)
        sidebar = QFrame()
        sidebar.setObjectName('gsSidebar')
        sidebar.setFixedWidth(172)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(8, 12, 8, 8)
        sidebar_layout.addWidget(_label('Cài đặt', 'heading'))
        self.navigation = QListWidget()
        self.navigation.setObjectName('gsNavigation')
        self.navigation.setAccessibleName('Danh mục cài đặt')
        self.navigation.addItems([label for _, label in TABS])
        self.navigation.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sidebar_layout.addWidget(self.navigation, 1)
        body.addWidget(sidebar)
        self.pages = QStackedWidget()
        body.addWidget(self.pages, 1)
        for key, title in TABS:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setAccessibleName(title)
            page = QWidget()
            page.setObjectName('gsBody')
            cards = QVBoxLayout(page)
            cards.setContentsMargins(1, 1, 5, 1)
            cards.setSpacing(10)
            getattr(self, '_build_' + key)(cards)
            cards.addStretch(1)
            scroll.setWidget(page)
            self.pages.addWidget(scroll)
        self.notice = _label('', 'warning')
        self.notice.hide()
        layout.addWidget(self.notice)
        last = self.store.value('navigation/tab', 'api')
        index = self.tab_ids.index(last) if last in self.tab_ids else self.tab_ids.index('api')
        self.navigation.setCurrentRow(index)
        self.pages.setCurrentIndex(index)
        self.navigation.currentRowChanged.connect(self._switch_tab)
        self._restore_gallery()
        window.grid.displayModeChanged.connect(self._gallery_mode_changed)
        window.thumb_slider.valueChanged.connect(self._gallery_width_changed)
        window.thumb_slider.sliderReleased.connect(lambda: self._gallery_width_changed(window.thumb_slider.value()))
        self._sync_choices()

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

    def _switch_tab(self, index):
        if 0 <= index < len(self.tab_ids):
            self.pages.setCurrentIndex(index)
            self._store({'navigation/tab': self.tab_ids[index]})

    def show_settings(self):
        self.studio_name.setText(str(self.store.value('studio/name', '')))
        self.studio_email.setText(str(self.store.value('studio/email', '')))
        self.studio_status.clear()
        self._sync_choices()
        self.resize(self.review.size().boundedTo(self.review.screen().availableGeometry().size()))
        self.open()
        self.navigation.setFocus()

    def _card(self, layout, title):
        card = _Card(title)
        layout.addWidget(card)
        return card

    def _choices(self, card, title, options, callback):
        group = QButtonGroup(self)
        buttons = {}
        for key, text, name in options:
            button = _button(text, name, lambda checked=False, key=key: callback(key))
            button.setAccessibleName(title + ' · ' + text)
            button.setCheckable(True)
            group.addButton(button)
            buttons[key] = button
        card.row(title, list(buttons.values()))
        return buttons

    def _build_account(self, layout):
        card = self._card(layout, 'Tài khoản · Studio')
        card.rows.addWidget(_label('Thông tin liên hệ được lưu trên máy này.', 'note'))
        self.studio_name = QLineEdit()
        self.studio_email = QLineEdit()
        for title, name, editor in (('Tên Studio', 'gsStudioName', self.studio_name),
                                   ('Email liên hệ', 'gsStudioEmail', self.studio_email)):
            editor.setObjectName(name)
            editor.setAccessibleName(title)
            editor.setMaxLength(254)
            editor.setMinimumWidth(180)
            card.row(title, [editor])
        save = _button('Lưu thông tin', 'gsSaveStudio', self._save_studio, 'primary')
        card.rows.addWidget(save, 0, Qt.AlignmentFlag.AlignRight)
        self.studio_status = _label('', 'note')
        card.rows.addWidget(self.studio_status)

    def _save_studio(self):
        name, email = self.studio_name.text().strip(), self.studio_email.text().strip()
        if email and not re.fullmatch(r'[^\s@]+@[^\s@]+', email):
            self.studio_status.setText('Địa chỉ email chưa hợp lệ.')
            self.studio_email.setFocus()
            return
        if self._store({'studio/name': name, 'studio/email': email}):
            self.studio_name.setText(name)
            self.studio_email.setText(email)
            self.studio_status.setText('Đã lưu thông tin Studio trên máy này.')

    def _build_api(self, layout):
        reason = 'Bộ lọc ảnh xử lý trên máy. Bản này chưa tích hợp Google Gemini để sử dụng API key.'
        card = self._card(layout, 'Google API Key')
        key = QLineEdit()
        key.setEchoMode(QLineEdit.EchoMode.Password)
        key.setObjectName('gsApiKey')
        key.setAccessibleName('Google API Key')
        reveal = _button('Hiện', 'gsRevealKey')
        get_key = _button('Lấy Key từ Google', 'gsGetKey', self._open_google_keys, 'primary')
        get_key.setToolTip('Mở Google AI Studio trong trình duyệt')
        paste = _button('Dán key đã sao chép', 'gsPasteKey')
        for widget in (key, reveal, paste):
            widget.setEnabled(False)
            widget.setToolTip(reason)
            widget.setAccessibleDescription(reason)
        card.row('Google API Key', [key, reveal])
        card.row('', [get_key, paste], reason)
        card = self._card(layout, 'Google Calendar')
        card.unavailable('Chưa kết nối', 'gsCalendar',
                         'Bản lọc ảnh chưa tích hợp đăng nhập và đồng bộ Google Calendar.', 'Nối Google Calendar')

    def _open_google_keys(self):
        if not QDesktopServices.openUrl(QUrl('https://aistudio.google.com/apikey')):
            self.notice.setText('Không mở được trình duyệt. Địa chỉ trang tạo khóa là https://aistudio.google.com/apikey')
            self.notice.show()

    def _build_appearance(self, layout):
        card = self._card(layout, 'Giao diện')
        card.unavailable('Chế độ màu', 'gsTheme', 'Giao diện OTIS dùng bảng màu tối của bộ lọc ảnh.',
                         ('Tối', 'Sáng', 'Tự động'))
        card.unavailable('Hiệu ứng chuyển động', 'gsMotion', 'Chuyển trang trong bộ lọc ảnh hiển thị tức thì.', checked=False)
        card.unavailable('Ảnh động khi rê chuột', 'gsHover', 'Ảnh thu nhỏ là khung hình tĩnh.', checked=False)
        card.unavailable('Kiểu duyệt tờ', 'gsSheets', 'Kiểu duyệt tờ cần trình dàn trang album.', ('Dải ngang', 'Lướt 3D'))
        card.unavailable('Khi tạo album, AI', 'gsAlbumAI', 'Bản lọc ảnh chưa có chức năng tạo album.',
                         ('Hỏi mỗi lần', 'Luôn AI', 'Luôn thủ công'))
        self.view_choices = self._choices(card, 'Kiểu xem ảnh',
                                          [(k, v, 'gsView' + k) for k, v in VIEWS.items()],
                                          lambda mode: self.view_buttons[mode].click())
        self.size_choices = self._choices(card, 'Cỡ ô Thư viện',
                                          [(width, text, 'gsSize' + key) for key, text, width in SIZES],
                                          self.review.thumb_slider.setValue)
        self.size_hint = _label('', 'note')
        card.rows.addWidget(self.size_hint)
        self.background_choices = self._choices(card, 'Nền xem trước',
                                                [(k, v, 'gsBackground' + k) for k, v in BACKGROUNDS.items()],
                                                self._change_background)
        self.scale = QSlider(Qt.Orientation.Horizontal)
        self.scale.setObjectName('gsScale')
        self.scale.setAccessibleName('Cỡ giao diện')
        self.scale.setRange(50, 110)
        self.scale.setSingleStep(5)
        self.scale.setPageStep(5)
        self.scale.setMinimumWidth(92)
        try:
            saved_scale = int(self.store.value('appearance/scale', 100))
        except (ValueError, TypeError, OverflowError):
            saved_scale = 100
        self.scale.setValue(saved_scale if 50 <= saved_scale <= 110 else 100)
        self.scale_value = _label(f'{self.scale.value()}%')
        reset = _button('Mặc định', 'gsDefaultScale', lambda: self.scale.setValue(100))
        card.row('Cỡ giao diện', [self.scale, self.scale_value, reset], 'Thay đổi cỡ chữ và khoảng đệm của các điều khiển.')
        self.scale.valueChanged.connect(self._scale_changed)
        self.scale.sliderReleased.connect(lambda: self._scale_changed(self.scale.value()))

    def _build_album(self, layout):
        card = self._card(layout, 'Chất lượng xuất')
        card.unavailable('Chất lượng xuất', 'gsDpi', 'Xuất tờ album theo DPI cần bộ xuất album in hoặc web.',
                         ('Chuẩn in · 300 DPI', 'Web nhẹ · 150 DPI'))
        card = self._card(layout, 'Ảnh & sắp xếp')
        card.unavailable('Sắp xếp ảnh theo', 'gsAlbumSort', 'Thứ tự này áp dụng khi dàn ảnh vào album.', ('Tên file',))
        card.unavailable('Ảnh vào khung', 'gsFrameFit', 'Căn ảnh vào khung cần trình dàn trang album.',
                         ('Lấp đầy khung', 'Nguyên ảnh'))
        card = self._card(layout, 'Chữ trên tờ')
        card.unavailable('Chữ tự đổi màu theo nền', 'gsTextColor', 'Chữ trên tờ cần trình thiết kế album.', checked=False)
        card = self._card(layout, 'Thư mục xuất')
        card.unavailable('Thư mục xuất cố định', 'gsExportFolder',
                         'Bản này chưa xuất tờ album. Thư mục chuyển ảnh nằm trong Cài đặt lọc.', 'Chọn…')
        card = self._card(layout, 'Đóng dấu thương hiệu')
        reason = 'Đóng dấu và xử lý logo cần bộ xuất album.'
        card.unavailable('Đóng dấu vào album', 'gsBranding', reason, checked=False)
        card.unavailable('Logo ảnh', 'gsLogo', reason, 'Chọn tệp…')
        card.unavailable('Kiểu ký tên', 'gsSignature', reason, ('Logo', 'Chữ ký', 'Cả hai'))
        card.unavailable('Màu logo', 'gsLogoColor', reason, ('Tự động', 'Trắng', 'Đen', 'Giữ nguyên'))
        card.unavailable('Vị trí đóng dấu', 'gsPlacement', reason, ('Tự do — tránh mặt, tự chọn cỡ',))

    def _build_shortcuts(self, layout):
        card = self._card(layout, 'Phím tắt')
        for title, key in (('Hoàn tác', QKeySequence.StandardKey.Undo), ('Làm lại', QKeySequence.StandardKey.Redo)):
            keys = QKeySequence.keyBindings(key)
            card.row(title, [_label(' / '.join(seq.toString(QKeySequence.SequenceFormat.NativeText) for seq in keys))])
        space_label = ('Giữ ảnh đang chọn' if self.review.launch_workflow_version >= 3 else 'Đổi quyết định giữ ảnh')
        for title, keys in (('Đóng hộp thoại hoặc bỏ chọn trong lưới', 'Esc'),
                            ('Ảnh trước / ảnh sau ở chế độ xem lớn', '← / →'),
                            ('Di chuyển trong danh sách ảnh', '← ↑ ↓ →'),
                            ('Mở ảnh đang chọn', 'Enter'), (space_label, 'Space'),
                            ('Mở thao tác cho ảnh đang chọn', 'Menu / Shift+F10')):
            card.row(title, [_label(keys)])

    def _build_advanced(self, layout):
        card = self._card(layout, 'Nâng cao')
        card.row('API AI — Google Gemini', [_button('Mở trang', 'gsOpenApi', lambda: self.navigation.setCurrentRow(self.tab_ids.index('api')))])
        card.unavailable('Ngưỡng kỹ thuật in ấn (DPI · JPEG · vùng an toàn)', 'gsPrint', 'Bản lọc ảnh chưa xuất tờ in.')
        card.unavailable('Ẩn file phụ trợ .json', 'gsHideJson', 'Danh sách ảnh tự lọc theo định dạng ảnh. Trình quản lý tệp album chưa được tích hợp.', checked=False)
        card.unavailable('Font thiết kế PSD (font riêng của Studio)', 'gsFonts', 'Bản lọc ảnh chưa nhập mẫu thiết kế PSD.')
        card.unavailable('Album — thiết lập khác', 'gsAdvancedAlbum', 'Bố cục, hiệu ứng và vị trí panel cần trình dàn trang album.')
        card.unavailable('Giao diện nâng cao', 'gsAdvancedAppearance', 'Bản này chưa hỗ trợ biến thể thương hiệu hoặc tùy chỉnh hiển thị tiến trình AI.')
        card.unavailable('AI thiết kế thông minh', 'gsDesignAI', 'Chọn chữ theo thể loại và học gu cần AI thiết kế album.')
        card.unavailable('Dọn kho album mồ côi', 'gsOrphans', 'Bản lọc ảnh chưa quản lý kho album để rà soát.', 'Rà soát')
        card.unavailable('Xử lý video bằng', 'gsVideo', 'Bộ lọc hiện chỉ xử lý ảnh tĩnh.', ('Tự chọn',))

    def preview_background(self):
        key = self.store.value('appearance/background', 'Checker')
        return key if isinstance(key, str) and key in BACKGROUNDS else 'Checker'

    def apply_preview_background(self, dialog):
        background = self.preview_background()
        apply_preview_surface(dialog.scroll.viewport(), dialog.image_label, background)
        apply_preview_surface(dialog.peer_scroll.viewport(), dialog.peer_image, background)

    def _change_background(self, key):
        self._store({'appearance/background': key})
        viewer = getattr(self.review, 'large_review', None)
        if viewer is not None:
            viewer.set_preview_background(key)

    def _scale_changed(self, value):
        self.scale_value.setText(f'{value}%')
        if not self.scale.isSliderDown():
            self._store({'appearance/scale': value})
            self.apply_scale()

    def apply_scale(self):
        factor = self.scale.value() / 100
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

    def _restore_gallery(self):
        mode = self.store.value('gallery/view', self.review.grid.display_mode)
        if not isinstance(mode, str) or mode not in VIEWS:
            mode = 'GRID'
        if self.review.grid.display_mode != mode:
            self.view_buttons[mode].click()
        self._restore_width(mode)

    def _restore_width(self, mode):
        if mode != 'GRID':
            return
        slider = self.review.thumb_slider
        default = self.review.grid.card_delegate.card_width
        try:
            width = int(self.store.value('gallery/width-' + mode, default))
        except (TypeError, ValueError, OverflowError):
            width = default
        width = min(slider.maximum(), max(slider.minimum(), width))
        with QSignalBlocker(slider):
            slider.setValue(width)
        if width != default:
            self.review.grid.set_thumbnail_size(width)

    def _gallery_mode_changed(self, mode):
        self._restore_width(mode)
        self._store({'gallery/view': mode})
        self._sync_choices()

    def _gallery_width_changed(self, width):
        mode = self.review.grid.display_mode
        if mode == 'GRID' and not self.review.thumb_slider.isSliderDown():
            self._store({'gallery/width-' + mode: width})
        self._sync_choices()

    def _sync_choices(self):
        mode = self.review.grid.display_mode
        width = self.review.thumb_slider.value()
        self.view_choices[mode].setChecked(True)
        self.background_choices[self.preview_background()].setChecked(True)
        size_group = next(iter(self.size_choices.values())).group()
        size_group.setExclusive(False)
        for value, button in self.size_choices.items():
            button.setEnabled(mode == 'GRID')
            button.setChecked(mode == 'GRID' and width == value)
        size_group.setExclusive(True)
        hints = {'LIST': 'Danh sách dùng chiều cao dòng cố định.', 'LARGE': 'Ảnh đang xem lớn được căn vừa khung.'}
        self.size_hint.setText(hints.get(mode, f'Chiều rộng ô ảnh hiện tại: {width} px'))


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
    global_header_layout.addWidget(button)
    window.general_settings_button = button
    if dialog.scale.value() != 100:
        dialog.apply_scale()
    viewer = getattr(window, 'large_review', None)
    if viewer is not None:
        viewer.set_preview_background(dialog.preview_background())
    return dialog
