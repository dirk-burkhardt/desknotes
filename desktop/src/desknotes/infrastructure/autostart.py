"""Starts the program together with Windows, for the current user only."""

from __future__ import annotations

import sys

from desknotes.infrastructure.interpreter import windowless_python
from desknotes.version import APP_ID

_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def is_enabled() -> bool:
    """Return whether the program starts with Windows."""
    if sys.platform != "win32":
        return False
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _RUN_KEY) as key:
            winreg.QueryValueEx(key, APP_ID)
        return True
    except FileNotFoundError:
        return False


def set_enabled(enabled: bool) -> None:
    """Switch the automatic start on or off."""
    if sys.platform != "win32":
        return
    import winreg

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, _RUN_KEY) as key:
        if enabled:
            command = f'"{windowless_python()}" -m desknotes'
            winreg.SetValueEx(key, APP_ID, 0, winreg.REG_SZ, command)
        else:
            try:
                winreg.DeleteValue(key, APP_ID)
            except FileNotFoundError:
                pass
