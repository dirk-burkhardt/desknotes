"""Command line entry point.

Usage::

    python -m desknotes              start the program
    python -m desknotes unregister   remove the entry for the automatic start
"""

from __future__ import annotations

import argparse
import sys

from desknotes.version import APP_TITLE, __version__


def build_parser() -> argparse.ArgumentParser:
    """Create the command line parser."""
    parser = argparse.ArgumentParser(prog="desknotes", description=APP_TITLE)
    parser.add_argument("--version", action="version", version=f"{APP_TITLE} {__version__}")
    parser.add_argument("command", nargs="?", default="run", choices=("run", "unregister"))
    return parser


def main(arguments: list[str] | None = None) -> int:
    """Run the requested command and return the process exit code."""
    command = build_parser().parse_args(arguments).command
    if command == "run":
        from desknotes.app import run

        return run()

    from desknotes.app import apply_language
    from desknotes.i18n import tr
    from desknotes.infrastructure import autostart, storage

    apply_language(storage.Settings.load())

    autostart.set_enabled(False)
    print(tr("command.autostart_removed"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
