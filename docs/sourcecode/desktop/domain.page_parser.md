# `domain.page_parser`

Finds the notes in the tree of the page.

All knowledge about the structure of the page lives in this module, so a
change by Google can normally be followed in this one place.

## `class PageContent`

The result of reading the page once.

## `label_of_view(address: str) -> str | None`

Return the label of the open view, or None for any other view.

## `find_cards(document: Node) -> list[Node]`

Return the displayed note cards.

## `_join_text(node: Node) -> str`

Return the text of an element that forms one line.

## `_has_label(card: Node, label: str) -> bool`

Return whether the card shows the label.

The check protects private notes: right after a change of view, the page
may still contain cards of the previous view. Cards with many labels
show only some of them and a counter, which is accepted as well.

## `_read_items(content: Node) -> tuple[ChecklistItem, ...]`

Return the entries of a checklist.

## `_read_text(content: Node) -> str`

Return the text of a note without title, labels and controls.

Each element directly below the content area is a paragraph. Formatted
parts of a paragraph are separate texts within the same element.

## `_read_card(card: Node) -> Note`

Return the note that a card displays.

## `parse_page(document: Node, label: str) -> PageContent`

Read all notes that carry the label.
