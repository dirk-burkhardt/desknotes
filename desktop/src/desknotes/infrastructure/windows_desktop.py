"""Window order, window lookup and the global shortcut on Windows.

This is the only module with calls of the Windows interface. On other systems
:func:`is_supported` returns False and the program works without it.
"""

from __future__ import annotations

import ctypes
import sys
from collections.abc import Iterable

HWND_BOTTOM = 1
HWND_TOPMOST = -1
HWND_NOTOPMOST = -2

SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOACTIVATE = 0x0010
_ORDER_ONLY = SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE

GW_HWNDNEXT = 2
SW_RESTORE = 9

MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312

BROWSER_WINDOW_CLASS = "Chrome_WidgetWin_1"
_MAX_TITLE_LENGTH = 512

_user32 = None


def is_supported() -> bool:
    """Return whether the Windows interface is available."""
    return sys.platform == "win32"


def _api():
    """Return user32 with declared types, which 64 bit handles require."""
    global _user32
    if _user32 is None:
        from ctypes import wintypes

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        handle, text = wintypes.HWND, wintypes.LPCWSTR
        signatures = {
            "SetWindowPos": (wintypes.BOOL, [handle, handle, *[ctypes.c_int] * 4, wintypes.UINT]),
            "FindWindowExW": (handle, [handle, handle, text, text]),
            "GetTopWindow": (handle, [handle]),
            "GetWindow": (handle, [handle, wintypes.UINT]),
            "GetWindowTextW": (ctypes.c_int, [handle, wintypes.LPWSTR, ctypes.c_int]),
            "IsWindow": (wintypes.BOOL, [handle]),
            "IsWindowVisible": (wintypes.BOOL, [handle]),
            "IsIconic": (wintypes.BOOL, [handle]),
            "ShowWindow": (wintypes.BOOL, [handle, ctypes.c_int]),
            "SetForegroundWindow": (wintypes.BOOL, [handle]),
            "RegisterHotKey": (
                wintypes.BOOL,
                [handle, ctypes.c_int, wintypes.UINT, wintypes.UINT],
            ),
            "UnregisterHotKey": (wintypes.BOOL, [handle, ctypes.c_int]),
        }
        for name, (result, arguments) in signatures.items():
            function = getattr(user32, name)
            function.restype = result
            function.argtypes = arguments
        _user32 = user32
    return _user32


def _top_level_windows(class_name: str) -> list[int]:
    """Return all top level windows of a window class."""
    windows: list[int] = []
    window = None
    while window := _api().FindWindowExW(None, window, class_name, None):
        windows.append(window)
    return windows


def _find_shell_window() -> int | None:
    """Return the window that carries the desktop icons."""
    for class_name in ("Progman", "WorkerW"):
        for window in _top_level_windows(class_name):
            if _api().FindWindowExW(window, None, "SHELLDLL_DefView", None):
                return window
    return None


def first_in_order(order: Iterable[int], *candidates: int) -> int | None:
    """Return the candidate that comes first in a list of window handles."""
    wanted = set(candidates)
    return next((window for window in order if window in wanted), None)


def _windows_from_top() -> Iterable[int]:
    """Yield all top level windows from front to back."""
    window = _api().GetTopWindow(None)
    while window:
        yield window
        window = _api().GetWindow(window, GW_HWNDNEXT)


class DesktopLayer:
    """Keeps desktop notes behind all windows but in front of the wallpaper.

    "Show desktop" (Win+D) lifts the desktop itself above all windows and
    would cover the notes. To detect this, an invisible reference window is
    placed at the bottom. As soon as the desktop is in front of it, the notes
    are lifted as well, and they return to the bottom afterwards.
    """

    def __init__(self, reference_window: int) -> None:
        self._reference = reference_window
        self._is_lifted = False
        self._place(reference_window, HWND_BOTTOM)

    @staticmethod
    def _place(window: int, position: int) -> None:
        _api().SetWindowPos(window, position, 0, 0, 0, 0, _ORDER_ONLY)

    def _is_desktop_shown(self) -> bool:
        shell = _find_shell_window()
        if not shell:
            return False
        return first_in_order(_windows_from_top(), shell, self._reference) == shell

    def apply(self, window: int) -> None:
        """Bring one note into the current layer, for example a new one."""
        if self._is_lifted:
            self._place(window, HWND_TOPMOST)
        else:
            self._place(window, HWND_NOTOPMOST)
            self._place(window, HWND_BOTTOM)

    def update(self, windows: Iterable[int]) -> None:
        """Check the state of the desktop and move the notes if it changed."""
        is_shown = self._is_desktop_shown()
        if is_shown != self._is_lifted:
            self._is_lifted = is_shown
            for window in windows:
                self.apply(window)


def browser_windows() -> set[int]:
    """Return all visible windows of Chromium based browsers."""
    return {
        window
        for window in _top_level_windows(BROWSER_WINDOW_CLASS)
        if _api().IsWindowVisible(window)
    }


def window_title(window: int) -> str:
    """Return the title of a window."""
    title = ctypes.create_unicode_buffer(_MAX_TITLE_LENGTH)
    _api().GetWindowTextW(window, title, _MAX_TITLE_LENGTH)
    return title.value


def is_open(window: int) -> bool:
    """Return whether a window still exists and is not hidden."""
    return bool(_api().IsWindow(window) and _api().IsWindowVisible(window))


def activate_window(window: int) -> bool:
    """Bring a window to the front. Return False if it no longer exists."""
    api = _api()
    if not is_open(window):
        return False
    if api.IsIconic(window):
        api.ShowWindow(window, SW_RESTORE)
    api.SetForegroundWindow(window)
    return True


def register_shortcut(identifier: int, key: str) -> bool:
    """Register Ctrl+Alt+key system-wide. Return False if it is taken."""
    modifiers = MOD_CONTROL | MOD_ALT | MOD_NOREPEAT
    return bool(_api().RegisterHotKey(None, identifier, modifiers, ord(key)))


def unregister_shortcut(identifier: int) -> None:
    """Release the shortcut."""
    _api().UnregisterHotKey(None, identifier)


def shortcut_from_message(address: int) -> int | None:
    """Return the shortcut identifier of a native message, if it is one."""
    from ctypes import wintypes

    message = wintypes.MSG.from_address(address)
    return int(message.wParam) if message.message == WM_HOTKEY else None
