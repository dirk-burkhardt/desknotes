"""Opens the notes page and knows its window."""

from __future__ import annotations

import re

from PySide6.QtCore import QObject, QTimer

from desknotes.infrastructure import browser, windows_desktop

_SEARCH_INTERVAL_MS = 300
_SEARCH_ATTEMPTS = 40

# The title of an app window is the title of the page. Google separates the
# words with a no-break space in some languages.
_WINDOW_TITLE = re.compile(r"Google\s+(Notizen|Keep)", re.IGNORECASE)


class NotesPage(QObject):
    """Opens the page in a window of its own and finds this window again.

    Browsers hand a new window over to a process that is already running, so
    the started process does not lead to the window. Instead, the windows
    before and after the start are compared.
    """

    def __init__(self) -> None:
        super().__init__()
        self._window: int | None = None
        self._windows_before: set[int] = set()
        self._attempts = 0
        self._search_timer = QTimer(self, interval=_SEARCH_INTERVAL_MS)
        self._search_timer.timeout.connect(self._search_window)

    def current_window(self) -> int | None:
        """Return the window of the page, if it is open.

        A window from an earlier run of the program is recognised by its
        title. The method may be called from any thread.
        """
        if not windows_desktop.is_supported():
            return None
        window = self._window
        if window and windows_desktop.is_open(window):
            return window
        return next(iter(self._windows_with_title()), None)

    def open(self, label: str, preference: str, always_new: bool = False) -> None:
        """Show the page with the notes of a label.

        :param always_new: open a new window even if there is one, because
            an existing window may show a different label
        :raises browser.BrowserNotFound: if no supported browser is installed
        """
        if not always_new:
            window = self.current_window()
            if window and windows_desktop.activate_window(window):
                return
            if self._search_timer.isActive():
                return  # A window has just been requested and is about to appear.
        self._window = None
        if windows_desktop.is_supported():
            self._windows_before = windows_desktop.browser_windows()
        browser.open_label(label, preference)
        if windows_desktop.is_supported():
            self._attempts = 0
            self._search_timer.start()

    @staticmethod
    def _windows_with_title() -> list[int]:
        """Return all app windows that show the page."""
        return [
            window
            for window in windows_desktop.browser_windows()
            if _WINDOW_TITLE.fullmatch(windows_desktop.window_title(window).strip())
        ]

    def _search_window(self) -> None:
        """Look for the window that has appeared since the start.

        The title is the safest sign. If the page first asks for the sign-in,
        the title is different, so in the end a single new window counts too.
        """
        self._attempts += 1
        new_windows = windows_desktop.browser_windows() - self._windows_before
        matching = new_windows & set(self._windows_with_title())
        is_last_attempt = self._attempts >= _SEARCH_ATTEMPTS
        if matching:
            self._window = matching.pop()
        elif is_last_attempt and len(new_windows) == 1:
            self._window = new_windows.pop()
        if self._window or is_last_attempt:
            self._search_timer.stop()
