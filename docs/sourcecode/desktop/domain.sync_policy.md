# `domain.sync_policy`

Decides when the notes of the page are shown on the desktop.

## `class PageState`

What is currently known about the notes page.

## `class SyncPolicy`

Turns a sequence of readings into reliable snapshots.

Pages build up step by step, so a single reading proves little. Notes are
accepted once two readings in a row agree. An empty view is accepted only
if notes were readable before and it stays empty for some seconds.

### `SyncPolicy.interrupt(self, state: PageState) -> None`

Note that the page cannot be read, for example while it loads.

### `SyncPolicy.observe(self, view: str | None, content: PageContent, now: float) -> Snapshot | None`

Evaluate one reading.

:param view: label of the open view, or None for any other view
:param content: notes of the page that carry the label
:param now: time of the reading in seconds
:return: a snapshot if the notes on the desktop have to change

### `SyncPolicy._observe_empty_view(self, now: float) -> Snapshot | None`

Accept an empty view only after it has been confirmed.

### `SyncPolicy._accept(self, notes: tuple[Note, ...]) -> Snapshot | None`

Return a snapshot if the notes differ from the last one.
