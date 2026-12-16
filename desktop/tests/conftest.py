"""Shared test setup: no display and no access to real user data."""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(autouse=True)
def data_directory(tmp_path, monkeypatch):
    """Redirect all program files to a temporary folder."""
    monkeypatch.setenv("DESKNOTES_DATA_DIR", str(tmp_path))
    return tmp_path


@pytest.fixture(scope="session")
def qt_application():
    """Provide the single Qt application of the test run."""
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def english_texts():
    """Start each test in the default language."""
    from desknotes.i18n import DEFAULT_LANGUAGE, set_language

    set_language(DEFAULT_LANGUAGE)
