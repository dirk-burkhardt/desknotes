# `ui.note_window`

A single note on the desktop.

## `class _Checkbox`

Displays the state of a checklist item. It cannot be clicked.

## `class _ResizeGrip`

Corner that changes the size of the note.

The grip of Qt activates the window, which desktop notes must not do.

## `class NoteWindow`

Frameless window that shows a note and stays on the desktop.

The whole surface moves the window. A double click requests the original
note, because the content is edited only on the page itself.

### `NoteWindow.set_note(self, note: Note) -> None`

Replace the displayed content.

### `NoteWindow._build_content(self, note: Note, ink: QColor, muted: QColor) -> QWidget`

Create the widgets for title, text and checklist.

### `NoteWindow._create_label(text: str) -> QLabel`

Create a label that never interprets the text as markup.

### `NoteWindow._create_item(self, item: ChecklistItem, ink: QColor, muted: QColor) -> QHBoxLayout`

Create one line of a checklist.

### `NoteWindow.preferred_size(self) -> QSize`

Return a size that shows the whole note if it is not too long.

### `NoteWindow.place(self, geometry: QRect) -> None`

Set position and size without reporting a change by the user.

### `NoteWindow.eventFilter(self, watched: QObject, event: QEvent) -> bool`

Treat mouse actions on the content like those on the window.
