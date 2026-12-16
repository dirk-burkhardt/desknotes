# `__main__`

Command line entry point.

Usage::

    python -m desknotes              start the program
    python -m desknotes quit         end the running program
    python -m desknotes unregister   remove the entry for the automatic start

## `build_parser() -> argparse.ArgumentParser`

Create the command line parser.

## `main(arguments: list[str] | None=None) -> int`

Run the requested command and return the process exit code.
