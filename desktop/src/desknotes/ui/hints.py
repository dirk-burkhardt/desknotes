"""Texts that explain to the user why no notes appear."""

from __future__ import annotations

from desknotes.domain.notes import Note
from desknotes.domain.problems import Problem
from desknotes.domain.sync_policy import PageState
from desknotes.i18n import tr


def status_text(state: PageState) -> str:
    """Return one line about the state of the page."""
    return tr(f"state.{state.name.lower()}")


def create_hint(problem: Problem, label: str) -> Note:
    """Return the hint that is shown on the desktop like a note."""
    key = f"hint.{problem.name.lower()}"
    headline = tr(f"{key}.title", label=label)
    explanation = tr(f"{key}.text", label=label)
    return Note(tr("hint.title"), f"{headline}\n\n{explanation}\n\n{tr('hint.close')}")
