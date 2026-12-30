"""Shared Studio palette and native settings dialog layout."""
from dataclasses import dataclass


@dataclass(frozen=True)
class ThemeTokens:
    background: str
    foreground: str
    focus: str
    accent: str
    side: str = "#17181B"
    panel: str = "#202126"
    field: str = "#27292F"
    muted: str = "#AEB3BE"
    edge: str = "#454850"
    hover: str = "#F5D6A6"
    pressed: str = "#D7AE73"
    ink: str = "#251C10"

    @classmethod
    def high_contrast(cls):
        return cls("#000000", "#FFFFFF", "#FFD740", "#00E5FF",
                   "#000000", "#000000", "#000000", "#FFFFFF", "#FFFFFF")

    @classmethod
    def dark(cls):
        return cls("#1E1E1E", "#F0F0F0", "#3D8DCC", "#D6B477",
                   side="#252525", panel="#303030", field="#303030",
                   muted="#9CA0A8", edge="#444444", ink="#1E1E1E")

    @classmethod
    def light(cls):
        return cls("#FFFFFF", "#17191E", "#005AA8", "#715216")


STUDIO = ThemeTokens.dark()
UI_FONT_FAMILY = "Segoe UI Variable"


def set_ui_font_family(family: str):
    """Set the central UI family after a bundled font has been registered."""
    global UI_FONT_FAMILY
    family = " ".join(str(family).split()).strip("'\"")
    if family:
        UI_FONT_FAMILY = family


def motion_enabled():
    """Read SPI_GETCLIENTAREAANIMATION on each transition. Fail closed."""
    import ctypes
    import sys
    if sys.platform != "win32":
        return False
    from .accessibility import windows_high_contrast
    enabled = ctypes.c_int()
    try:
        return bool(not windows_high_contrast() and ctypes.windll.user32.SystemParametersInfoW(
            0x1042, 0, ctypes.byref(enabled), 0) and enabled.value)
    except (AttributeError, OSError):
        return False


def tooltip_style(t):
    return f"""
    QToolTip {{background:{t.panel}; color:{t.foreground}; border:1px solid {t.edge};
              border-radius:6px; padding:4px 8px; font:500 12px '{UI_FONT_FAMILY}';}}
    """


def toast_style(t):
    return f"""
    QFrame#otisTaskToast {{background:{t.panel}; border:1px solid {t.edge}; border-radius:8px;}}
    QLabel {{color:{t.foreground}; background:transparent; font:500 14px '{UI_FONT_FAMILY}';}}
    """


def dialog_style(t, *, primary="gsSave"):
    return tooltip_style(t) + f"""
    QInputDialog, QMessageBox {{background:{t.side}; color:{t.foreground};}}
    QComboBox, QComboBox QAbstractItemView {{background:{t.field}; color:{t.foreground};}}
    QFrame#studioSurface, QWidget#historyPanel, QWidget#photoDetailPanel {{
        background:{t.side}; border:1px solid {t.edge}; border-radius:12px;
    }}
    QFrame#studioCard {{background:{t.panel}; border-radius:8px;}}
    QScrollArea#studioScroll, QWidget#studioBody, QWidget#studioViewport {{
        background:transparent; border:0;
    }}
    QLabel {{background:transparent; color:{t.foreground}; font:500 14px '{UI_FONT_FAMILY}';}}
    QLabel#studioTitle {{font:700 20px '{UI_FONT_FAMILY}';}}
    QLabel#studioLabel {{font-weight:500;}}
    QLabel#studioHint {{color:{t.muted}; font-size:12px;}}
    QLabel#gsNotice, QLabel#studioWarning {{color:{t.accent};}}
    QLineEdit, QPushButton {{
        color:{t.foreground}; background:{t.field}; border:1px solid {t.edge};
        border-radius:8px; padding:6px 12px; font:500 13px '{UI_FONT_FAMILY}';
    }}
    QLineEdit {{background:{t.background}; placeholder-text-color:{t.muted}; selection-background-color:#705a34;}}
    QPushButton:hover {{background:{t.panel}; border-color:{t.muted};}}
    QPushButton:pressed {{background:{t.background};}}
    QPushButton#{primary} {{background:{t.accent}; color:{t.ink}; border-color:{t.accent}; font-weight:600;}}
    QPushButton#{primary}:hover {{background:{t.hover};}}
    QPushButton#{primary}:pressed {{background:{t.pressed};}}
    QPushButton#studioClose {{padding:0; border-color:transparent; background:transparent; font-size:16pt;}}
    QPushButton#studioClose:hover {{background:{t.field};}}
    QPushButton:focus, QPushButton#studioClose:focus, QLineEdit:focus {{border-color:{t.focus};}}
    QPushButton#{primary}:focus {{border-color:{t.focus};}}
    QPushButton#{primary}:disabled, QLineEdit:disabled {{background:{t.side}; color:{t.muted}; border-color:{t.edge};}}
    QPushButton:disabled {{color:{t.muted}; background:{t.side}; border-color:{t.edge};}}
    QScrollBar:vertical {{background:transparent; width:8px;}}
    QScrollBar::handle:vertical {{background:{t.edge}; border-radius:4px; min-height:24px;}}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{height:0;}}
    """


def filter_style(t, *, primary="primary"):
    return dialog_style(t, primary=primary) + f"""
    QTabWidget::pane, QWidget#filterPage {{background:{t.panel}; border:0; border-radius:8px;}}
    QTabBar::tab {{
        color:{t.muted}; background:{t.side}; padding:8px 16px; font:500 13px '{UI_FONT_FAMILY}';
        border-bottom:2px solid transparent;
    }}
    QTabBar::tab:hover {{color:{t.foreground};}}
    QTabBar::tab:selected {{color:{t.accent}; border-bottom-color:{t.accent};}}
    QTabBar::tab:selected:focus {{border-bottom-color:{t.focus};}}
    QLabel#sectionTitle {{color:{t.accent}; font:700 16px '{UI_FONT_FAMILY}';}}
    QLabel#rangeValue {{color:{t.accent}; font-weight:600;}}
    QLabel#formError {{color:#D98282;}}
    QPlainTextEdit, QComboBox, QAbstractSpinBox {{
        background:{t.background}; color:{t.foreground}; font:500 14px '{UI_FONT_FAMILY}';
        border:1px solid {t.edge}; border-radius:8px; padding:5px 8px;
        selection-background-color:#705a34; selection-color:{t.foreground};
    }}
    QPlainTextEdit {{padding:8px;}}
    QPlainTextEdit#filterChanges {{color:{t.accent};}}
    QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {{width:20px;}}
    QPushButton#{primary}:disabled {{background:{t.field}; color:{t.muted}; border-color:{t.edge};}}
    QPushButton {{min-height:20px;}}
    QSlider::groove:horizontal {{height:4px; background:{t.edge}; border-radius:2px;}}
    QSlider::sub-page:horizontal {{background:{t.accent};}}
    QSlider::handle:horizontal {{background:{t.accent}; width:14px; margin:-5px 0; border-radius:7px;}}
    QComboBox, QAbstractSpinBox {{min-height:20px;}}
    QCheckBox, QRadioButton {{color:{t.foreground}; spacing:8px; font:500 14px '{UI_FONT_FAMILY}';}}
    QCheckBox::indicator, QRadioButton::indicator {{
        width:14px; height:14px; border:2px solid {t.muted}; border-radius:5px; background:{t.background};
    }}
    QRadioButton::indicator {{border-radius:9px;}}
    QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
        background:{t.accent}; border:4px solid {t.background}; width:10px; height:10px;
    }}
    QCheckBox::indicator:focus, QRadioButton::indicator:focus {{border-color:{t.focus};}}
    QCheckBox::indicator:disabled, QRadioButton::indicator:disabled {{border-color:{t.edge};}}
    QCheckBox::indicator:disabled:checked, QRadioButton::indicator:disabled:checked {{background:{t.muted};}}
    QCheckBox:disabled, QRadioButton:disabled {{color:{t.muted};}}
    QAbstractSpinBox:disabled, QComboBox:disabled {{
        color:{t.muted}; background:{t.side};
    }}
    QSlider::handle:horizontal:focus {{background:{t.focus};}}
    QSlider::handle:horizontal:disabled {{background:{t.muted};}}
    QPushButton#preset {{padding:4px 6px; border-radius:8px;}}
    QPushButton:checked {{border-color:{t.accent}; color:{t.accent}; background:{t.background};}}
    QPushButton:checked:focus, QPlainTextEdit:focus, QComboBox:focus, QAbstractSpinBox:focus {{
        border-color:{t.focus};
    }}
    QProgressBar {{background:{t.edge}; border:0; border-radius:3px;}}
    QProgressBar::chunk {{background:{t.accent}; border-radius:3px;}}
    """


def review_style(t, *, primary="primary"):
    return filter_style(t, primary=primary) + f"""
    QListWidget, QTableView, QTreeView, QTextEdit {{
        background:{t.background}; color:{t.foreground}; gridline-color:{t.edge};
        border:1px solid {t.edge}; border-radius:8px; outline:none;
        selection-background-color:#393127; selection-color:{t.accent};
    }}
    QListWidget::item {{padding:6px; border-bottom:1px solid {t.panel};}}
    QListWidget::item:hover {{background:{t.field};}}
    QListWidget::item:selected {{background:#393127; color:{t.accent};}}
    QListWidget:focus, QTableView:focus, QTreeView:focus, QTextEdit:focus {{border-color:{t.focus};}}
    QHeaderView {{background:{t.panel};}}
    QHeaderView::section, QTableCornerButton::section {{
        background:{t.panel}; color:{t.muted}; border:0; padding:5px;
    }}
    QLabel#reviewPreview {{background:{t.background}; border-radius:8px;}}
    QLabel#muted {{color:{t.muted}; font-size:12px;}}
    QLabel#queueTitle {{color:{t.accent}; font:700 13px '{UI_FONT_FAMILY}';}}
    QPushButton {{padding:4px 9px; border-radius:8px;}}
    """


def dialog_surface(dialog, style):
    """Shared frame, including for blocking dialogs without a close action."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QFrame, QGridLayout, QVBoxLayout
    from .accessibility import windows_high_contrast

    dialog.setWindowModality(Qt.WindowModality.WindowModal)
    dialog.setWindowFlag(Qt.WindowType.FramelessWindowHint)
    dialog.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    dialog.setStyleSheet(style(ThemeTokens.high_contrast() if windows_high_contrast() else STUDIO))
    outer = QGridLayout(dialog)
    outer.setContentsMargins(0, 0, 0, 0)
    surface = QFrame()
    surface.setObjectName("studioSurface")
    outer.addWidget(surface, 0, 0)
    stack = QVBoxLayout(surface)
    stack.setContentsMargins(20, 20, 20, 20)
    stack.setSpacing(16)
    return stack


def dialog_header(dialog, *, detail=None, wrap=False, movable=True):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton

    class Title(QLabel):
        def mousePressEvent(self, event):
            if event.button() == Qt.MouseButton.LeftButton and dialog.windowHandle().startSystemMove():
                event.accept()
                return
            super().mousePressEvent(event)

    header = QHBoxLayout()
    title = Title(dialog.windowTitle()) if movable else QLabel(dialog.windowTitle())
    title.setTextFormat(Qt.TextFormat.PlainText)
    title.setWordWrap(wrap)
    title.setObjectName("studioTitle")
    header.addWidget(title, 1)
    if detail is not None:
        header.addWidget(detail)
    close = QPushButton("×")
    close.setObjectName("studioClose")
    close.setAccessibleName("Đóng")
    close.setToolTip("Đóng (Esc)")
    close.setAutoDefault(False)
    close.setFixedSize(34, 34)
    close.clicked.connect(dialog.reject)
    header.addWidget(close)
    return header


def dialog_layout(dialog, width, height, *, filter_controls=False, review=False,
                  header_detail=None, primary="primary"):
    """Keep title and actions reachable when the content needs to scroll."""
    from functools import partial
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QHBoxLayout, QScrollArea, QSizeGrip, QVBoxLayout, QWidget

    style = filter_style if filter_controls else dialog_style
    if review:
        style = partial(review_style, primary=primary)
    stack = dialog_surface(dialog, style)
    stack.addLayout(dialog_header(dialog, detail=header_detail, wrap=filter_controls))
    if filter_controls:
        # These forms already scroll inside each tab or read-only text view.
        layout = QVBoxLayout()
        layout.setSpacing(10)
        stack.addLayout(layout, 1)
    else:
        scroll = QScrollArea()
        scroll.setObjectName("studioScroll")
        scroll.viewport().setObjectName("studioViewport")
        scroll.setWidgetResizable(True)
        body = QWidget()
        body.setObjectName("studioBody")
        layout = QVBoxLayout(body)
        layout.setContentsMargins(0, 0, 0, 0)
        if not review:
            layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setSpacing(10 if review else 12)
        scroll.setWidget(body)
        stack.addWidget(scroll, 1)
    footer = QHBoxLayout()
    footer.setSpacing(8)
    stack.addLayout(footer)

    class CornerGrip(QSizeGrip):
        def paintEvent(self, event):
            from PySide6.QtGui import QColor, QPainter
            painter = QPainter(self)
            painter.setPen(QColor(STUDIO.muted))
            painter.drawLine(1, 8, 8, 1)
            painter.drawLine(5, 8, 8, 5)
            painter.end()

    grip = CornerGrip(dialog)
    grip.setFixedSize(20, 20)
    dialog.layout().addWidget(grip, 0, 0, Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight)
    bounds = (dialog.parentWidget() or dialog).screen().availableGeometry()
    width = min(width, bounds.width() - 48)
    height = min(height, int(bounds.height() * .85))
    dialog.setMinimumSize(min(width, 520), min(height, 340))
    dialog.resize(width, height)
    return layout, footer


def dialog_card(layout):
    from PySide6.QtWidgets import QFrame, QVBoxLayout
    card = QFrame()
    card.setObjectName("studioCard")
    body = QVBoxLayout(card)
    body.setContentsMargins(16, 12, 16, 12)
    body.setSpacing(8)
    layout.addWidget(card)
    return body
