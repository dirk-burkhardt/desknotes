"""Colours, the font and the icon of the program."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPen, QPixmap, QPolygonF

PAPER = "#f4f1e8"
"""Background of notes without a colour of their own."""

_INK_DARK = "#1f2328"
_INK_LIGHT = "#f3f3f1"
_ICON_SHEET = "#f4d35e"
_ICON_FOLD = "#b98a1c"
_WHITE = "#ffffff"

ICON_SIZES = (16, 24, 32, 48, 64, 128, 256)


def application_font() -> QFont:
    """Return the only font of the program."""
    font = QFont()
    font.setFamilies(["Helvetica Neue", "Helvetica", "Arial"])
    font.setPointSize(10)
    return font


def background_color(color: str | None) -> QColor:
    """Return the paper colour of a note. Plain white is replaced by PAPER."""
    return QColor(PAPER if color in (None, _WHITE) else color)


def ink_color(background: QColor) -> QColor:
    """Return a text colour that is readable on the background."""
    luminance = (
        0.2126 * background.redF() + 0.7152 * background.greenF() + 0.0722 * background.blueF()
    )
    return QColor(_INK_DARK if luminance > 0.45 else _INK_LIGHT)


def blend(foreground: QColor, background: QColor, share: float) -> QColor:
    """Mix two colours. ``share`` is the part of the foreground from 0 to 1."""
    return QColor.fromRgbF(
        *(
            getattr(foreground, channel)() * share + getattr(background, channel)() * (1 - share)
            for channel in ("redF", "greenF", "blueF")
        )
    )


def draw_icon(size: int) -> QPixmap:
    """Draw the program icon, a sheet of paper with a folded corner."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(size / 32, size / 32)
    painter.setPen(Qt.PenStyle.NoPen)

    painter.setBrush(QColor(_ICON_SHEET))
    painter.drawPolygon(
        QPolygonF([QPointF(3, 3), QPointF(29, 3), QPointF(29, 20), QPointF(20, 29), QPointF(3, 29)])
    )
    painter.setBrush(QColor(_ICON_FOLD))
    painter.drawPolygon(QPolygonF([QPointF(20, 20), QPointF(29, 20), QPointF(20, 29)]))

    painter.setPen(QPen(QColor(_INK_DARK), 2.4))
    painter.drawLine(QPointF(8, 10.5), QPointF(24, 10.5))
    painter.drawLine(QPointF(8, 16), QPointF(18, 16))
    painter.end()
    return pixmap


def application_icon() -> QIcon:
    """Return the program icon in all common sizes."""
    icon = QIcon()
    for size in ICON_SIZES:
        icon.addPixmap(draw_icon(size))
    return icon


def draw_checkbox(painter: QPainter, area: QRectF, checked: bool, ink: QColor) -> None:
    """Draw a plain checkbox in the colour of the text."""
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(ink, 1.2))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRect(area)
    if checked:
        painter.setPen(QPen(ink, 1.6))
        painter.drawPolyline(
            QPolygonF(
                [
                    QPointF(area.left() + area.width() * 0.22, area.top() + area.height() * 0.52),
                    QPointF(area.left() + area.width() * 0.43, area.top() + area.height() * 0.74),
                    QPointF(area.left() + area.width() * 0.80, area.top() + area.height() * 0.28),
                ]
            )
        )
