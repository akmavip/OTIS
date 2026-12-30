"""Compact switch with native checkbox keyboard and accessibility behavior."""
from PySide6.QtCore import QEasingCurve, QRect, QSize, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QCheckBox


class SwitchControl(QCheckBox):
    def __init__(self, text=""):
        super().__init__(text)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setMinimumSize(self.sizeHint())
        if text:
            self.setAccessibleName(text)
        else:
            self.setFixedSize(self.sizeHint())

    def sizeHint(self):
        return QSize(34 + (7 + self.fontMetrics().horizontalAdvance(self.text()) if self.text() else 0), 26)

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        enabled, checked = self.isEnabled(), self.isChecked()
        rtl = self.layoutDirection() == Qt.LayoutDirection.RightToLeft
        x = self.width() - 33 if rtl else 1
        y = (self.height() - 17) // 2
        outline = "#efd296" if self.hasFocus() else "#87909e"
        track = "#997c48" if checked else "#3d4754"
        knob = "#ffe3a9" if checked else "#dce2eb"
        if not enabled:
            track, knob, outline = "#303741", "#959fad", "#626e7e"
        elif self.underMouse():
            track = "#aa8a50" if checked else "#4b5666"
        painter.setPen(QColor(outline))
        painter.setBrush(QColor(track))
        painter.drawRoundedRect(x, y, 31, 17, 8, 8)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(knob))
        painter.drawEllipse(x + (16 if checked != rtl else 3), y + 3, 11, 11)
        if self.text():
            label = QRect(0 if rtl else 40, 0, max(0, self.width() - 40), self.height())
            painter.setPen(QColor("#e5e7eb" if enabled else "#939ca9"))
            painter.drawText(label, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeading, self.text())
        painter.end()


class SettingsSwitch(SwitchControl):
    """Full-width labelled checkbox with a trailing switch, local paint only."""

    def __init__(self, text):
        super().__init__(text)
        self.setStyleSheet("font:600 10pt 'Segoe UI Variable';")
        from .accessibility import windows_high_contrast
        self.setProperty("highContrast", windows_high_contrast())
        self._position = 0.
        self._slide = QVariantAnimation(self)
        self._slide.setDuration(110)
        self._slide.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._slide.valueChanged.connect(self._move_knob)
        self.toggled.connect(self._transition)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def sizeHint(self):
        metrics = self.fontMetrics()
        return QSize(metrics.horizontalAdvance(self.text()) + 56, max(30, metrics.lineSpacing() + 8))

    def _move_knob(self, value):
        self._position = value
        self.update()

    def _transition(self, checked):
        from .theme import motion_enabled
        self._slide.stop()
        if not self.isVisible() or not motion_enabled():
            self._move_knob(float(checked))
            return
        self._slide.setStartValue(self._position)
        self._slide.setEndValue(float(checked))
        self._slide.start()

    def hideEvent(self, event):
        self._slide.stop()
        self._move_knob(float(self.isChecked()))
        super().hideEvent(event)

    def paintEvent(self, event):
        from .theme import STUDIO, ThemeTokens
        t = ThemeTokens.high_contrast() if self.property("highContrast") else STUDIO
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QColor(t.foreground if self.isEnabled() else t.muted))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeading, self.text())
        rtl = self.layoutDirection() == Qt.LayoutDirection.RightToLeft
        x = 4 if rtl else self.width() - 40
        y = (self.height() - 20) // 2
        on = self.isChecked()
        off_track = t.background if self.property("highContrast") else t.edge
        track = (t.hover if self.underMouse() else t.accent) if on else off_track
        if not self.isEnabled():
            track = t.field
        painter.setPen(QColor(track if on else t.muted))
        painter.setBrush(QColor(track))
        painter.drawRoundedRect(x, y, 36, 20, 10, 10)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(t.ink if on and self.isEnabled() else t.foreground))
        pos = self._position if self._slide.state() == QVariantAnimation.State.Running else float(on)
        painter.drawEllipse(x + 2 + round(16 * (1 - pos if rtl else pos)), y + 2, 16, 16)
        if self.hasFocus():
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(t.focus), 2))
            painter.drawRoundedRect(x - 3, y - 3, 42, 26, 13, 13)
        painter.end()
