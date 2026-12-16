# Architecture

## Data flow

```
Notes page in Edge or Chrome
        |
        |  UI Automation, the accessibility interface of Windows
        v
AccessibilityReader    copies the tree of the page, in a background thread
page_parser            finds the notes that carry the label
SyncPolicy             accepts reliable readings only
        |
        |  Qt signal
        v
DesktopBoard           updates the desktop notes
```

Data flows in one direction only. The program never clicks, types or changes anything on the page.

## Decisions

### Reading through the accessibility interface

The official Google Keep API is intended for administrators of organisations and is not available for private accounts. Unofficial clients need a token with access to the whole account. Embedding the page is not possible, because Google blocks the sign-in there.

DeskNotes therefore reads the window like a screen reader. Chromium based browsers offer the displayed content through UI Automation, also while the window is covered or minimised. DeskNotes sends no requests to Google and receives no credentials.

### Only the own window is read

UI Automation could read any window. DeskNotes only examines the window that it has opened itself, or an app window whose title is exactly the name of the page. Within the window, it reads a document only if its address belongs to the notes page. For the sign-in page, only the address is compared.

### Only labelled notes of the label view are shown

The label view is a complete list. A missing card means that the label was removed, so the desktop note can be removed as well. In any other view the last state is kept. In addition, each card must show the label itself. Cards of a previous view, which may still be present for a moment, are therefore never transferred.

### Readings are confirmed

Pages build up step by step. Notes are accepted once two readings in a row agree. All notes are removed only if notes were readable before and the view stays empty for several seconds.

### Polling instead of events

A reading takes less than 0.1 seconds and happens every two seconds. Events of UI Automation would arrive in large numbers while the page builds up and would still require a complete reading.

### Own identifiers for places

The page shows no identifier for a note. `reconciler.py` assigns identifiers and recognises edited notes by equality, title and similarity, so notes keep their place on the desktop.

### Window order

Desktop notes lie behind all windows. "Show desktop" lifts the desktop above them. `windows_desktop.py` detects this with an invisible reference window and lifts the notes for as long as the desktop is shown.

### Installed program

PyInstaller puts the program, Python and Qt into one folder instead of a single file. The program starts faster, and the libraries remain replaceable, as the LGPL requires. Inno Setup installs the folder for the current user, so no administrator rights are needed.

`running_instance.py` offers a local channel. A second start uses it to open the notes page, and the installer uses it to end the program before files are replaced or removed.

## Modules

| Package | Responsibility | May depend on |
|---|---|---|
| `desknotes.domain` | Notes, parsing, matching, decisions | Standard library |
| `desknotes.infrastructure` | Files, registry, browser, accessibility, Windows interface | `domain` |
| `desknotes.ui` | Windows and dialogs | `domain`, `infrastructure` |
| `desknotes.app` | Assembly of the program | All packages |
| `desknotes.i18n` | Texts in English and German | Standard library |
| `desknotes.running_instance` | Channel between several starts | Qt |
| `desknotes.notes_page` | Opening and finding the window | `infrastructure` |
| `desknotes.page_monitor` | Background thread for reading | `domain`, `infrastructure` |

## Security

All stored data is validated when it is loaded. Notes are displayed as plain text and never interpreted as markup.
