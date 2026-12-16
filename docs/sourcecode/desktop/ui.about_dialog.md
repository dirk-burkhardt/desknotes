# `ui.about_dialog`

Information about the program and the libraries it uses.

## `class Library`

One library for the overview.

## `_package_version(package: str) -> str`

Return the installed version of a package, or an empty text.

## `used_libraries() -> list[Library]`

Return the libraries that the program needs at run time.

## `_create_link(text: str, url: str) -> QLabel`

Return a label that opens an address in the browser.

## `_create_heading(text: str, size_increase: int) -> QLabel`

Return a bold label.

## `_create_chip(text: str) -> QLabel`

Return a small label with a rounded border.

## `_create_close_button(dialog: QDialog) -> QDialogButtonBox`

Return a button row that closes the dialog.

## `class LibrariesDialog`

Short overview of all libraries with links to their licences.

## `class AboutDialog`

Introduces the program, its developer and the project page.
