"""Builds the Windows installer ``export/DeskNotes-Setup-<version>.exe``.

The steps are:

1. draw the icon and the pictures of the installer
2. bundle the program with Python and Qt with PyInstaller
3. collect the licence texts of the bundled libraries
4. create the installer with Inno Setup 6

Usage: ``scripts\\build_installer.bat`` or, within the Python environment of
the program, ``python tools/build_installer.py``
"""

from __future__ import annotations

import os
import shutil
import struct
import subprocess
import sys
from importlib.metadata import distribution
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
ASSETS = BUILD / "assets"
BUNDLE = BUILD / "bundle"
EXPORT = ROOT / "export"
PACKAGING = ROOT / "packaging"
COMPILER_VARIABLE = "INNO_SETUP_COMPILER"

sys.path.insert(0, str(ROOT / "desktop" / "src"))

from desknotes.version import APP_ID, APP_TITLE, DEVELOPER, PROJECT_URL, __version__  # noqa: E402

_LARGEST_BITMAP_ICON = 64
"""Larger icons are stored as PNG, smaller ones as bitmap for old viewers."""


class BuildError(Exception):
    """Raised with an explanation if the installer cannot be built."""


def find_compiler() -> Path:
    """Return the command line compiler of Inno Setup."""
    candidates = [os.environ.get(COMPILER_VARIABLE), shutil.which("ISCC")]
    for variable in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
        if base := os.environ.get(variable):
            folder = Path(base, "Programs") if variable == "LOCALAPPDATA" else Path(base)
            candidates.append(str(folder / "Inno Setup 6" / "ISCC.exe"))
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    raise BuildError(
        "Inno Setup 6 was not found. It is available at https://jrsoftware.org/isdl.php\n"
        "or with: winget install JRSoftware.InnoSetup\n"
        f"For another folder, set {COMPILER_VARIABLE} to the path of ISCC.exe."
    )


def _encode_image(image, image_format: str) -> bytes:  # noqa: ANN001
    """Return a Qt image as the content of an image file."""
    from PySide6.QtCore import QBuffer, QIODevice

    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    if not image.save(buffer, image_format):
        raise BuildError(f"The {image_format} image could not be created.")
    return buffer.data().data()


def _icon_bitmap(image) -> bytes:  # noqa: ANN001
    """Return an image in the bitmap variant of icon files.

    It consists of a header with twice the height, the rows of pixels from
    bottom to top and a mask, which is empty because the pixels carry alpha.
    """
    from PySide6.QtGui import QImage

    size = image.width()
    image = image.convertToFormat(QImage.Format.Format_ARGB32)
    pixels, row_length = bytes(image.constBits()), image.bytesPerLine()
    rows = [pixels[row * row_length :][: size * 4] for row in reversed(range(size))]
    mask = bytes((size + 31) // 32 * 4 * size)
    header = struct.pack("<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    return header + b"".join(rows) + mask


def write_icon(path: Path) -> None:
    """Write the program icon in all sizes to one icon file."""
    from desknotes.ui import theme

    images = []
    for size in theme.ICON_SIZES:
        image = theme.draw_icon(size).toImage()
        is_small = size <= _LARGEST_BITMAP_ICON
        images.append((size, _icon_bitmap(image) if is_small else _encode_image(image, "PNG")))
    offset = 6 + 16 * len(images)
    directory = struct.pack("<HHH", 0, 1, len(images))
    for size, data in images:
        side = size % 256  # The format stores 256 as 0.
        directory += struct.pack("<BBBBHHII", side, side, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    path.write_bytes(directory + b"".join(data for _, data in images))


def write_wizard_picture(path: Path, width: int, height: int, icon_size: int, color: str) -> None:
    """Write a picture of the installer with the icon in the centre."""
    from PySide6.QtGui import QColor, QImage, QPainter

    from desknotes.ui import theme

    picture = QImage(width, height, QImage.Format.Format_RGB32)
    picture.fill(QColor(color))
    painter = QPainter(picture)
    painter.drawPixmap(
        (width - icon_size) // 2, (height - icon_size) // 2, theme.draw_icon(icon_size)
    )
    painter.end()
    path.write_bytes(_encode_image(picture, "BMP"))


def create_assets() -> None:
    """Draw all pictures from the icon of the program."""
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    from PySide6.QtGui import QGuiApplication

    from desknotes.ui import theme

    application = QGuiApplication([])
    ASSETS.mkdir(parents=True, exist_ok=True)
    write_icon(ASSETS / f"{APP_ID}.ico")
    for scale in (1, 2):  # The second size is for screens with high resolution.
        write_wizard_picture(
            ASSETS / f"wizard-{scale}.bmp", 164 * scale, 314 * scale, 96 * scale, theme.PAPER
        )
        write_wizard_picture(
            ASSETS / f"wizard-small-{scale}.bmp", 55 * scale, 55 * scale, 48 * scale, "#ffffff"
        )
    del application


def bundle_program() -> Path:
    """Create the folder with the executable and return it."""
    command = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--log-level=WARN"]
    command += ["--distpath", str(BUNDLE), "--workpath", str(BUILD / "pyinstaller")]
    subprocess.run([*command, str(PACKAGING / "desknotes.spec")], check=True, cwd=ROOT)
    return BUNDLE / APP_ID


def _licence_of_package(package: str) -> Path:
    """Return the licence file of an installed package."""
    for file in distribution(package).files or []:
        if file.name.upper().startswith(("LICENSE", "COPYING")):
            return Path(file.locate())
    raise BuildError(f"The licence of {package} was not found.")


def collect_licences(program: Path) -> None:
    """Put all licence texts into the folder of the program."""
    target = program / "licenses"
    target.mkdir(exist_ok=True)
    sources = {path.name: path for path in (PACKAGING / "licenses").iterdir()}
    sources[f"{APP_ID}.txt"] = ROOT / "LICENSE"
    sources["Python.txt"] = Path(sys.base_prefix) / "LICENSE.txt"
    sources["comtypes.txt"] = _licence_of_package("comtypes")
    sources["PyInstaller.txt"] = _licence_of_package("pyinstaller")
    for name, source in sources.items():
        (target / name).write_bytes(source.read_bytes())


def create_installer(compiler: Path, program: Path) -> Path:
    """Create the installer and return its path."""
    EXPORT.mkdir(exist_ok=True)
    name = f"{APP_ID}-Setup-{__version__}"
    values = {
        "AppId": APP_ID,
        "AppTitle": APP_TITLE,
        "AppVersion": __version__,
        "Developer": DEVELOPER,
        "ProjectUrl": PROJECT_URL,
        "ProgramDir": program,
        "AssetsDir": ASSETS,
        "OutputDir": EXPORT,
        "OutputName": name,
    }
    definitions = [f"/D{key}={value}" for key, value in values.items()]
    script = PACKAGING / "desknotes.iss"
    subprocess.run([str(compiler), "/Qp", *definitions, str(script)], check=True)
    return EXPORT / f"{name}.exe"


def main() -> int:
    """Build the installer and return the process exit code."""
    if sys.platform != "win32":
        print("The installer can only be built on Windows.")
        return 1
    try:
        compiler = find_compiler()
        print(f"Building {APP_TITLE} {__version__}")
        create_assets()
        program = bundle_program()
        collect_licences(program)
        installer = create_installer(compiler, program)
    except BuildError as error:
        print(error)
        return 1
    except subprocess.CalledProcessError as error:
        print(f"A build step has failed with exit code {error.returncode}.")
        return 1
    print(f"Created {installer} ({installer.stat().st_size / 1_000_000:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
