# `infrastructure.browser`

Opens the notes page in a window of its own.

The page runs in the installed browser with the user's normal profile. The
program neither embeds the page nor takes part in the sign-in.

## `class BrowserNotFound`

Raised if no supported browser is installed.

## `label_url(label: str) -> str`

Return the address of the view that lists all notes with a label.

## `_registered_path(executable: str) -> Path | None`

Look up an installed program in the Windows registry.

## `_locate(browser: str) -> Path | None`

Return the executable of one browser, or None if it is not installed.

## `browser_of_program_id(program_id: str) -> str | None`

Return the supported browser that belongs to a Windows program id.

## `_default_browser() -> str | None`

Return the default browser of the user if it is a supported one.

## `find_browser(preference: str, locate: Callable[[str], Path | None]=_locate, default_browser: Callable[[], str | None]=_default_browser) -> Path`

Return the executable of the browser to use.

Without a preference, the default browser of the user comes first,
because the user is most likely signed in to Google there.

## `open_label(label: str, preference: str) -> None`

Open the label view in an app window without tabs and address bar.
