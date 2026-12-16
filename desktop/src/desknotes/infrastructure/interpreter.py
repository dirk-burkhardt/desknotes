"""Finds the Python executables that belong to the running environment."""

from __future__ import annotations

import sys
from pathlib import Path


def _sibling(name: str) -> Path:
    """Return an executable next to the current one, or the current one."""
    current = Path(sys.executable)
    candidate = current.with_name(name)
    return candidate if candidate.exists() else current


def windowless_python() -> Path:
    """Return the Python that opens no console window."""
    return _sibling("pythonw.exe")
