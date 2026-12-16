"""Decides when the notes of the page are shown on the desktop."""

from __future__ import annotations

from enum import Enum, auto

from desknotes.domain.notes import Note, Snapshot, is_same_label
from desknotes.domain.page_parser import PageContent

EMPTY_CONFIRMATION_SECONDS = 6
"""Time an empty view must persist before all notes are removed."""


class PageState(Enum):
    """What is currently known about the notes page."""

    NOT_OPEN = auto()
    LOADING = auto()
    SIGN_IN = auto()
    OTHER_VIEW = auto()
    NO_NOTES = auto()
    UNRECOGNISED = auto()
    SYNCED = auto()


class SyncPolicy:
    """Turns a sequence of readings into reliable snapshots.

    Pages build up step by step, so a single reading proves little. Notes are
    accepted once two readings in a row agree. An empty view is accepted only
    if notes were readable before and it stays empty for some seconds.
    """

    def __init__(self, label: str) -> None:
        self._label = label
        self._candidate: tuple[Note, ...] | None = None
        self._accepted: tuple[Note, ...] | None = None
        self._has_seen_notes = False
        self._empty_since: float | None = None
        self.state = PageState.NOT_OPEN

    def interrupt(self, state: PageState) -> None:
        """Note that the page cannot be read, for example while it loads."""
        self.state = state
        self._candidate = None
        self._has_seen_notes = False
        self._empty_since = None

    def observe(self, view: str | None, content: PageContent, now: float) -> Snapshot | None:
        """Evaluate one reading.

        :param view: label of the open view, or None for any other view
        :param content: notes of the page that carry the label
        :param now: time of the reading in seconds
        :return: a snapshot if the notes on the desktop have to change
        """
        if view is None or not is_same_label(view, self._label):
            self.state = PageState.OTHER_VIEW
            self._candidate = None
            self._empty_since = None
            return None
        if content.card_count and not content.is_recognised:
            self.state = PageState.UNRECOGNISED
            return None
        if not content.notes:
            return self._observe_empty_view(now)

        self._empty_since = None
        is_confirmed = content.notes == self._candidate
        self._candidate = content.notes
        if not is_confirmed:
            return None
        self._has_seen_notes = True
        return self._accept(content.notes)

    def _observe_empty_view(self, now: float) -> Snapshot | None:
        """Accept an empty view only after it has been confirmed."""
        self._candidate = None
        if not self._has_seen_notes:
            self.state = PageState.NO_NOTES
            return None
        if self._empty_since is None:
            self._empty_since = now
        if now - self._empty_since < EMPTY_CONFIRMATION_SECONDS:
            return None
        return self._accept(())

    def _accept(self, notes: tuple[Note, ...]) -> Snapshot | None:
        """Return a snapshot if the notes differ from the last one."""
        self.state = PageState.SYNCED
        if notes == self._accepted:
            return None
        self._accepted = notes
        return Snapshot(self._label, notes)
