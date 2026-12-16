"""Notes, checklists and snapshots.

All data arrives from outside the program. The ``from_dict`` functions
therefore validate strictly and raise :class:`InvalidNoteData` on any
unexpected type or size.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

MAX_NOTES = 200
MAX_ITEMS = 1000
MAX_TEXT_LENGTH = 50_000

_COLOR_PATTERN = re.compile(r"#[0-9a-f]{6}")


class InvalidNoteData(ValueError):
    """Raised if received or stored data does not have the expected form."""


def _read_text(data: dict[str, Any], key: str) -> str:
    """Return a text value of limited length."""
    value = data.get(key, "")
    if not isinstance(value, str) or len(value) > MAX_TEXT_LENGTH:
        raise InvalidNoteData(f"'{key}' must be a text of limited length")
    return value


def _read_list(data: dict[str, Any], key: str, limit: int) -> list[Any]:
    """Return a list value with a limited number of entries."""
    value = data.get(key, [])
    if not isinstance(value, list) or len(value) > limit:
        raise InvalidNoteData(f"'{key}' must be a list with at most {limit} entries")
    return value


def _require_dict(data: Any) -> dict[str, Any]:
    """Return ``data`` if it is a dictionary."""
    if not isinstance(data, dict):
        raise InvalidNoteData("an object was expected")
    return data


@dataclass(frozen=True)
class ChecklistItem:
    """One entry of a checklist."""

    text: str
    checked: bool = False

    @classmethod
    def from_dict(cls, data: Any) -> ChecklistItem:
        """Validate and convert external data."""
        data = _require_dict(data)
        checked = data.get("checked", False)
        if not isinstance(checked, bool):
            raise InvalidNoteData("'checked' must be true or false")
        return cls(_read_text(data, "text"), checked)

    def to_dict(self) -> dict[str, Any]:
        """Return a form that can be stored as JSON."""
        return {"text": self.text, "checked": self.checked}


@dataclass(frozen=True)
class Note:
    """The displayed content of one note."""

    title: str = ""
    text: str = ""
    items: tuple[ChecklistItem, ...] = ()
    color: str | None = None

    @classmethod
    def from_dict(cls, data: Any) -> Note:
        """Validate and convert external data."""
        data = _require_dict(data)
        color = data.get("color")
        if color is not None and not (
            isinstance(color, str) and _COLOR_PATTERN.fullmatch(color)
        ):
            raise InvalidNoteData("'color' must have the form #rrggbb")
        items = _read_list(data, "items", MAX_ITEMS)
        return cls(
            title=_read_text(data, "title"),
            text=_read_text(data, "text"),
            items=tuple(ChecklistItem.from_dict(item) for item in items),
            color=color,
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a form that can be stored as JSON."""
        return {
            "title": self.title,
            "text": self.text,
            "items": [item.to_dict() for item in self.items],
            "color": self.color,
        }

    def plain_text(self) -> str:
        """Return the whole content as text, for example to compare notes."""
        lines = [self.title, self.text, *(item.text for item in self.items)]
        return "\n".join(line for line in lines if line)


@dataclass(frozen=True)
class Snapshot:
    """The complete list of notes that carry a label at one point in time."""

    label: str
    notes: tuple[Note, ...]

    @classmethod
    def from_dict(cls, data: Any) -> Snapshot:
        """Validate and convert external data."""
        data = _require_dict(data)
        label = _read_text(data, "label")
        if not label.strip():
            raise InvalidNoteData("'label' must not be empty")
        notes = _read_list(data, "notes", MAX_NOTES)
        return cls(label, tuple(Note.from_dict(note) for note in notes))

    def to_dict(self) -> dict[str, Any]:
        """Return a form that can be stored as JSON."""
        return {"label": self.label, "notes": [note.to_dict() for note in self.notes]}


def is_same_label(first: str, second: str) -> bool:
    """Compare two label names without regard to case."""
    return first.strip().casefold() == second.strip().casefold()
