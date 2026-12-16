# `domain.reconciler`

Recognises notes again after they have been edited.

The page shows no stable identifier for a note. Desktop notes nevertheless
have to keep their place when a text changes. This module therefore assigns
its own identifiers and passes them on to the most similar new note.

## `class PlacedNote`

A note together with the identifier of its place on the desktop.

## `_similarity(first: Note, second: Note) -> float`

Return how similar two notes are, from 0 (different) to 1 (equal).

## `reconcile(previous: Iterable[PlacedNote], current: Iterable[Note], create_id: Callable[[], str]=lambda : uuid.uuid4().hex) -> list[PlacedNote]`

Assign identifiers to the current notes.

The notes are matched in three steps, from certain to uncertain:

1. completely equal notes,
2. notes with the same title,
3. the most similar remaining pairs above ``SIMILARITY_THRESHOLD``.

Notes without a match receive a new identifier.

:param previous: notes that are currently on the desktop
:param current: notes of the new snapshot in display order
:param create_id: source of new identifiers
:return: the current notes in unchanged order
