"""Tests of the desktop notes and the settings dialog."""

import pytest
from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtGui import QColor
from PySide6.QtTest import QTest

from desknotes.domain.notes import ChecklistItem, Note, Snapshot
from desknotes.infrastructure.storage import LayoutStore, Settings
from desknotes.ui import theme
from desknotes.ui.desktop_board import DesktopBoard
from desknotes.ui.placement import find_free_place, is_reachable
from desknotes.ui.settings_dialog import SettingsDialog

SCREEN = QRect(0, 0, 1000, 600)


@pytest.fixture
def board(qt_application):
    return DesktopBoard(LayoutStore(), visible=True)


def test_new_notes_do_not_overlap():
    occupied = []
    for _ in range(6):
        place = find_free_place(QSize(260, 200), SCREEN, occupied)
        assert SCREEN.contains(place)
        assert not any(place.intersects(other) for other in occupied)
        occupied.append(place)


def test_notes_outside_all_screens_are_not_reachable():
    assert is_reachable(QRect(900, 500, 260, 200), [SCREEN])
    assert not is_reachable(QRect(1200, 0, 260, 200), [SCREEN])


def test_board_follows_the_snapshot(board):
    board.apply(Snapshot("Desktop", (Note("A"), Note("B"))))
    assert len(board.windows) == 2
    first_id = next(iter(board.windows))
    board.apply(Snapshot("Desktop", (Note("A", "geändert"),)))
    assert list(board.windows) == [first_id]
    board.apply(Snapshot("Desktop", ()))
    assert board.windows == {}


def test_moved_note_keeps_its_place_after_restart(board):
    board.apply(Snapshot("Desktop", (Note("A"),)))
    window = next(iter(board.windows.values()))
    viewport = window._scroll_area.viewport()
    start = window.pos()
    QTest.mousePress(viewport, Qt.MouseButton.LeftButton, pos=QPoint(20, 20))
    QTest.mouseMove(viewport, QPoint(5, 35))
    QTest.mouseRelease(viewport, Qt.MouseButton.LeftButton, pos=QPoint(5, 35))
    moved = window.geometry()
    assert moved.topLeft() != start
    restarted = DesktopBoard(LayoutStore(), visible=True)
    assert next(iter(restarted.windows.values())).geometry() == moved


def test_double_click_requests_the_page(board):
    board.apply(Snapshot("Desktop", (Note("A"),)))
    requests = []
    board.open_requested.connect(lambda: requests.append(True))
    viewport = next(iter(board.windows.values()))._scroll_area.viewport()
    QTest.mouseDClick(viewport, Qt.MouseButton.LeftButton)
    assert requests == [True]


def test_hidden_board_keeps_new_notes_hidden(board):
    board.set_visible(False)
    board.apply(Snapshot("Desktop", (Note("A", items=(ChecklistItem("B"),)),)))
    assert not next(iter(board.windows.values())).isVisible()
    board.set_visible(True)
    assert next(iter(board.windows.values())).isVisible()


def test_text_is_readable_on_light_and_dark_colours():
    assert theme.ink_color(QColor("#faafa8")).lightness() < 80
    assert theme.ink_color(QColor("#202124")).lightness() > 200


def test_settings_dialog_requires_a_label(qt_application):
    dialog = SettingsDialog(Settings(), starts_with_windows=False)
    dialog.label_field.setText("  ")
    assert not dialog._save_button.isEnabled()
    dialog.label_field.setText(" Büro ")
    assert dialog.result_settings().label == "Büro"

