# `infrastructure.storage`

Local files of the program.

Everything stays in one folder of the user profile. Each write replaces the
file in a single step, so an interruption cannot damage it.

## `data_directory() -> Path`

Return the data folder and create it if necessary.

## `write_json(path: Path, data: Any) -> None`

Replace a JSON file atomically.

Windows refuses to replace a file while another process reads it, for
example a virus scanner, so a refused replacement is repeated.

## `read_json(path: Path) -> Any | None`

Return the content of a JSON file, or None if it is missing or damaged.

## `class Settings`

User settings. Unknown or invalid stored values fall back to defaults.

An empty language stands for the language of the system. The browser can
only be changed in the file, as the automatic choice normally fits.

### `Settings.load(cls) -> Settings`

Read the stored settings.

### `Settings.save(self) -> None`

Store the settings.

## `settings_path() -> Path`

Return the path of the settings file.

## `save_diagnosis(structure: str) -> None`

Store the content-free description of the page for troubleshooting.

## `class LayoutStore`

Remembers which note is at which place on the desktop.

### `LayoutStore._load(self) -> None`

Read the stored places and skip damaged entries.

### `LayoutStore.save(self) -> None`

Store the notes and drop the places of removed notes.
