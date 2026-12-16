# `ui.placement`

Finds free places for notes on the available screens.

## `is_reachable(geometry: QRect, screens: Sequence[QRect]) -> bool`

Return whether enough of a note is visible to grab it with the mouse.

## `find_free_place(size: QSize, screen: QRect, occupied: Sequence[QRect]) -> QRect`

Return the first free place in columns from the upper right corner.

Windows arranges desktop icons from the left, so the right side is
usually free. If the screen is full, the upper right corner is used.

:param size: size of the new note
:param screen: usable area of the screen
:param occupied: areas of the existing notes
