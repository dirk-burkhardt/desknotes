# `ui.widgets`

Small building blocks that several dialogs share.

## `create_paragraph(text: str, width: int) -> QLabel`

Return a text that wraps at a fixed width and is always fully visible.

Qt does not reserve enough height for wrapped texts in dialogs if the
final width differs from its estimate. The height is therefore set here.
