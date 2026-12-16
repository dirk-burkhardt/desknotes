# `ui.theme`

Colours, the font and the icon of the program.

## `application_font() -> QFont`

Return the only font of the program.

## `background_color(color: str | None) -> QColor`

Return the paper colour of a note. Plain white is replaced by PAPER.

## `ink_color(background: QColor) -> QColor`

Return a text colour that is readable on the background.

## `blend(foreground: QColor, background: QColor, share: float) -> QColor`

Mix two colours. ``share`` is the part of the foreground from 0 to 1.

## `draw_icon(size: int) -> QPixmap`

Draw the program icon, a sheet of paper with a folded corner.

## `application_icon() -> QIcon`

Return the program icon in all common sizes.

## `draw_checkbox(painter: QPainter, area: QRectF, checked: bool, ink: QColor) -> None`

Draw a plain checkbox in the colour of the text.
