# `domain.problems`

Judges which states of the page the user should know about.

## `class Problem`

Reasons why no notes appear on the desktop.

## `find_problem(state: PageState, since: float, now: float, has_notes: bool=False) -> Problem | None`

Return the current problem, or None if everything is in order.

:param state: current state of the page
:param since: time at which the state began
:param now: current time
:param has_notes: whether notes are on the desktop. Another view is then
    normal use. Without notes it usually means that the labels differ.
