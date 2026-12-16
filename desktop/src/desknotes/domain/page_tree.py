"""The notes page as the Windows accessibility interface describes it."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import IntEnum

_MAX_DEPTH = 40
_MAX_LINES = 1000


class ControlType(IntEnum):
    """Control types of UI Automation that matter for notes."""

    BUTTON = 50000
    CHECKBOX = 50002
    TEXT = 50020
    TOOLBAR = 50021
    DOCUMENT = 50030


@dataclass
class Node:
    """One element of the page."""

    control_type: int
    name: str = ""
    classes: frozenset[str] = frozenset()
    is_checked: bool = False
    background: str | None = None
    children: list[Node] = field(default_factory=list)

    def walk(self) -> Iterator[Node]:
        """Yield the element and all its descendants in reading order."""
        yield self
        for child in self.children:
            yield from child.walk()

    def find(self, class_name: str) -> Node | None:
        """Return the first element with a class."""
        return next((node for node in self.walk() if class_name in node.classes), None)


def describe_structure(starts: list[Node]) -> str:
    """Describe elements without any content, for troubleshooting.

    The result contains control types, class names, colours and the length of
    texts, but never a text itself.
    """
    lines: list[str] = []

    def visit(node: Node, depth: int) -> None:
        if depth > _MAX_DEPTH or len(lines) >= _MAX_LINES:
            return
        parts = [str(int(node.control_type)), *(f".{name}" for name in sorted(node.classes))]
        if node.control_type == ControlType.CHECKBOX:
            parts.append(f"[checked={node.is_checked}]")
        if node.background:
            parts.append(f"[background={node.background}]")
        if node.name:
            parts.append(f"(text: {len(node.name)})")
        lines.append("  " * depth + " ".join(parts))
        for child in node.children:
            visit(child, depth + 1)

    for start in starts:
        visit(start, 0)
    return "\n".join(lines)
