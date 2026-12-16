"""Opens the notes page in a window of its own.

The page runs in the installed browser with the user's normal profile. The
program neither embeds the page nor takes part in the sign-in.
"""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from urllib.parse import quote

PAGE_URL = "https://keep.google.com/"

_EXECUTABLES = {
    "edge": ("msedge.exe", r"Microsoft\Edge\Application\msedge.exe"),
    "chrome": ("chrome.exe", r"Google\Chrome\Application\chrome.exe"),
}
_AUTOMATIC_ORDER = ("edge", "chrome")

_DEFAULT_BROWSER_KEY = (
    r"Software\Microsoft\Windows\Shell\Associations\UrlAssociations\https\UserChoice"
)
_PROGRAM_ID_PREFIXES = {"MSEdge": "edge", "Chrome": "chrome"}


class BrowserNotFound(Exception):
    """Raised if no supported browser is installed."""


def label_url(label: str) -> str:
    """Return the address of the view that lists all notes with a label."""
    return f"{PAGE_URL}#label/{quote(label, safe='')}"


def _registered_path(executable: str) -> Path | None:
    """Look up an installed program in the Windows registry."""
    if sys.platform != "win32":
        return None
    import winreg

    key_name = rf"Software\Microsoft\Windows\CurrentVersion\App Paths\{executable}"
    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(root, key_name) as key:
                path = Path(winreg.QueryValueEx(key, "")[0].strip('"'))
        except OSError:
            continue
        if path.is_file():
            return path
    return None


def _locate(browser: str) -> Path | None:
    """Return the executable of one browser, or None if it is not installed."""
    executable, relative_path = _EXECUTABLES[browser]
    registered = _registered_path(executable)
    if registered:
        return registered
    for variable in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        base = os.environ.get(variable)
        if base and (path := Path(base) / relative_path).is_file():
            return path
    return None


def browser_of_program_id(program_id: str) -> str | None:
    """Return the supported browser that belongs to a Windows program id."""
    for prefix, browser in _PROGRAM_ID_PREFIXES.items():
        if program_id.startswith(prefix):
            return browser
    return None


def _default_browser() -> str | None:
    """Return the default browser of the user if it is a supported one."""
    if sys.platform != "win32":
        return None
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _DEFAULT_BROWSER_KEY) as key:
            return browser_of_program_id(str(winreg.QueryValueEx(key, "ProgId")[0]))
    except OSError:
        return None


def find_browser(
    preference: str,
    locate: Callable[[str], Path | None] = _locate,
    default_browser: Callable[[], str | None] = _default_browser,
) -> Path:
    """Return the executable of the browser to use.

    Without a preference, the default browser of the user comes first,
    because the user is most likely signed in to Google there.
    """
    if preference in _EXECUTABLES:
        order = [preference]
    else:
        order = sorted(_AUTOMATIC_ORDER, key=lambda browser: browser != default_browser())
    for browser in order:
        if path := locate(browser):
            return path
    raise BrowserNotFound(preference)


def open_label(label: str, preference: str) -> None:
    """Open the label view in an app window without tabs and address bar."""
    subprocess.Popen([str(find_browser(preference)), f"--app={label_url(label)}"])
