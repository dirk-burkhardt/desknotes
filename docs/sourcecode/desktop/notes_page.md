# `notes_page`

Opens the notes page and knows its window.

## `class NotesPage`

Opens the page in a window of its own and finds this window again.

Browsers hand a new window over to a process that is already running, so
the started process does not lead to the window. Instead, the windows
before and after the start are compared.

### `NotesPage.current_window(self) -> int | None`

Return the window of the page, if it is open.

A window from an earlier run of the program is recognised by its
title. The method may be called from any thread.

### `NotesPage.open(self, label: str, preference: str, always_new: bool=False) -> None`

Show the page with the notes of a label.

:param always_new: open a new window even if there is one, because
    an existing window may show a different label
:raises browser.BrowserNotFound: if no supported browser is installed

### `NotesPage._windows_with_title() -> list[int]`

Return all app windows that show the page.

### `NotesPage._search_window(self) -> None`

Look for the window that has appeared since the start.

The title is the safest sign. If the page first asks for the sign-in,
the title is different, so in the end a single new window counts too.
