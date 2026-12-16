"""Tests of reading the page, from the accessibility tree to the desktop.

The trees rebuild the structure that was measured on the real page in
December 2026.
"""

import pytest

from desknotes.domain.notes import ChecklistItem, Note
from desknotes.domain.page_parser import PageContent, label_of_view, parse_page
from desknotes.domain.page_tree import ControlType, Node, describe_structure
from desknotes.domain.problems import Problem, find_problem
from desknotes.domain.sync_policy import PageState, SyncPolicy
from desknotes.infrastructure.accessibility import PageReading

GROUP = 50026
EDIT = 50004
VIEW = "https://keep.google.com/#label/Desktop"


def node(control_type, classes="", *children, name="", checked=False, background=None):
    return Node(
        int(control_type), name, frozenset(classes.split()), checked, background, list(children)
    )


def text(content):
    return node(ControlType.TEXT, name=content)


def button(name, *children):
    return node(ControlType.BUTTON, "Q0hgme-LgbsSe", *children, name=name)


def chip(label):
    return node(
        GROUP,
        "Q0hgme-XPtOyb XPtOyb-di8rgd-Bz112c notranslate",
        button(label, node(GROUP, "XPtOyb-fmcmS", text(label))),
    )


def item(content, checked):
    row = node(
        GROUP,
        "rymPhb-ibnC6b-bVEB4e-sM5MNb",
        node(GROUP, "bVEB4e-MPu53c-haAclf", node(ControlType.CHECKBOX, "x", checked=checked)),
        node(GROUP, "rymPhb-ibnC6b-bVEB4e-ij8cu", *([text(content)] if content else [])),
    )
    return node(GROUP, "bVEB4e-rymPhb-ibnC6b", row)


def card(title, *content, labels=("Desktop",), background=None):
    return node(
        GROUP,
        "IZ65Hb-n0tgWb IZ65Hb-WsjYwc-nUpftc RNfche",
        button("Notiz auswählen"),
        node(
            GROUP,
            "IZ65Hb-TBnied",
            node(
                GROUP,
                "IZ65Hb-s2gQvd",
                node(ControlType.TOOLBAR, "IZ65Hb-ma6Yeb-INgbqf", button("Anpinnen")),
                node(GROUP, "IZ65Hb-HiaYvf-neVct"),
                node(EDIT, "vIzZGf-r4nke-YPqjbf", text(title), background=background),
                *content,
                node(GROUP, "IZ65Hb-jfdpUb", *(chip(label) for label in labels)),
            ),
            node(GROUP, "IZ65Hb-nK2kYb", node(ControlType.TOOLBAR, "", button("Archivieren"))),
        ),
    )


def page(*cards):
    composer = node(GROUP, "IZ65Hb-n0tgWb di8rgd-r4nke", text("Notiz schreiben"))
    return node(ControlType.DOCUMENT, "", composer, *cards)


def read(*cards):
    return parse_page(page(*cards), "desktop")


def test_checklist_is_read_without_the_heading_of_completed_items():
    content = read(
        card(
            "Todo",
            item("Mail", False),
            button("2 abgeschlossene Einträge", text("2 abgeschlossene Einträge")),
            item("Anruf", True),
            item("", False),
            background="#faafa8",
        )
    )
    items = (ChecklistItem("Mail", False), ChecklistItem("Anruf", True))
    assert content == PageContent(1, True, (Note("Todo", "", items, "#faafa8"),))


def test_text_is_read_with_paragraphs_and_formatted_parts():
    paragraph = node(GROUP, "", text("Brot und "), text("Käse "))
    assert read(card("Einkauf", text("Erste Zeile"), paragraph)).notes == (
        Note("Einkauf", "Erste Zeile\nBrot und Käse"),
    )


def test_notes_without_the_label_never_reach_the_desktop():
    content = read(card("Privat", labels=()), card("Beruf", labels=("Beruflich",)), card("A"))
    assert [note.title for note in content.notes] == ["A"]
    assert content.card_count == 3


def test_hidden_labels_are_accepted_if_the_card_counts_them():
    overflow = card("A", labels=("Beruflich",))
    overflow.find("IZ65Hb-jfdpUb").children.append(text("+2"))
    assert [note.title for note in read(overflow).notes] == ["A"]


def test_unknown_structure_is_noticed():
    assert not read(node(GROUP, "IZ65Hb-n0tgWb RNfche", text("neu"))).is_recognised


@pytest.mark.parametrize(
    ("address", "label"),
    [
        ("https://keep.google.com/u/0/#label/Mein%20Tag", "Mein Tag"),
        ("https://keep.google.com/#home", None),
        ("https://keep.google.com/#NOTE/1", None),
        ("https://example.org/#label/Desktop", None),
    ],
)
def test_view_is_recognised_by_its_address(address, label):
    assert label_of_view(address) == label


def test_structure_contains_no_content():
    structure = describe_structure([card("Geheim", item("Privat", True), labels=("Intern",))])
    assert "checked=True" in structure and "(text: 6)" in structure
    assert not any(word in structure for word in ("Geheim", "Privat", "Intern", "Archiv"))


def content(*titles):
    return PageContent(len(titles), True, tuple(Note(title) for title in titles))


def test_notes_are_accepted_once_two_readings_agree():
    policy = SyncPolicy("Desktop")
    assert policy.observe("desktop", content("A"), 0) is None
    assert policy.observe("desktop", content("A", "B"), 2) is None
    assert policy.observe("desktop", content("A", "B"), 4).notes == (Note("A"), Note("B"))
    assert policy.observe("desktop", content("A", "B"), 6) is None
    assert policy.state is PageState.SYNCED


def test_empty_view_is_accepted_only_after_confirmation():
    policy = SyncPolicy("Desktop")
    assert policy.observe("Desktop", content(), 0) is None
    assert policy.state is PageState.NO_NOTES
    assert policy.observe("Desktop", content(), 99) is None
    policy.observe("Desktop", content("A"), 100)
    policy.observe("Desktop", content("A"), 102)
    assert policy.observe("Desktop", content(), 104) is None
    assert policy.observe("Desktop", content(), 111).notes == ()


def test_reloading_the_page_does_not_remove_notes():
    policy = SyncPolicy("Desktop")
    policy.observe("Desktop", content("A"), 0)
    policy.observe("Desktop", content("A"), 2)
    policy.interrupt(PageState.LOADING)
    for now in (10, 20, 30):
        assert policy.observe("Desktop", content(), now) is None


def test_other_views_pause_the_transfer():
    policy = SyncPolicy("Desktop")
    for now in range(5):
        assert policy.observe(None, content("A"), now) is None
    assert policy.state is PageState.OTHER_VIEW


@pytest.mark.parametrize(
    ("state", "duration", "has_notes", "problem"),
    [
        (PageState.SYNCED, 999, False, None),
        (PageState.NOT_OPEN, 999, False, None),
        (PageState.SIGN_IN, 9, False, None),
        (PageState.SIGN_IN, 10, False, Problem.SIGN_IN),
        (PageState.LOADING, 60, False, Problem.NOT_READABLE),
        (PageState.NO_NOTES, 15, True, Problem.NO_NOTES),
        (PageState.OTHER_VIEW, 999, True, None),
        (PageState.OTHER_VIEW, 15, False, Problem.OTHER_VIEW),
    ],
)
def test_problems_are_reported_after_some_time(state, duration, has_notes, problem):
    assert find_problem(state, 100, 100 + duration, has_notes) is problem


class FakeReader:
    """Delivers prepared readings instead of those of a browser."""

    error_types = (OSError,)
    result = None

    def read(self, window):
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


def test_program_follows_the_page(qt_application, monkeypatch, data_directory):
    from PySide6.QtTest import QTest

    from desknotes import page_monitor
    from desknotes.app import Application
    from desknotes.infrastructure.storage import Settings
    from desknotes.notes_page import NotesPage

    def wait_for(condition):
        for _ in range(150):
            if condition():
                return
            QTest.qWait(20)
        pytest.fail("The expected state was not reached")

    monkeypatch.setattr(page_monitor, "INTERVAL_SECONDS", 0.02)
    monkeypatch.setattr(NotesPage, "current_window", lambda self: 1)
    Settings(open_on_start=False).save()
    reader = FakeReader()
    reader.result = PageReading("https://accounts.google.com/", None)
    application = Application(lambda: reader)
    try:
        wait_for(lambda: application._state is PageState.SIGN_IN)
        assert application.board.hint is None
        application._state_since -= 60
        application.check_problem()
        assert application.board.hint is not None

        reader.result = PageReading(VIEW, page(card("A", item("Test", False)), card("B")))
        wait_for(lambda: len(application.board.windows) == 2)
        assert application.board.hint is None
        assert "Test" not in (data_directory / "diagnosis.txt").read_text("utf-8")

        reader.result = RuntimeError("unexpected")
        wait_for(lambda: application._state is PageState.LOADING)
        reader.result = PageReading(VIEW, page(card("A"), card("B")))
        wait_for(lambda: application._state is PageState.SYNCED)

        reader.result = OSError("window closed")
        wait_for(lambda: application._state is PageState.LOADING)
        assert len(application.board.windows) == 2
    finally:
        application.shut_down()
