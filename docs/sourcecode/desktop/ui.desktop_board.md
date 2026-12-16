# `ui.desktop_board`

Manages all notes that are visible on the desktop.

## `class DesktopBoard`

Creates, updates and removes note windows according to a snapshot.

### `DesktopBoard.apply(self, snapshot: Snapshot) -> None`

Show exactly the notes of the snapshot.

### `DesktopBoard.clear(self) -> None`

Remove all notes, for example after the label has been changed.

### `DesktopBoard.show_hint(self, note: Note) -> NoteWindow`

Show a hint next to the notes and return its window.

### `DesktopBoard.hide_hint(self) -> None`

Remove the hint, if there is one.

### `DesktopBoard._all_windows(self) -> list[NoteWindow]`

Return the windows of all notes and of the hint.

### `DesktopBoard._find_place(self, size: QSize, ignored: NoteWindow | None=None) -> QRect`

Return a free place on the primary screen.

### `DesktopBoard.set_visible(self, visible: bool) -> None`

Show or hide all notes.

### `DesktopBoard._refresh(self) -> None`

Adjust the windows to the stored notes.

### `DesktopBoard._add_window(self, note_id: str, window: NoteWindow) -> None`

Connect, place and show a new window.

### `DesktopBoard._determine_place(self, note_id: str, window: NoteWindow) -> QRect`

Return the stored place, or a free one if it is not reachable.

### `DesktopBoard._restore_places(self) -> None`

Bring notes back that were on a screen that has been removed.

### `DesktopBoard._show(self, window: NoteWindow) -> None`

Apply the current visibility to one window.

### `DesktopBoard._remember(self, note_id: str) -> None`

Store the place that the user has chosen.

### `DesktopBoard._update_layer(self) -> None`

Follow the "Show desktop" function of Windows.
