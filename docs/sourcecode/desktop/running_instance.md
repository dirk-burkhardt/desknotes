# `running_instance`

Lets a second start talk to the program that is already running.

The program offers a local channel that only the current user can access. A
second start asks the running program to open the notes page. The installer
uses the same channel to end the program before it replaces or removes files.

## `class InstanceServer`

Receives the commands of further starts.

### `InstanceServer._accept(self) -> None`

Wait for the commands of new connections and drop finished ones.

### `InstanceServer._execute_commands(self) -> None`

Announce all commands that have arrived.

The connections stay open. After a request to quit, they end together
with the program, which tells the other side that it has finished.

## `_send(command: bytes, name: str) -> QLocalSocket | None`

Send a command. Return None if the program is not running.

## `request_open(name: str=APP_ID) -> bool`

Ask the running program to open the page. Return False if there is none.

## `request_quit(name: str=APP_ID) -> bool`

End the running program and wait for it.

:return: whether no program is running any more
