# `domain.notes`

Notes, checklists and snapshots.

All data arrives from outside the program. The ``from_dict`` functions
therefore validate strictly and raise :class:`InvalidNoteData` on any
unexpected type or size.

## `class InvalidNoteData`

Raised if received or stored data does not have the expected form.

## `_read_text(data: dict[str, Any], key: str) -> str`

Return a text value of limited length.

## `_read_list(data: dict[str, Any], key: str, limit: int) -> list[Any]`

Return a list value with a limited number of entries.

## `_require_dict(data: Any) -> dict[str, Any]`

Return ``data`` if it is a dictionary.

## `class ChecklistItem`

One entry of a checklist.

### `ChecklistItem.from_dict(cls, data: Any) -> ChecklistItem`

Validate and convert external data.

### `ChecklistItem.to_dict(self) -> dict[str, Any]`

Return a form that can be stored as JSON.

## `class Note`

The displayed content of one note.

### `Note.from_dict(cls, data: Any) -> Note`

Validate and convert external data.

### `Note.to_dict(self) -> dict[str, Any]`

Return a form that can be stored as JSON.

### `Note.plain_text(self) -> str`

Return the whole content as text, for example to compare notes.

## `class Snapshot`

The complete list of notes that carry a label at one point in time.

### `Snapshot.from_dict(cls, data: Any) -> Snapshot`

Validate and convert external data.

### `Snapshot.to_dict(self) -> dict[str, Any]`

Return a form that can be stored as JSON.

## `is_same_label(first: str, second: str) -> bool`

Compare two label names without regard to case.
