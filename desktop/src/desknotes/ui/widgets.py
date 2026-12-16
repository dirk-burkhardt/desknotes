"""Small building blocks that several dialogs share."""

from __future__ import annotations

from PySide6.QtWidgets import QLabel


def create_paragraph(text: str, width: int) -> QLabel:
    """Return a text that wraps at a fixed width and is always fully visible.

    Qt does not reserve enough height for wrapped texts in dialogs if the
    final width differs from its estimate. The height is therefore set here.
    """
    label = QLabel(text)
    label.setWordWrap(True)
    label.setFixedWidth(width)
    label.setMinimumHeight(label.heightForWidth(width))
    return label
