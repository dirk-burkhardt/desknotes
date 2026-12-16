# `infrastructure.windows_desktop`

Window order, window lookup and the global shortcut on Windows.

This is the only module with calls of the Windows interface. On other systems
:func:`is_supported` returns False and the program works without it.

## `is_supported() -> bool`

Return whether the Windows interface is available.

## `_api()`

Return user32 with declared types, which 64 bit handles require.

## `_top_level_windows(class_name: str) -> list[int]`

Return all top level windows of a window class.

## `_find_shell_window() -> int | None`

Return the window that carries the desktop icons.

## `first_in_order(order: Iterable[int], *candidates: int) -> int | None`

Return the candidate that comes first in a list of window handles.

## `_windows_from_top() -> Iterable[int]`

Yield all top level windows from front to back.

## `class DesktopLayer`

Keeps desktop notes behind all windows but in front of the wallpaper.

"Show desktop" (Win+D) lifts the desktop itself above all windows and
would cover the notes. To detect this, an invisible reference window is
placed at the bottom. As soon as the desktop is in front of it, the notes
are lifted as well, and they return to the bottom afterwards.

### `DesktopLayer.apply(self, window: int) -> None`

Bring one note into the current layer, for example a new one.

### `DesktopLayer.update(self, windows: Iterable[int]) -> None`

Check the state of the desktop and move the notes if it changed.

## `browser_windows() -> set[int]`

Return all visible windows of Chromium based browsers.

## `window_title(window: int) -> str`

Return the title of a window.

## `is_open(window: int) -> bool`

Return whether a window still exists and is not hidden.

## `activate_window(window: int) -> bool`

Bring a window to the front. Return False if it no longer exists.

## `register_shortcut(identifier: int, key: str) -> bool`

Register Ctrl+Alt+key system-wide. Return False if it is taken.

## `unregister_shortcut(identifier: int) -> None`

Release the shortcut.

## `shortcut_from_message(address: int) -> int | None`

Return the shortcut identifier of a native message, if it is one.
