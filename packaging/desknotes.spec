# PyInstaller description of the installed program.
# It is used by tools/build_installer.py, which also creates the icon.

import re
import sys
from pathlib import Path

from PyInstaller.utils.hooks import copy_metadata
from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo,
    StringFileInfo,
    StringStruct,
    StringTable,
    VarFileInfo,
    VarStruct,
    VSVersionInfo,
)

ROOT = Path(SPECPATH).parent
SOURCE = ROOT / "desktop" / "src"
sys.path.insert(0, str(SOURCE))

from desknotes.version import APP_ID, APP_TITLE, DEVELOPER, __version__

# Parts of the libraries that the program does not use. Leaving them out keeps
# the installer small.
UNUSED_FILES = re.compile(
    r"\.dist-info[\\/]sboms[\\/]"
    r"|PySide6[\\/](opengl32sw\.dll|Qt6(Pdf|Qml|Quick|Svg|VirtualKeyboard|OpenGL)\w*\.dll"
    r"|translations[\\/]"
    r"|plugins[\\/](tls|networkinformation|imageformats|iconengines|generic"
    r"|platforminputcontexts)[\\/])",
    re.IGNORECASE,
)


def version_resource():
    """Return the details that Windows shows in the file properties."""
    numbers = (*(int(part) for part in __version__.split(".")), 0)
    texts = {
        "CompanyName": DEVELOPER,
        "FileDescription": APP_TITLE,
        "FileVersion": __version__,
        "InternalName": APP_ID,
        "LegalCopyright": f"Copyright (c) 2026 {DEVELOPER}, MIT License",
        "OriginalFilename": f"{APP_ID}.exe",
        "ProductName": APP_TITLE,
        "ProductVersion": __version__,
    }
    strings = [StringStruct(key, value) for key, value in texts.items()]
    return VSVersionInfo(
        ffi=FixedFileInfo(filevers=numbers, prodvers=numbers),
        kids=[
            StringFileInfo([StringTable("040904B0", strings)]),
            VarFileInfo([VarStruct("Translation", [0x0409, 0x04B0])]),
        ],
    )


analysis = Analysis(
    [str(SOURCE / "desknotes" / "__main__.py")],
    pathex=[str(SOURCE)],
    datas=[
        (str(SOURCE / "desknotes" / "locales"), "desknotes/locales"),
        # The information window reads the versions of the libraries.
        *copy_metadata("PySide6-Essentials"),
        *copy_metadata("comtypes"),
    ],
    # The interface description that comtypes creates on the user's computer
    # must match its Windows version, so the one of this computer is left out.
    excludes=[
        "comtypes.gen",
        "tkinter",
        "unittest",
        "pydoc",
        "sqlite3",
        "ssl",
        "_ssl",
        "_hashlib",
        "PySide6.QtSvg",
    ],
)
analysis.binaries = [entry for entry in analysis.binaries if not UNUSED_FILES.search(entry[0])]
analysis.datas = [entry for entry in analysis.datas if not UNUSED_FILES.search(entry[0])]

EXE_OPTIONS = {
    "name": APP_ID,
    "icon": str(ROOT / "build" / "assets" / f"{APP_ID}.ico"),
    "version": version_resource(),
    "console": False,
    "upx": False,
}
program = EXE(PYZ(analysis.pure), analysis.scripts, exclude_binaries=True, **EXE_OPTIONS)
COLLECT(program, analysis.binaries, analysis.datas, name=APP_ID, upx=False)
