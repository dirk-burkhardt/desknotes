"""Finds the command that starts the program.

The program runs either as an installed executable or, during development,
as a package of a Python environment.
"""

from __future__ import annotations

import sys
from pathlib import Path


def is_installed_build() -> bool:
    """Return whether the program runs as an executable of its own."""
    return bool(getattr(sys, "frozen", False))


def _windowless_python() -> Path:
    """Return the Python that opens no console window."""
    current = Path(sys.executable)
    candidate = current.with_name("pythonw.exe")
    return candidate if candidate.exists() else current


def start_command() -> str:
    """Return the command line that starts the program."""
    if is_installed_build():
        return f'"{sys.executable}"'
    return f'"{_windowless_python()}" -m desknotes'
