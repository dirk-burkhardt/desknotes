"""Lets a second start talk to the program that is already running.

The program offers a local channel that only the current user can access. A
second start asks the running program to open the notes page. The installer
uses the same channel to end the program before it replaces or removes files.
"""

from __future__ import annotations

from PySide6.QtCore import QObject, Signal
from PySide6.QtNetwork import QLocalServer, QLocalSocket

from desknotes.version import APP_ID

_OPEN = b"open"
_QUIT = b"quit"
_CONNECT_TIMEOUT_MS = 500
_WRITE_TIMEOUT_MS = 1000
_QUIT_TIMEOUT_MS = 10_000
_UNCONNECTED = QLocalSocket.LocalSocketState.UnconnectedState


class InstanceServer(QObject):
    """Receives the commands of further starts."""

    open_requested = Signal()
    quit_requested = Signal()

    def __init__(self, name: str = APP_ID) -> None:
        super().__init__()
        QLocalServer.removeServer(name)
        self._connections: list[QLocalSocket] = []
        self._server = QLocalServer(self)
        self._server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
        self._server.newConnection.connect(self._accept)
        self._server.listen(name)

    def _accept(self) -> None:
        """Wait for the commands of new connections and drop finished ones."""
        for connection in self._connections:
            if connection.state() == _UNCONNECTED:
                connection.deleteLater()
        self._connections = [c for c in self._connections if c.state() != _UNCONNECTED]
        while connection := self._server.nextPendingConnection():
            self._connections.append(connection)
            connection.readyRead.connect(self._execute_commands)
        self._execute_commands()

    def _execute_commands(self) -> None:
        """Announce all commands that have arrived.

        The connections stay open. After a request to quit, they end together
        with the program, which tells the other side that it has finished.
        """
        for connection in self._connections:
            command = connection.readAll().data()
            if command == _QUIT:
                self.quit_requested.emit()
            elif command == _OPEN:
                self.open_requested.emit()


def _send(command: bytes, name: str) -> QLocalSocket | None:
    """Send a command. Return None if the program is not running."""
    connection = QLocalSocket()
    connection.connectToServer(name)
    if not connection.waitForConnected(_CONNECT_TIMEOUT_MS):
        return None
    connection.write(command)
    connection.waitForBytesWritten(_WRITE_TIMEOUT_MS)
    return connection


def request_open(name: str = APP_ID) -> bool:
    """Ask the running program to open the page. Return False if there is none."""
    return _send(_OPEN, name) is not None


def request_quit(name: str = APP_ID) -> bool:
    """End the running program and wait for it.

    :return: whether no program is running any more
    """
    connection = _send(_QUIT, name)
    if connection is None:
        return True
    return connection.state() == _UNCONNECTED or connection.waitForDisconnected(_QUIT_TIMEOUT_MS)
