"""Finds the notes in the tree of the page.

All knowledge about the structure of the page lives in this module, so a
change by Google can normally be followed in this one place.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import unquote

from desknotes.domain.notes import ChecklistItem, Note, is_same_label
from desknotes.domain.page_tree import ControlType, Node

PAGE_ADDRESS = "https://keep.google.com/"
SIGN_IN_ADDRESS = "https://accounts.google.com/"

_CARD = "IZ65Hb-n0tgWb"
_DISPLAYED_CARD = "RNfche"
"""Set for displayed cards, but not for the input area of new notes."""
_CONTENT = "IZ65Hb-s2gQvd"
TITLE_CLASS = "vIzZGf-r4nke-YPqjbf"
_LIST_ITEM = "rymPhb-ibnC6b-bVEB4e-sM5MNb"
_FOOTER = "IZ65Hb-jfdpUb"
"""Area with labels, reminders and the date below the content."""
_LABEL_CHIP = "XPtOyb-di8rgd-Bz112c"

_LABEL_VIEW = re.compile(r"#label/([^?&]+)")
_MORE_LABELS = re.compile(r"\+\s*\d+")


@dataclass(frozen=True)
class PageContent:
    """The result of reading the page once."""

    card_count: int
    is_recognised: bool
    """False if cards exist but their structure is unknown."""
    notes: tuple[Note, ...]
    """The notes that carry the label."""


def label_of_view(address: str) -> str | None:
    """Return the label of the open view, or None for any other view."""
    if not address.startswith(PAGE_ADDRESS):
        return None
    match = _LABEL_VIEW.search(address)
    return unquote(match.group(1)) if match else None


def find_cards(document: Node) -> list[Node]:
    """Return the displayed note cards."""
    return [node for node in document.walk() if {_CARD, _DISPLAYED_CARD} <= node.classes]


def _join_text(node: Node) -> str:
    """Return the text of an element that forms one line."""
    texts = (n.name for n in node.walk() if n.control_type == ControlType.TEXT)
    return "".join(texts).replace(" ", " ").strip()


def _has_label(card: Node, label: str) -> bool:
    """Return whether the card shows the label.

    The check protects private notes: right after a change of view, the page
    may still contain cards of the previous view. Cards with many labels
    show only some of them and a counter, which is accepted as well.
    """
    footer = card.find(_FOOTER)
    if footer is None:
        return False
    chips = [_join_text(node) for node in footer.walk() if _LABEL_CHIP in node.classes]
    texts = [node.name.strip() for node in footer.walk() if node.control_type == ControlType.TEXT]
    return any(is_same_label(chip, label) for chip in chips) or any(
        _MORE_LABELS.fullmatch(text) for text in texts
    )


def _read_items(content: Node) -> tuple[ChecklistItem, ...]:
    """Return the entries of a checklist."""
    items = []
    for row in content.walk():
        if _LIST_ITEM not in row.classes:
            continue
        checkbox = next((n for n in row.walk() if n.control_type == ControlType.CHECKBOX), None)
        text = _join_text(row)
        if checkbox and text:
            items.append(ChecklistItem(text, checkbox.is_checked))
    return tuple(items)


def _read_text(content: Node) -> str:
    """Return the text of a note without title, labels and controls.

    Each element directly below the content area is a paragraph. Formatted
    parts of a paragraph are separate texts within the same element.
    """
    lines = []
    for block in content.children:
        is_other_part = block.classes & {TITLE_CLASS, _FOOTER}
        is_control = block.control_type in (ControlType.BUTTON, ControlType.TOOLBAR)
        if is_other_part or is_control:
            continue
        if text := _join_text(block):
            lines.append(text)
    return "\n".join(lines)


def _read_card(card: Node) -> Note:
    """Return the note that a card displays."""
    title = card.find(TITLE_CLASS)
    content = card.find(_CONTENT)
    items = _read_items(content) if content else ()
    return Note(
        title=_join_text(title) if title else "",
        text=_read_text(content) if content and not items else "",
        items=items,
        color=title.background if title else None,
    )


def parse_page(document: Node, label: str) -> PageContent:
    """Read all notes that carry the label."""
    cards = find_cards(document)
    notes = (_read_card(card) for card in cards if _has_label(card, label))
    return PageContent(
        card_count=len(cards),
        is_recognised=any(card.find(_CONTENT) for card in cards),
        notes=tuple(note for note in notes if note.plain_text()),
    )
