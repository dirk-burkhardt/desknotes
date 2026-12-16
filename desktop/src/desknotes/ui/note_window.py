"""A single note on the desktop."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QPoint, QRect, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QMouseEvent, QPainter, QPaintEvent, QPen
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from desknotes.domain.notes import ChecklistItem, Note
from desknotes.i18n import tr
from desknotes.ui import theme

DEFAULT_WIDTH = 260
MINIMUM_SIZE = QSize(150, 80)
MAXIMUM_INITIAL_HEIGHT = 420
_GRIP_SIZE = 14


class _Checkbox(QWidget):
    """Displays the state of a checklist item. It cannot be clicked."""

    def __init__(self, checked: bool, ink: QColor) -> None:
        super().__init__()
        self._checked = checked
        self._ink = ink
        self.setFixedSize(14, 18)

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802 (Qt name)
        painter = QPainter(self)
        theme.draw_checkbox(painter, QRectF(1, 3, 12, 12), self._checked, self._ink)


class _ResizeGrip(QWidget):
    """Corner that changes the size of the note.

    The grip of Qt activates the window, which desktop notes must not do.
    """

    finished = Signal()

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.ink = QColor()
        self._start: tuple[QPoint, QSize] | None = None
        self.setFixedSize(_GRIP_SIZE, _GRIP_SIZE)
        self.setCursor(Qt.CursorShape.SizeFDiagCursor)

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(self.ink, 1))
        end = _GRIP_SIZE - 3
        for offset in (2, 6):
            painter.drawLine(offset, end, end, offset)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        self._start = (event.globalPosition().toPoint(), self.window().size())

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._start:
            origin, size = self._start
            change = event.globalPosition().toPoint() - origin
            wanted = QSize(size.width() + change.x(), size.height() + change.y())
            self.window().resize(wanted.expandedTo(MINIMUM_SIZE))

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        self._start = None
        self.finished.emit()


class NoteWindow(QWidget):
    """Frameless window that shows a note and stays on the desktop.

    The whole surface moves the window. A double click requests the original
    note, because the content is edited only on the page itself.
    """

    open_requested = Signal()
    menu_requested = Signal(QPoint)
    geometry_changed = Signal()

    def __init__(self, note: Note) -> None:
        super().__init__(
            None,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowDoesNotAcceptFocus,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        self.setMinimumSize(MINIMUM_SIZE)
        self._drag_offset: QPoint | None = None
        self._was_moved = False
        self._background = QColor()
        self._border = QColor()

        self._scroll_area = QScrollArea()
        self._scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll_area.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, _GRIP_SIZE)
        layout.addWidget(self._scroll_area)

        self._grip = _ResizeGrip(self)
        self._grip.finished.connect(self.geometry_changed)
        self._scroll_area.viewport().installEventFilter(self)
        self.set_note(note)

    def set_note(self, note: Note) -> None:
        """Replace the displayed content."""
        background = theme.background_color(note.color)
        ink = theme.ink_color(background)
        muted = theme.blend(ink, background, 0.6)
        self._background = background
        self._border = theme.blend(ink, background, 0.22)
        self._grip.ink = theme.blend(ink, background, 0.45)
        self.setWindowTitle(note.title or tr("note.untitled"))
        self.setStyleSheet(
            f"""
            NoteWindow, QScrollArea, #content {{ background: {background.name()}; }}
            QLabel {{ color: {ink.name()}; background: transparent; }}
            QScrollBar:vertical {{ background: transparent; width: 8px; margin: 0; }}
            QScrollBar::handle:vertical {{ background: {self._border.name()}; min-height: 24px; }}
            QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
            """
        )
        self._scroll_area.setWidget(self._build_content(note, ink, muted))
        self.update()

    def _build_content(self, note: Note, ink: QColor, muted: QColor) -> QWidget:
        """Create the widgets for title, text and checklist."""
        content = QWidget()
        content.setObjectName("content")
        # Mouse actions on the text belong to the window itself.
        content.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(13, 11, 13, 4)
        layout.setSpacing(6)
        if note.title:
            title = self._create_label(note.title)
            font = title.font()
            font.setBold(True)
            font.setPointSizeF(font.pointSizeF() + 1)
            title.setFont(font)
            layout.addWidget(title)
        if note.text:
            layout.addWidget(self._create_label(note.text))
        for item in note.items:
            layout.addLayout(self._create_item(item, ink, muted))
        layout.addStretch()
        return content

    @staticmethod
    def _create_label(text: str) -> QLabel:
        """Create a label that never interprets the text as markup."""
        label = QLabel()
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setText(text)
        label.setFont(theme.application_font())
        label.setWordWrap(True)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Minimum)
        return label

    def _create_item(self, item: ChecklistItem, ink: QColor, muted: QColor) -> QHBoxLayout:
        """Create one line of a checklist."""
        row = QHBoxLayout()
        row.setSpacing(8)
        color = muted if item.checked else ink
        label = self._create_label(item.text)
        if item.checked:
            font = QFont(label.font())
            font.setStrikeOut(True)
            label.setFont(font)
            label.setStyleSheet(f"color: {muted.name()};")
        row.addWidget(_Checkbox(item.checked, color), 0, Qt.AlignmentFlag.AlignTop)
        row.addWidget(label, 1)
        return row

    def preferred_size(self) -> QSize:
        """Return a size that shows the whole note if it is not too long."""
        content = self._scroll_area.widget()
        height = content.layout().heightForWidth(DEFAULT_WIDTH - 2) + _GRIP_SIZE + 2
        return QSize(
            DEFAULT_WIDTH, max(MINIMUM_SIZE.height(), min(height, MAXIMUM_INITIAL_HEIGHT))
        )

    def place(self, geometry: QRect) -> None:
        """Set position and size without reporting a change by the user."""
        self.setGeometry(geometry)

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.fillRect(self.rect(), self._background)
        painter.setPen(QPen(self._border, 1))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))

    def resizeEvent(self, event) -> None:  # noqa: N802, ANN001
        super().resizeEvent(event)
        self._grip.move(self.width() - _GRIP_SIZE - 1, self.height() - _GRIP_SIZE - 1)
        self._grip.raise_()

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802
        """Treat mouse actions on the content like those on the window."""
        handlers = {
            QEvent.Type.MouseButtonPress: self.mousePressEvent,
            QEvent.Type.MouseMove: self.mouseMoveEvent,
            QEvent.Type.MouseButtonRelease: self.mouseReleaseEvent,
            QEvent.Type.MouseButtonDblClick: self.mouseDoubleClickEvent,
        }
        handler = handlers.get(event.type())
        if handler is None:
            return super().eventFilter(watched, event)
        handler(event)
        return True

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        position = event.globalPosition().toPoint()
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = position - self.pos()
            self._was_moved = False
        elif event.button() == Qt.MouseButton.RightButton:
            self.menu_requested.emit(position)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._drag_offset is not None:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            self._was_moved = True

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._drag_offset is not None and self._was_moved:
            self.geometry_changed.emit()
        self._drag_offset = None

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.open_requested.emit()
