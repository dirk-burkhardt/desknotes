"""Tests of the languages and the dialogs that depend on them."""

import re
from pathlib import Path

import pytest
from PySide6.QtWidgets import QLabel

import desknotes
from desknotes.domain.problems import Problem
from desknotes.domain.sync_policy import PageState
from desknotes.i18n import LANGUAGES, choose_language, load_texts, set_language, tr
from desknotes.infrastructure.storage import Settings
from desknotes.ui import hints
from desknotes.ui.about_dialog import AboutDialog, LibrariesDialog, used_libraries
from desknotes.ui.settings_dialog import SettingsDialog
from desknotes.version import __version__

PLACEHOLDER = re.compile(r"{(\w+)}")


@pytest.mark.parametrize("language", LANGUAGES)
def test_languages_have_the_same_keys_and_placeholders(language):
    english, other = load_texts("en"), load_texts(language)
    assert other.keys() == english.keys()
    for key, text in other.items():
        assert text.strip()
        assert set(PLACEHOLDER.findall(text)) == set(PLACEHOLDER.findall(english[key])), key


def test_source_code_uses_only_existing_keys():
    directory = Path(desknotes.__file__).parent
    source = "".join(path.read_text("utf-8") for path in directory.rglob("*.py"))
    keys = set(re.findall(r'tr\(\s*"([^"]+)"', source))
    assert keys and keys <= load_texts("en").keys()


@pytest.mark.parametrize("language", LANGUAGES)
def test_every_state_and_problem_is_explained(language):
    set_language(language)
    assert all(hints.status_text(state) for state in PageState)
    assert all("Büro" in hints.create_hint(p, "Büro").text for p in (Problem.NO_NOTES,))
    assert all(hints.create_hint(problem, "A").text for problem in Problem)


@pytest.mark.parametrize(
    ("preference", "system", "expected"),
    [
        ("", ["de-DE", "en-US"], "de"),
        ("", ["de_AT"], "de"),
        ("", ["en-US", "de-DE"], "en"),
        ("", ["fr-FR", "de-DE"], "en"),
        ("", [], "en"),
        ("en", ["de-DE"], "en"),
        ("de", ["en-US"], "de"),
        ("xx", ["de-DE"], "de"),
    ],
)
def test_language_choice(preference, system, expected):
    assert choose_language(preference, system) == expected


def test_settings_keep_following_the_system_until_the_language_is_changed(qt_application):
    set_language("de")
    dialog = SettingsDialog(Settings(), starts_with_windows=False)
    assert dialog.language_field.currentText() == "Deutsch"
    assert dialog.result_settings().language == ""
    dialog.language_field.setCurrentIndex(dialog.language_field.findData("en"))
    assert dialog.result_settings().language == "en"


def _all_texts(dialog):
    return " ".join(label.text() for label in dialog.findChildren(QLabel))


def test_about_dialog_names_developer_and_project(qt_application):
    texts = _all_texts(AboutDialog())
    assert "Dirk Burkhardt" in texts
    assert "https://github.com/dirk-burkhardt/desknotes" in texts
    assert tr("about.libraries") in texts
    assert __version__ in texts


@pytest.mark.parametrize("language", LANGUAGES)
def test_long_texts_are_fully_visible(qt_application, language):
    set_language(language)
    for dialog in (AboutDialog(), SettingsDialog(Settings(), starts_with_windows=False)):
        dialog.show()
        paragraphs = [label for label in dialog.findChildren(QLabel) if label.wordWrap()]
        assert paragraphs
        assert all(label.height() >= label.heightForWidth(label.width()) for label in paragraphs)


def test_libraries_dialog_lists_all_licences(qt_application):
    texts = _all_texts(LibrariesDialog())
    for library in used_libraries():
        assert library.name in texts
        assert library.licence_url in texts


def test_menu_follows_the_language(qt_application):
    from desknotes.app import Application

    class UnusedReader:
        error_types = (OSError,)

    Settings(open_on_start=False, language="en").save()
    application = Application(UnusedReader)
    try:
        assert "About" in [action.text() for action in application.menu.actions()]
        application.settings.language = "de"
        application._change_language()
        texts = [action.text() for action in application.menu.actions()]
        assert "Info" in texts and "About" not in texts
        assert not any("Version" in text or "Pausiert" in text for text in texts)
        assert "Pausiert" in application.tray.toolTip()
    finally:
        application.shut_down()
