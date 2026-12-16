"""Information about the program and the libraries it uses."""

from __future__ import annotations

import platform
from dataclasses import dataclass
from html import escape
from importlib.metadata import PackageNotFoundError, version

from PySide6.QtCore import Qt, qVersion
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from desknotes.i18n import tr
from desknotes.ui import theme
from desknotes.ui.widgets import create_paragraph
from desknotes.version import APP_TITLE, DEVELOPER, PROJECT_URL, __version__

_ICON_SIZE = 48
_TEXT_WIDTH = 500
_MARGINS = (22, 20, 22, 16)


@dataclass(frozen=True)
class Library:
    """One library for the overview."""

    name: str
    version: str
    purpose_key: str
    licence: str
    licence_url: str


def _package_version(package: str) -> str:
    """Return the installed version of a package, or an empty text."""
    try:
        return version(package)
    except PackageNotFoundError:
        return ""


def used_libraries() -> list[Library]:
    """Return the libraries that the program needs at run time."""
    return [
        Library(
            "Python",
            platform.python_version(),
            "libraries.purpose.python",
            "PSF License",
            "https://docs.python.org/3/license.html",
        ),
        Library(
            "Qt",
            qVersion(),
            "libraries.purpose.qt",
            "LGPL 3.0",
            "https://doc.qt.io/qt-6/licensing.html",
        ),
        Library(
            "PySide6, Shiboken6",
            _package_version("PySide6-Essentials"),
            "libraries.purpose.pyside",
            "LGPL 3.0",
            "https://doc.qt.io/qtforpython-6/licenses.html",
        ),
        Library(
            "comtypes",
            _package_version("comtypes"),
            "libraries.purpose.comtypes",
            "MIT",
            "https://github.com/enthought/comtypes/blob/main/LICENSE.txt",
        ),
    ]


def _create_link(text: str, url: str) -> QLabel:
    """Return a label that opens an address in the browser."""
    label = QLabel(f'<a href="{escape(url)}">{escape(text)}</a>')
    label.setTextFormat(Qt.TextFormat.RichText)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
    label.setOpenExternalLinks(True)
    return label


def _create_heading(text: str, size_increase: int) -> QLabel:
    """Return a bold label."""
    label = QLabel(text)
    font = theme.application_font()
    font.setPointSize(font.pointSize() + size_increase)
    font.setBold(True)
    label.setFont(font)
    return label


def _create_chip(text: str) -> QLabel:
    """Return a small label with a rounded border."""
    chip = QLabel(text)
    chip.setStyleSheet("border: 1px solid palette(mid); border-radius: 9px; padding: 1px 8px;")
    chip.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
    return chip


def _create_close_button(dialog: QDialog) -> QDialogButtonBox:
    """Return a button row that closes the dialog."""
    buttons = QDialogButtonBox()
    buttons.addButton(tr("about.close"), QDialogButtonBox.ButtonRole.RejectRole)
    buttons.rejected.connect(dialog.reject)
    return buttons


class LibrariesDialog(QDialog):
    """Short overview of all libraries with links to their licences."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("libraries.title"))

        grid = QGridLayout()
        grid.setHorizontalSpacing(28)
        grid.setVerticalSpacing(9)
        headings = ("libraries.name", "libraries.purpose", "libraries.licence")
        for column, key in enumerate(headings):
            grid.addWidget(_create_heading(tr(key), 0), 0, column)
        for row, library in enumerate(used_libraries(), start=1):
            grid.addWidget(QLabel(f"{library.name} {library.version}".strip()), row, 0)
            grid.addWidget(QLabel(tr(library.purpose_key)), row, 1)
            grid.addWidget(_create_link(library.licence, library.licence_url), row, 2)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(*_MARGINS)
        layout.setSpacing(18)
        layout.addLayout(grid)
        layout.addWidget(QLabel(tr("libraries.own")))
        layout.addWidget(_create_close_button(self))


class AboutDialog(QDialog):
    """Introduces the program, its developer and the project page."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("about.title", app=APP_TITLE))

        icon = QLabel()
        icon.setPixmap(theme.draw_icon(_ICON_SIZE))
        header = QHBoxLayout()
        header.setSpacing(14)
        header.addWidget(icon)
        header.addWidget(_create_heading(APP_TITLE, 5))
        header.addWidget(_create_chip(__version__))
        header.addStretch()

        self.libraries_link = QLabel(f'<a href="#">{escape(tr("about.libraries"))}</a>')
        self.libraries_link.setTextInteractionFlags(
            Qt.TextInteractionFlag.LinksAccessibleByMouse
            | Qt.TextInteractionFlag.LinksAccessibleByKeyboard
        )
        self.libraries_link.linkActivated.connect(lambda _: LibrariesDialog(self).exec())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(*_MARGINS)
        layout.setSpacing(14)
        layout.addLayout(header)
        layout.addWidget(create_paragraph(tr("about.description"), _TEXT_WIDTH))
        layout.addWidget(QLabel(tr("about.developer", name=DEVELOPER)))
        layout.addWidget(_create_link(PROJECT_URL, PROJECT_URL))
        layout.addWidget(self.libraries_link)
        layout.addWidget(_create_close_button(self))
