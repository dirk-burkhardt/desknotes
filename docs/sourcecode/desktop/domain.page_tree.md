# `domain.page_tree`

The notes page as the Windows accessibility interface describes it.

## `class ControlType`

Control types of UI Automation that matter for notes.

## `class Node`

One element of the page.

### `Node.walk(self) -> Iterator[Node]`

Yield the element and all its descendants in reading order.

### `Node.find(self, class_name: str) -> Node | None`

Return the first element with a class.

## `describe_structure(starts: list[Node]) -> str`

Describe elements without any content, for troubleshooting.

The result contains control types, class names, colours and the length of
texts, but never a text itself.
