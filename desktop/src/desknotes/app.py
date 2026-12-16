"""Assembles the program and connects its parts."""

from __future__ import annotations

import logging
import sys
import time
from collections.abc import Callable
from datetime import datetime
from logging.handlers import RotatingFileHandler

from PySide6.QtCore import QAbstractNativeEventFilter, QLocale, QObject, QPoint, QTimer
from PySide6.QtGui import QAction
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication, QDialog, QMenu, QMessageBox, QSystemTrayIcon

from desknotes.domain.notes import Snapshot, is_same_label
from desknotes.domain.problems import Problem, find_problem
from desknotes.domain.sync_policy import PageState
from desknotes.i18n import choose_language, set_language, tr
from desknotes.infrastructure import autostart, browser, storage, windows_desktop
from desknotes.infrastructure.accessibility import AccessibilityReader
from desknotes.notes_page import NotesPage
from desknotes.page_monitor import PageMonitor, PageReader
from desknotes.ui import hints, theme
from desknotes.ui.about_dialog import AboutDialog
from desknotes.ui.desktop_board import DesktopBoard
from desknotes.ui.settings_dialog import SettingsDialog
from desknotes.version import APP_ID, APP_TITLE, __version__

_SHORTCUT_ID = 1
_SHORTCUT_KEY = "N"
_CONNECT_TIMEOUT_MS = 500
_MAX_LOG_BYTES = 200_000
_PROBLEM_CHECK_INTERVAL_MS = 5000


class _ShortcutFilter(QAbstractNativeEventFilter):
    """Calls a function when the global shortcut is pressed."""

    def __init__(self, action) -> None:  # noqa: ANN001
        super().__init__()
        self._action = action

    def nativeEventFilter(self, event_type, message):  # noqa: N802, ANN001, ANN201
        if bytes(event_type).startswith(b"windows"):
            if windows_desktop.shortcut_from_message(int(message)) == _SHORTCUT_ID:
                QTimer.singleShot(0, self._action)
        return False, 0


class Application(QObject):
    """Connects settings, desktop notes, the tray icon and the notes page."""

    def __init__(self, create_reader: Callable[[], PageReader] = AccessibilityReader) -> None:
        super().__init__()
        self.settings = storage.Settings.load()
        apply_language(self.settings)
        self.page = NotesPage()
        self.board = DesktopBoard(storage.LayoutStore(), self.settings.notes_visible)
        self.board.open_requested.connect(self.open_page)
        self.board.menu_requested.connect(self._show_menu)
        self._dialog: SettingsDialog | None = None
        self._about_dialog: AboutDialog | None = None
        self._state = PageState.NOT_OPEN
        self._create_tray()
        self._start_monitor(create_reader)
        self._register_shortcut()
        if self.settings.open_on_start:
            QTimer.singleShot(0, self.open_page)

    def _create_tray(self) -> None:
        """Create the tray icon."""
        self._last_change: datetime | None = None
        self.menu = QMenu()
        self.tray = QSystemTrayIcon(theme.application_icon())
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self._on_tray_activated)
        self._update_texts()
        self.tray.show()

    def _update_texts(self) -> None:
        """Create the menu in the current language."""
        self.menu.clear()
        self._add_action(tr("menu.open_page"), self.open_page)
        visibility_action = self._add_action(tr("menu.show_notes"), self._set_notes_visible)
        visibility_action.setCheckable(True)
        visibility_action.setChecked(self.settings.notes_visible)
        self._add_action(tr("menu.settings"), self.show_settings)
        self.menu.addSeparator()
        self._change_action = self._add_action("", None)
        self._show_last_change()
        self.menu.addSeparator()
        self._add_action(tr("menu.about"), self.show_about)
        self.menu.addSeparator()
        self._add_action(tr("menu.quit"), QApplication.quit)
        self._show_state()

    def _show_last_change(self) -> None:
        """Show in the menu when the notes have last changed."""
        if self._last_change is None:
            self._change_action.setText(tr("menu.no_change"))
        else:
            time_text = self._last_change.strftime(tr("format.date_time"))
            self._change_action.setText(tr("menu.last_change", time=time_text))

    def _show_state(self) -> None:
        """Show the state of the page when the mouse rests on the tray icon."""
        self.tray.setToolTip(f"{APP_TITLE}\n{hints.status_text(self._state)}")

    def _add_action(self, text: str, handler) -> QAction:  # noqa: ANN001
        """Add a menu entry. Entries without a handler only inform."""
        action = self.menu.addAction(text)
        if handler is None:
            action.setEnabled(False)
        else:
            action.triggered.connect(handler)
        return action

    def _start_monitor(self, create_reader: Callable[[], PageReader]) -> None:
        """Read the notes page from now on."""
        self._problem: Problem | None = None
        self._state_since = time.monotonic()
        self._monitor = PageMonitor(self.settings.label, self.page.current_window, create_reader)
        self._monitor.snapshot_received.connect(self._show_snapshot)
        self._monitor.state_changed.connect(self._on_state_changed)
        self._monitor.start()
        self._problem_timer = QTimer(self, interval=_PROBLEM_CHECK_INTERVAL_MS)
        self._problem_timer.timeout.connect(self.check_problem)
        self._problem_timer.start()

    def shut_down(self) -> None:
        """Stop reading the page."""
        self._problem_timer.stop()
        self._monitor.stop()

    def _show_snapshot(self, snapshot: Snapshot) -> None:
        """Show new notes. A late snapshot of a previous label is ignored."""
        if is_same_label(snapshot.label, self.settings.label):
            self.board.apply(snapshot)
            self._last_change = datetime.now()
            self._show_last_change()

    def _on_state_changed(self, state: PageState) -> None:
        self._state = state
        self._state_since = time.monotonic()
        self._show_state()
        self.check_problem()

    def check_problem(self) -> None:
        """Show a hint for a new problem and remove it once it is solved.

        A hint that the user has closed returns only after the problem has
        changed, so it does not become a nuisance.
        """
        problem = find_problem(
            self._state, self._state_since, time.monotonic(), has_notes=bool(self.board.windows)
        )
        if problem is self._problem:
            return
        self._problem = problem
        self.board.hide_hint()
        if problem:
            hint = self.board.show_hint(hints.create_hint(problem, self.settings.label))
            hint.open_requested.connect(self.board.hide_hint)

    def _register_shortcut(self) -> None:
        """Register Ctrl+Alt+N. The program also works if it is taken."""
        if not windows_desktop.is_supported():
            return
        if windows_desktop.register_shortcut(_SHORTCUT_ID, _SHORTCUT_KEY):
            self._shortcut_filter = _ShortcutFilter(self.open_page)
            QApplication.instance().installNativeEventFilter(self._shortcut_filter)
            QApplication.instance().aboutToQuit.connect(
                lambda: windows_desktop.unregister_shortcut(_SHORTCUT_ID)
            )

    def open_page(self) -> None:
        """Show the page in which notes are edited."""
        self._open_page(always_new=False)

    def _open_page(self, always_new: bool) -> None:
        try:
            self.page.open(self.settings.label, self.settings.browser, always_new)
        except (browser.BrowserNotFound, OSError):
            QMessageBox.warning(
                None,
                APP_TITLE,
                tr("browser.missing"),
            )

    def show_settings(self) -> None:
        """Let the user edit the settings."""
        if self._dialog:
            self._dialog.activateWindow()
            return
        self._dialog = SettingsDialog(self.settings, autostart.is_enabled())
        accepted = self._dialog.exec() == QDialog.DialogCode.Accepted
        dialog, self._dialog = self._dialog, None
        if not accepted:
            return
        previous = self.settings
        self.settings = dialog.result_settings()
        self.settings.save()
        autostart.set_enabled(dialog.result_autostart())
        if previous.language != self.settings.language:
            self._change_language()
        if not is_same_label(previous.label, self.settings.label):
            self.board.clear()
            self.board.hide_hint()
            self._problem = None
            self._last_change = None
            self._show_last_change()
            self._monitor.set_label(self.settings.label)
            self._open_page(always_new=True)

    def _change_language(self) -> None:
        """Show all texts in the language of the settings."""
        apply_language(self.settings)
        self._update_texts()
        self.board.hide_hint()
        self._problem = None
        self.check_problem()

    def show_about(self) -> None:
        """Show information about the program."""
        if self._about_dialog:
            self._about_dialog.activateWindow()
            return
        self._about_dialog = AboutDialog()
        self._about_dialog.exec()
        self._about_dialog = None

    def _set_notes_visible(self, visible: bool) -> None:
        self.settings.notes_visible = visible
        self.settings.save()
        self.board.set_visible(visible)

    def _show_menu(self, position: QPoint) -> None:
        self.menu.popup(position)

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.open_page()


def apply_language(settings: storage.Settings) -> None:
    """Use the language of the settings, or else that of the system."""
    set_language(choose_language(settings.language, QLocale.system().uiLanguages()))


def _notify_running_instance() -> bool:
    """Ask a running instance to open the page. Return False if there is none."""
    socket = QLocalSocket()
    socket.connectToServer(APP_ID)
    return socket.waitForConnected(_CONNECT_TIMEOUT_MS)


def _start_log() -> None:
    """Write warnings to a small file, as the program has no console."""
    handler = RotatingFileHandler(
        storage.data_directory() / "desknotes.log",
        maxBytes=_MAX_LOG_BYTES,
        backupCount=1,
        encoding="utf-8",
    )
    log_format = "%(asctime)s %(levelname)s %(name)s %(message)s"
    logging.basicConfig(level=logging.WARNING, handlers=[handler], format=log_format)


def run() -> int:
    """Start the program and return its exit code."""
    qt_application = QApplication(sys.argv[:1])
    qt_application.setApplicationName(APP_ID)
    # No display name is set, because Qt would append it to every window title.
    qt_application.setApplicationVersion(__version__)
    qt_application.setQuitOnLastWindowClosed(False)
    qt_application.setFont(theme.application_font())
    qt_application.setWindowIcon(theme.application_icon())

    if _notify_running_instance():
        return 0
    _start_log()
    QLocalServer.removeServer(APP_ID)
    server = QLocalServer()
    server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
    server.listen(APP_ID)

    application = Application()
    server.newConnection.connect(application.open_page)
    qt_application.aboutToQuit.connect(application.shut_down)
    return qt_application.exec()
