"""Finds free places for notes on the available screens."""

from __future__ import annotations

from collections.abc import Sequence

from PySide6.QtCore import QPoint, QRect, QSize

MARGIN = 24
GAP = 12
_VISIBLE_PART = 40


def is_reachable(geometry: QRect, screens: Sequence[QRect]) -> bool:
    """Return whether enough of a note is visible to grab it with the mouse."""
    for screen in screens:
        visible = geometry.intersected(screen)
        if visible.width() >= _VISIBLE_PART and visible.height() >= _VISIBLE_PART:
            return True
    return False


def find_free_place(size: QSize, screen: QRect, occupied: Sequence[QRect]) -> QRect:
    """Return the first free place in columns from the upper right corner.

    Windows arranges desktop icons from the left, so the right side is
    usually free. If the screen is full, the upper right corner is used.

    :param size: size of the new note
    :param screen: usable area of the screen
    :param occupied: areas of the existing notes
    """
    left = screen.right() - MARGIN - size.width() + 1
    while left >= screen.left() + MARGIN:
        candidate = QRect(QPoint(left, screen.top() + MARGIN), size)
        while candidate.bottom() <= screen.bottom() - MARGIN:
            blocking = [area for area in occupied if area.intersects(candidate)]
            if not blocking:
                return candidate
            candidate.moveTop(max(area.bottom() for area in blocking) + 1 + GAP)
        left -= size.width() + GAP
    return QRect(
        QPoint(screen.right() - MARGIN - size.width() + 1, screen.top() + MARGIN), size
    )
