# `page_monitor`

Reads the notes page regularly in the background.

## `class PageReader`

The part of the accessibility reader that the monitor needs.

### `PageReader.read(self, window: int) -> PageReading | None`

Read the page in a window.

## `class PageMonitor`

Thread that delivers the notes and the state of the page.

### `PageMonitor.__init__(self, label: str, find_window: Callable[[], int | None], create_reader: Callable[[], PageReader]=AccessibilityReader) -> None`

Prepare the monitor.

:param label: label of the notes to deliver
:param find_window: returns the window of the page, if it is open.
    It is called in the thread of the monitor.
:param create_reader: creates the reader within the thread

### `PageMonitor.set_label(self, label: str) -> None`

Deliver the notes of a different label from now on.

### `PageMonitor.stop(self) -> None`

End the thread and wait for it.

### `PageMonitor.run(self) -> None`

Read the page until the monitor is stopped.

### `PageMonitor._read_once(self, reader: PageReader, policy: SyncPolicy, label: str) -> Snapshot | None`

Read the page and return a snapshot if the notes have changed.

### `PageMonitor._store_structure(self, reading: PageReading) -> None`

Keep a content-free description of the cards for troubleshooting.

### `PageMonitor._report(self, state: PageState) -> None`

Announce a state once.
