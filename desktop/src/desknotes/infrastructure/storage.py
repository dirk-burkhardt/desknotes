"""Local files of the program.

Everything stays in one folder of the user profile. Each write replaces the
file in a single step, so an interruption cannot damage it.
"""

from __future__ import annotations

import json
import os
import tempfile
import time
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any

from desknotes.domain.notes import InvalidNoteData, Note
from desknotes.domain.reconciler import PlacedNote
from desknotes.version import APP_ID

DATA_DIRECTORY_VARIABLE = "DESKNOTES_DATA_DIR"
_REPLACE_ATTEMPTS = 20
_REPLACE_DELAY_SECONDS = 0.05


def data_directory() -> Path:
    """Return the data folder and create it if necessary."""
    override = os.environ.get(DATA_DIRECTORY_VARIABLE)
    if override:
        directory = Path(override)
    else:
        base = os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share"
        directory = Path(base) / APP_ID
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def write_json(path: Path, data: Any) -> None:
    """Replace a JSON file atomically.

    Windows refuses to replace a file while another process reads it, for
    example a virus scanner, so a refused replacement is repeated.
    """
    handle, temporary_name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
        for attempt in range(_REPLACE_ATTEMPTS):
            try:
                os.replace(temporary_name, path)
                return
            except PermissionError:
                if attempt == _REPLACE_ATTEMPTS - 1:
                    raise
                time.sleep(_REPLACE_DELAY_SECONDS)
    finally:
        Path(temporary_name).unlink(missing_ok=True)


def read_json(path: Path) -> Any | None:
    """Return the content of a JSON file, or None if it is missing or damaged."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


@dataclass
class Settings:
    """User settings. Unknown or invalid stored values fall back to defaults.

    An empty language stands for the language of the system. The browser can
    only be changed in the file, as the automatic choice normally fits.
    """

    label: str = "Desktop"
    browser: str = "auto"
    language: str = ""
    open_on_start: bool = True
    notes_visible: bool = True

    @classmethod
    def load(cls) -> Settings:
        """Read the stored settings."""
        stored = read_json(settings_path())
        settings = cls()
        if isinstance(stored, dict):
            for field in fields(cls):
                value = stored.get(field.name)
                if type(value) is type(getattr(settings, field.name)):
                    setattr(settings, field.name, value)
        settings.label = settings.label.strip() or cls.label
        return settings

    def save(self) -> None:
        """Store the settings."""
        write_json(settings_path(), asdict(self))


def settings_path() -> Path:
    """Return the path of the settings file."""
    return data_directory() / "settings.json"


def save_diagnosis(structure: str) -> None:
    """Store the content-free description of the page for troubleshooting."""
    (data_directory() / "diagnosis.txt").write_text(structure, encoding="utf-8")


Geometry = tuple[int, int, int, int]
"""Position and size of a desktop note as x, y, width, height."""


class LayoutStore:
    """Remembers which note is at which place on the desktop."""

    def __init__(self) -> None:
        self._path = data_directory() / "layout.json"
        self.notes: list[PlacedNote] = []
        self.geometries: dict[str, Geometry] = {}
        self._load()

    def _load(self) -> None:
        """Read the stored places and skip damaged entries."""
        stored = read_json(self._path)
        for entry in stored if isinstance(stored, list) else []:
            try:
                note_id = entry["id"]
                note = Note.from_dict(entry["note"])
                geometry = entry.get("geometry")
                if not isinstance(note_id, str):
                    continue
                if geometry is not None:
                    x, y, width, height = (int(value) for value in geometry)
                    self.geometries[note_id] = (x, y, width, height)
                self.notes.append(PlacedNote(note_id, note))
            except (InvalidNoteData, KeyError, TypeError, ValueError, AttributeError):
                continue

    def save(self) -> None:
        """Store the notes and drop the places of removed notes."""
        known_ids = {placed.id for placed in self.notes}
        self.geometries = {
            note_id: value for note_id, value in self.geometries.items() if note_id in known_ids
        }
        write_json(
            self._path,
            [
                {
                    "id": placed.id,
                    "note": placed.note.to_dict(),
                    "geometry": self.geometries.get(placed.id),
                }
                for placed in self.notes
            ],
        )
