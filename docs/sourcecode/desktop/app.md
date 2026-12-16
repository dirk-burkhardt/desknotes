# `app`

Assembles the program and connects its parts.

## `class _ShortcutFilter`

Calls a function when the global shortcut is pressed.

## `class Application`

Connects settings, desktop notes, the tray icon and the notes page.

### `Application._create_tray(self) -> None`

Create the tray icon.

### `Application._update_texts(self) -> None`

Create the menu in the current language.

### `Application._show_last_change(self) -> None`

Show in the menu when the notes have last changed.

### `Application._show_state(self) -> None`

Show the state of the page when the mouse rests on the tray icon.

### `Application._add_action(self, text: str, handler) -> QAction`

Add a menu entry. Entries without a handler only inform.

### `Application._start_monitor(self, create_reader: Callable[[], PageReader]) -> None`

Read the notes page from now on.

### `Application.shut_down(self) -> None`

Stop reading the page.

### `Application._show_snapshot(self, snapshot: Snapshot) -> None`

Show new notes. A late snapshot of a previous label is ignored.

### `Application.check_problem(self) -> None`

Show a hint for a new problem and remove it once it is solved.

A hint that the user has closed returns only after the problem has
changed, so it does not become a nuisance.

### `Application._register_shortcut(self) -> None`

Register Ctrl+Alt+N. The program also works if it is taken.

### `Application.open_page(self) -> None`

Show the page in which notes are edited.

### `Application.show_settings(self) -> None`

Let the user edit the settings.

### `Application._change_language(self) -> None`

Show all texts in the language of the settings.

### `Application.show_about(self) -> None`

Show information about the program.

## `apply_language(settings: storage.Settings) -> None`

Use the language of the settings, or else that of the system.

## `_notify_running_instance() -> bool`

Ask a running instance to open the page. Return False if there is none.

## `_start_log() -> None`

Write warnings to a small file, as the program has no console.

## `run() -> int`

Start the program and return its exit code.
