# `infrastructure.interpreter`

Finds the command that starts the program.

The program runs either as an installed executable or, during development,
as a package of a Python environment.

## `is_installed_build() -> bool`

Return whether the program runs as an executable of its own.

## `_windowless_python() -> Path`

Return the Python that opens no console window.

## `start_command() -> str`

Return the command line that starts the program.
