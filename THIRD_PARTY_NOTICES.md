# Third-party components

The repository contains no third-party source code, only licence texts for the installer. The following components are downloaded from the official package sources during setup.

| Component | Use | Licence |
|---|---|---|
| [PySide6 Essentials and Shiboken6](https://doc.qt.io/qtforpython-6/) | User interface of the Windows program | LGPL-3.0, alternatively GPL or commercial |
| [Qt 6](https://www.qt.io/) | Part of PySide6 | LGPL-3.0, some parts differ |
| [comtypes](https://github.com/enthought/comtypes) | Access to the accessibility interface of Windows | MIT |
| [Python](https://www.python.org/) | Runtime environment, included in the installer | PSF License |
| [PyInstaller](https://pyinstaller.org/) | Bundling, its start program is included in the installer | GPL-2.0 with an exception for programs under any licence |
| [Inno Setup](https://jrsoftware.org/isinfo.php) | Creation of the installer | Inno Setup License |
| [pytest](https://pytest.org/) | Tests only | MIT |

## Note on finished program packages

Anyone who distributes DeskNotes together with PySide6 and Qt as a finished package must comply with the terms of the LGPL-3.0. These include a notice that the libraries are used, the licence texts, access to the source code of the libraries and the possibility to replace the libraries. The repository does not include these libraries.

The installer places the licence texts and the addresses of the sources in the folder `licenses` within the program folder. PySide6 and Qt are stored unmodified as separate files in the folder `_internal` of the program folder and can be replaced.

## Trademarks

Names of third-party products are used only to describe compatibility. DeskNotes uses no logos or icons of Google or Microsoft.
