"""Manages all notes that are visible on the desktop."""

from __future__ import annotations

from PySide6.QtCore import QObject, QPoint, QRect, QSize, QTimer, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QWidget

from desknotes.domain.notes import Note, Snapshot
from desknotes.domain.reconciler import reconcile
from desknotes.infrastructure import windows_desktop
from desknotes.infrastructure.storage import LayoutStore
from desknotes.ui.note_window import NoteWindow
from desknotes.ui.placement import find_free_place, is_reachable

_LAYER_INTERVAL_MS = 250


class DesktopBoard(QObject):
    """Creates, updates and removes note windows according to a snapshot."""

    open_requested = Signal()
    menu_requested = Signal(QPoint)

    def __init__(self, store: LayoutStore, visible: bool) -> None:
        super().__init__()
        self._store = store
        self._visible = visible
        self.windows: dict[str, NoteWindow] = {}
        self.hint: NoteWindow | None = None
        self._layer: windows_desktop.DesktopLayer | None = None
        if windows_desktop.is_supported():
            self._reference_window = QWidget()
            self._layer = windows_desktop.DesktopLayer(int(self._reference_window.winId()))
            self._layer_timer = QTimer(self, interval=_LAYER_INTERVAL_MS)
            self._layer_timer.timeout.connect(self._update_layer)
            self._layer_timer.start()
        QGuiApplication.instance().screenRemoved.connect(
            lambda _: QTimer.singleShot(0, self._restore_places)
        )
        self._refresh()

    def apply(self, snapshot: Snapshot) -> None:
        """Show exactly the notes of the snapshot."""
        self._store.notes = reconcile(self._store.notes, snapshot.notes)
        self._refresh()
        self._store.save()

    def clear(self) -> None:
        """Remove all notes, for example after the label has been changed."""
        self._store.notes = []
        self._refresh()
        self._store.save()

    def show_hint(self, note: Note) -> NoteWindow:
        """Show a hint next to the notes and return its window."""
        self.hide_hint()
        self.hint = NoteWindow(note)
        self.hint.place(self._find_place(self.hint.preferred_size()))
        self._show(self.hint)
        return self.hint

    def hide_hint(self) -> None:
        """Remove the hint, if there is one."""
        if self.hint:
            self.hint.hide()
            self.hint.deleteLater()
            self.hint = None

    def _all_windows(self) -> list[NoteWindow]:
        """Return the windows of all notes and of the hint."""
        return [*self.windows.values(), *([self.hint] if self.hint else [])]

    def _find_place(self, size: QSize, ignored: NoteWindow | None = None) -> QRect:
        """Return a free place on the primary screen."""
        occupied = [window.geometry() for window in self._all_windows() if window is not ignored]
        screen = QGuiApplication.primaryScreen().availableGeometry()
        return find_free_place(size, screen, occupied)

    def set_visible(self, visible: bool) -> None:
        """Show or hide all notes."""
        self._visible = visible
        for window in self._all_windows():
            self._show(window)

    def _refresh(self) -> None:
        """Adjust the windows to the stored notes."""
        wanted = {placed.id: placed.note for placed in self._store.notes}
        for note_id in self.windows.keys() - wanted.keys():
            window = self.windows.pop(note_id)
            window.hide()
            window.deleteLater()
        for note_id, note in wanted.items():
            if note_id in self.windows:
                self.windows[note_id].set_note(note)
            else:
                self._add_window(note_id, NoteWindow(note))

    def _add_window(self, note_id: str, window: NoteWindow) -> None:
        """Connect, place and show a new window."""
        window.open_requested.connect(self.open_requested)
        window.menu_requested.connect(self.menu_requested)
        window.geometry_changed.connect(lambda: self._remember(note_id))
        window.place(self._determine_place(note_id, window))
        self.windows[note_id] = window
        self._show(window)

    def _determine_place(self, note_id: str, window: NoteWindow) -> QRect:
        """Return the stored place, or a free one if it is not reachable."""
        screens = [screen.availableGeometry() for screen in QGuiApplication.screens()]
        stored = self._store.geometries.get(note_id)
        if stored and is_reachable(QRect(*stored), screens):
            return QRect(*stored)
        size = QRect(*stored).size() if stored else window.preferred_size()
        return self._find_place(size, ignored=window)

    def _restore_places(self) -> None:
        """Bring notes back that were on a screen that has been removed."""
        if QGuiApplication.primaryScreen() is None:
            return
        for note_id, window in self.windows.items():
            window.place(self._determine_place(note_id, window))

    def _show(self, window: NoteWindow) -> None:
        """Apply the current visibility to one window."""
        window.setVisible(self._visible)
        if self._visible and self._layer:
            self._layer.apply(int(window.winId()))

    def _remember(self, note_id: str) -> None:
        """Store the place that the user has chosen."""
        window = self.windows.get(note_id)
        if window is None:
            return
        self._store.geometries[note_id] = window.geometry().getRect()
        self._store.save()
        if self._layer:
            self._layer.apply(int(window.winId()))

    def _update_layer(self) -> None:
        """Follow the "Show desktop" function of Windows."""
        if self._visible and self._layer:
            self._layer.update(int(window.winId()) for window in self._all_windows())
