# DeskNotes for Google Notes

DeskNotes shows selected notes from Google Keep™ as notes on the Windows desktop. You still edit them on the normal website, which DeskNotes opens in a window of its own.

This is an independent, private open source project. It is neither affiliated with Google nor reviewed, supported or endorsed by Google. Google, Google Keep and Google Chrome are trademarks of Google LLC. Microsoft Edge and Windows are trademarks of Microsoft.

## How it works

A note appears on the desktop as soon as it carries the chosen label in Google Keep. The default label is “Desktop”. If the label is removed, the desktop note disappears.

DeskNotes reads the open notes window through the accessibility interface of Windows, just as screen readers do. It does not receive any credentials. Details are described in [docs/architecture.md](docs/architecture.md).

## Installation

Run `DeskNotes-Setup-<version>.exe` and follow the wizard. Neither Python nor administrator rights are required, only Microsoft Edge or Google Chrome. Afterwards, DeskNotes is listed in the Start menu and in the Windows settings under “Installed apps”.

To update, run the new setup file. It closes DeskNotes if it is running and keeps your settings and desktop notes.

The installer is not digitally signed, so Windows may show a warning before it starts. Select “More info” and “Run anyway” to continue.

Then create the label as described under [Setup](#setup), starting with step 3.

## Running locally

### Requirements

Windows 10 or 11, Python 3.10 or later with the launcher `py`, and Microsoft Edge or Google Chrome.

### Setup

1. Run `scripts\setup.bat`. The script creates a separate Python environment in `desktop\.venv`. Administrator rights are not required.
2. Run `scripts\start.bat`. Google Keep opens in a window of its own.
3. If necessary, sign in to Google in this window.
4. Create the label “Desktop”, assign it to a note and select it in the menu on the left. The desktop notes appear after a few seconds.

If you move the project folder, delete the folder `desktop\.venv` and run `setup.bat` again.

### Usage

| Action | Effect |
|---|---|
| Drag a desktop note | Moves it, the position is remembered |
| Drag the bottom right corner | Changes the size |
| Double-click a desktop note | Opens Google Keep |
| Right-click a desktop note or the tray icon | Opens the menu |
| Ctrl+Alt+N | Opens Google Keep |

The desktop notes are updated while Google Keep is open and shows the chosen label. The window may be covered or minimised. In other views, or when the window is closed, the last state remains visible.

### Configuration

The label, the language and the start behaviour can be changed in the settings, which are available from the tray menu. All values are stored in `%LOCALAPPDATA%\DeskNotes\settings.json`.

| Setting | Default | Meaning |
|---|---|---|
| `label` | `Desktop` | Label of the notes that appear on the desktop |
| `language` | empty | `en` or `de`, an empty value follows the system language |
| `browser` | `auto` | `edge` or `chrome` forces a browser and can only be set in the file. `auto` uses the default browser if it is Edge or Chrome, otherwise it tries Edge first |
| `open_on_start` | `true` | Opens Google Keep when the program starts |
| `notes_visible` | `true` | Shows the desktop notes |

For tests, the environment variable `DESKNOTES_DATA_DIR` can specify a different data folder.

### Languages

The texts are stored as `en.json` and `de.json` in `desktop/src/desknotes/locales`. To add a language, create a file with the same keys and add an entry to `LANGUAGES` in `i18n.py`.

### Tests

```bat
desktop\.venv\Scripts\python -m pip install -e "desktop[dev]"
cd desktop && .venv\Scripts\python -m pytest
```

## Docker

Running DeskNotes in Docker is not supported, because it shows windows on the Windows desktop and works with the locally installed browser. There is therefore no `.env` file, and there are no ports or administration interfaces.

## Production use and releases

DeskNotes does not need a server. Production use means permanent use on a personal computer.

To set this up, install DeskNotes with the installer and select “Start DeskNotes with Windows”.

### Building the installer

[Inno Setup 6](https://jrsoftware.org/isdl.php) must be installed once, for example with `winget install JRSoftware.InnoSetup`. `scripts\setup.bat` must also have been run.

`scripts\build_installer.bat` then creates the file `export\DeskNotes-Setup-<version>.exe`. The version is taken from `version.py`. If Inno Setup is installed in a different folder, set the environment variable `INNO_SETUP_COMPILER` to the path of `ISCC.exe`.

| File | Purpose |
|---|---|
| `tools/build_installer.py` | Build process, icons and licence texts |
| `packaging/desknotes.spec` | Bundles the program, Python and Qt with PyInstaller |
| `packaging/desknotes.iss` | Wizard, shortcuts, automatic start and uninstallation |

The folder `export` is not part of the repository. Finished installers are published as GitHub releases.

### New version

1. Change the version number in `desktop/src/desknotes/version.py` and update [CHANGELOG.md](CHANGELOG.md).
2. Run all tests and renew the source code documentation with `python tools/generate_source_docs.py`.
3. Check that the repository contains no private notes and no screenshots with private content.
4. Build the installer, then install, start and uninstall the program once.

## Removal

Uninstall an installed version in the Windows settings under “Installed apps”. DeskNotes asks whether the settings and the local copies of the notes should be removed as well.

If you run DeskNotes locally, quit it and run `scripts\uninstall.bat`, which removes the automatic start. You can then delete the project folder and the data folder `%LOCALAPPDATA%\DeskNotes`.

## Troubleshooting

Rest the mouse pointer on the tray icon to see the current state. If no notes appear, DeskNotes shows a message with the next steps on the desktop. Double-click the message to hide it.

| Message | Solution |
|---|---|
| Please sign in to Google | Sign in in the notes window |
| DeskNotes is waiting for the label | Select the label on the left in Google Keep or enter a different one in the settings |
| No note with the label | Assign the label to a note. The label counts, not the title |
| The notes window cannot be read | Update Edge or Chrome to version 138 or later and open the notes window again |
| The notes page was not recognised | Google has changed the page. `%LOCALAPPDATA%\DeskNotes\diagnosis.txt` contains the technical details for an adjustment, without note content |

## Limitations

DeskNotes shows titles, text, checklists and colours. Images, drawings, recordings and reminders are not included. The website itself shortens very long notes in the overview, so the desktop note may be shortened as well. Changes that Google makes to the structure of the page can interrupt the updates at any time.

## Responsibility of users

The [Google Terms of Service](https://policies.google.com/terms?hl=en) apply to the use of Google Keep. DeskNotes uses no unofficial Google interface, no credentials, no automated clicks and no requests of its own to Google. Google has not given explicit permission for this use. All users decide for themselves whether to use DeskNotes with their account.

## Licence and privacy

DeskNotes is available under the [MIT License](LICENSE). Information about the components used is provided in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), and information about privacy in [PRIVACY.md](PRIVACY.md).
