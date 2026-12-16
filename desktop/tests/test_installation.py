"""Tests of the parts that the installed program and its installer need."""

import subprocess
import sys
import time
import uuid

import pytest

from desknotes.infrastructure import autostart, interpreter
from desknotes.running_instance import InstanceServer


def test_start_command_of_the_installed_program(monkeypatch):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", r"C:\Users\A B\DeskNotes\DeskNotes.exe")
    assert interpreter.start_command() == r'"C:\Users\A B\DeskNotes\DeskNotes.exe"'


def test_start_command_of_the_python_environment():
    assert interpreter.start_command().endswith('" -m desknotes')


@pytest.mark.skipif(sys.platform != "win32", reason="requires Windows")
def test_automatic_start_is_switched(monkeypatch):
    monkeypatch.setattr(autostart, "APP_ID", f"DeskNotesTest{uuid.uuid4().hex}")
    assert not autostart.is_enabled()
    autostart.set_enabled(True)
    assert autostart.is_enabled()
    autostart.set_enabled(False)
    assert not autostart.is_enabled()


@pytest.mark.parametrize("command", ["open", "quit"])
def test_running_program_receives_commands(qt_application, command):
    name = f"DeskNotesTest{uuid.uuid4().hex}"
    server = InstanceServer(name)
    received = []
    server.open_requested.connect(lambda: received.append("open"))
    server.quit_requested.connect(lambda: received.append("quit"))
    code = f"from desknotes.running_instance import *; assert request_{command}({name!r})"
    with subprocess.Popen([sys.executable, "-c", code]) as client:
        deadline = time.monotonic() + 20
        while not received and time.monotonic() < deadline:
            qt_application.processEvents()
        del server  # The end of the program also ends a waiting client.
        assert client.wait(20) == 0
    assert received == [command]


def test_quitting_succeeds_if_nothing_is_running(qt_application):
    from desknotes.running_instance import request_open, request_quit

    name = f"DeskNotesTest{uuid.uuid4().hex}"
    assert request_quit(name)
    assert not request_open(name)
