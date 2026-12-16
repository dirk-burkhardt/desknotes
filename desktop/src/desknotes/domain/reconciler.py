"""Recognises notes again after they have been edited.

The page shows no stable identifier for a note. Desktop notes nevertheless
have to keep their place when a text changes. This module therefore assigns
its own identifiers and passes them on to the most similar new note.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from difflib import SequenceMatcher

from desknotes.domain.notes import Note

SIMILARITY_THRESHOLD = 0.6
_COMPARED_LENGTH = 2000


@dataclass(frozen=True)
class PlacedNote:
    """A note together with the identifier of its place on the desktop."""

    id: str
    note: Note


def _similarity(first: Note, second: Note) -> float:
    """Return how similar two notes are, from 0 (different) to 1 (equal)."""
    return SequenceMatcher(
        None,
        first.plain_text()[:_COMPARED_LENGTH],
        second.plain_text()[:_COMPARED_LENGTH],
        autojunk=False,
    ).ratio()


def reconcile(
    previous: Iterable[PlacedNote],
    current: Iterable[Note],
    create_id: Callable[[], str] = lambda: uuid.uuid4().hex,
) -> list[PlacedNote]:
    """Assign identifiers to the current notes.

    The notes are matched in three steps, from certain to uncertain:

    1. completely equal notes,
    2. notes with the same title,
    3. the most similar remaining pairs above ``SIMILARITY_THRESHOLD``.

    Notes without a match receive a new identifier.

    :param previous: notes that are currently on the desktop
    :param current: notes of the new snapshot in display order
    :param create_id: source of new identifiers
    :return: the current notes in unchanged order
    """
    notes = list(current)
    open_places = {placed.id: placed.note for placed in previous}
    assigned: dict[int, str] = {}

    def match(is_match: Callable[[Note, Note], bool]) -> None:
        for index, note in enumerate(notes):
            if index in assigned:
                continue
            for place_id, old_note in open_places.items():
                if is_match(old_note, note):
                    assigned[index] = place_id
                    del open_places[place_id]
                    break

    match(lambda old, new: old == new)
    match(lambda old, new: bool(new.title) and old.title == new.title)

    candidates = [
        (_similarity(old_note, note), index, place_id)
        for index, note in enumerate(notes)
        if index not in assigned
        for place_id, old_note in open_places.items()
    ]
    for score, index, place_id in sorted(candidates, key=lambda entry: -entry[0]):
        if score < SIMILARITY_THRESHOLD:
            break
        if index not in assigned and place_id in open_places:
            assigned[index] = place_id
            del open_places[place_id]

    return [PlacedNote(assigned.get(i) or create_id(), note) for i, note in enumerate(notes)]
