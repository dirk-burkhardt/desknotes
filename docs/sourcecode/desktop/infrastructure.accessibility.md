# `infrastructure.accessibility`

Reads the notes page through the accessibility interface of Windows.

UI Automation is the interface that screen readers use. Browsers offer the
displayed content there on request. The reader only looks at windows that it
is given, and within them only at the notes page.

## `class PageReading`

Address and content of the page. The sign-in page has no content.

## `color_from_windows(value: object) -> str | None`

Convert a Windows colour, which is ordered blue, green, red.

## `class AccessibilityReader`

Client of UI Automation.

An instance must be created and used in the same thread, which must not be
the thread of the user interface.

### `AccessibilityReader.read(self, window: int) -> PageReading | None`

Read the page in a window.

:return: None if the window shows neither the page nor the sign-in

### `AccessibilityReader._convert(self, element) -> Node`

Copy a cached element and its descendants.

### `AccessibilityReader._read_background(self, element) -> str | None`

Return the colour behind a text, if the browser provides it.
