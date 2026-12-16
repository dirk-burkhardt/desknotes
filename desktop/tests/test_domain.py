"""Tests of validation and of recognising edited notes."""

from itertools import count

import pytest

from desknotes.domain.notes import InvalidNoteData, Note, Snapshot
from desknotes.domain.reconciler import PlacedNote, reconcile


def _reconcile(previous, current):
    numbers = count(1)
    result = reconcile(previous, current, lambda: f"new{next(numbers)}")
    return [placed.id for placed in result]


def test_snapshot_survives_a_round_trip():
    data = {
        "label": "Heute",
        "notes": [
            {
                "title": "Plan",
                "text": "Ä\nÖ",
                "items": [{"text": "Mail", "checked": True}],
                "color": "#faafa8",
            }
        ],
    }
    assert Snapshot.from_dict(data).to_dict() == data


@pytest.mark.parametrize(
    "data",
    [
        None,
        [],
        {"label": "", "notes": []},
        {"label": "A", "notes": "x"},
        {"label": "A", "notes": [{"title": 1}]},
        {"label": "A", "notes": [{"color": "red; background: url(x)"}]},
        {"label": "A", "notes": [{"items": [{"text": "a", "checked": "yes"}]}]},
        {"label": "A", "notes": [{"text": "x" * 50_001}]},
        {"label": "A", "notes": [{}] * 201},
    ],
)
def test_invalid_data_is_rejected(data):
    with pytest.raises(InvalidNoteData):
        Snapshot.from_dict(data)


def test_reordered_notes_keep_their_place():
    previous = [PlacedNote("a", Note("A")), PlacedNote("b", Note("B"))]
    assert _reconcile(previous, [Note("B"), Note("A")]) == ["b", "a"]


def test_edited_text_with_same_title_keeps_its_place():
    previous = [PlacedNote("a", Note("Plan", "alt"))]
    assert _reconcile(previous, [Note("Plan", "ganz anderer Inhalt")]) == ["a"]


def test_edited_note_without_title_is_found_by_similarity():
    previous = [PlacedNote("a", Note(text="Brot und Milch kaufen"))]
    assert _reconcile(previous, [Note(text="Brot, Käse und Milch kaufen")]) == ["a"]


def test_different_note_receives_a_new_place():
    previous = [PlacedNote("a", Note("Brot"))]
    assert _reconcile(previous, [Note("Steuererklärung 2026")]) == ["new1"]


def test_equal_notes_receive_different_places():
    previous = [PlacedNote("a", Note("X"))]
    assert _reconcile(previous, [Note("X"), Note("X")]) == ["a", "new1"]

