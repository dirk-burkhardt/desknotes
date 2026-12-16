"""Tests of files, the browser and the window interface."""

import sys
from pathlib import Path

import pytest

from desknotes.domain.notes import Note
from desknotes.domain.reconciler import PlacedNote
from desknotes.infrastructure import browser, storage, windows_desktop
from desknotes.infrastructure.accessibility import color_from_windows

def test_settings_ignore_invalid_values(data_directory):
    (data_directory / "settings.json").write_text('{"label": "  ", "browser": 5, "x": 1}')
    assert storage.Settings.load() == storage.Settings()


def test_damaged_files_do_not_stop_the_program(data_directory):
    (data_directory / "layout.json").write_text('[{"id": 1}, {"note": {}}, 7, {"id": "a"')
    assert storage.LayoutStore().notes == []


def test_layout_is_restored_and_cleaned():
    store = storage.LayoutStore()
    store.notes = [PlacedNote("a", Note("A"))]
    store.geometries = {"a": (1, 2, 300, 200), "removed": (0, 0, 1, 1)}
    store.save()
    restored = storage.LayoutStore()
    assert restored.notes == store.notes
    assert restored.geometries == {"a": (1, 2, 300, 200)}


def test_writing_leaves_no_temporary_files(data_directory):
    storage.write_json(data_directory / "x.json", {"ä": 1})
    assert [path.name for path in data_directory.iterdir()] == ["x.json"]


def test_label_is_encoded_in_the_address():
    assert browser.label_url("Mein Tag/Büro") == (
        "https://keep.google.com/#label/Mein%20Tag%2FB%C3%BCro"
    )


def test_browser_choice():
    installed = {"chrome": Path("chrome.exe")}
    assert browser.find_browser("auto", installed.get) == Path("chrome.exe")
    with pytest.raises(browser.BrowserNotFound):
        browser.find_browser("edge", installed.get)
    both = {"edge": Path("msedge.exe"), "chrome": Path("chrome.exe")}
    assert browser.find_browser("auto", both.get, lambda: None) == both["edge"]
    assert browser.find_browser("auto", both.get, lambda: "chrome") == both["chrome"]
    assert browser.browser_of_program_id("ChromeHTML") == "chrome"
    assert browser.browser_of_program_id("FirefoxURL-308046B0AF4A39CB") is None


def test_windows_colours_are_converted():
    assert color_from_windows(0xA8AFFA) == "#faafa8"
    assert color_from_windows(object()) is None
    assert color_from_windows(-1) is None


def test_window_order():
    assert windows_desktop.first_in_order([5, 3, 8], 8, 3) == 3
    assert windows_desktop.first_in_order([5], 8, 3) is None


@pytest.mark.skipif(sys.platform != "win32", reason="requires Windows")
def test_windows_interface(qt_application):
    from PySide6.QtWidgets import QWidget

    reference, note = QWidget(), QWidget()
    layer = windows_desktop.DesktopLayer(int(reference.winId()))
    layer.apply(int(note.winId()))
    layer.update([int(note.winId())])
    assert isinstance(windows_desktop.browser_windows(), set)
    note.setWindowTitle("Titel")
    assert windows_desktop.window_title(int(note.winId())) == "Titel"


@pytest.mark.skipif(sys.platform != "win32", reason="requires Windows")
def test_accessibility_interface(qt_application):
    from concurrent.futures import ThreadPoolExecutor

    from PySide6.QtWidgets import QWidget

    from desknotes.infrastructure.accessibility import AccessibilityReader

    window = QWidget()
    handle = int(window.winId())
    with ThreadPoolExecutor(1) as thread:
        assert thread.submit(lambda: AccessibilityReader().read(handle)).result(30) is None
