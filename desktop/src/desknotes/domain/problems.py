"""Judges which states of the page the user should know about."""

from __future__ import annotations

from enum import Enum, auto

from desknotes.domain.sync_policy import PageState


class Problem(Enum):
    """Reasons why no notes appear on the desktop."""

    SIGN_IN = auto()
    NOT_READABLE = auto()
    OTHER_VIEW = auto()
    NO_NOTES = auto()
    PAGE_UNRECOGNISED = auto()


_LIMITS = {
    PageState.SIGN_IN: (Problem.SIGN_IN, 10),
    PageState.LOADING: (Problem.NOT_READABLE, 60),
    PageState.OTHER_VIEW: (Problem.OTHER_VIEW, 15),
    PageState.NO_NOTES: (Problem.NO_NOTES, 15),
    PageState.UNRECOGNISED: (Problem.PAGE_UNRECOGNISED, 15),
}
"""Problem of a state and the seconds it may last before it counts as one."""


def find_problem(
    state: PageState, since: float, now: float, has_notes: bool = False
) -> Problem | None:
    """Return the current problem, or None if everything is in order.

    :param state: current state of the page
    :param since: time at which the state began
    :param now: current time
    :param has_notes: whether notes are on the desktop. Another view is then
        normal use. Without notes it usually means that the labels differ.
    """
    if state not in _LIMITS or (state is PageState.OTHER_VIEW and has_notes):
        return None
    problem, limit = _LIMITS[state]
    return problem if now - since >= limit else None
