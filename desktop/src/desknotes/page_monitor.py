"""Reads the notes page regularly in the background."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from typing import Protocol

from PySide6.QtCore import QThread, Signal

from desknotes.domain.notes import Snapshot
from desknotes.domain.page_parser import find_cards, label_of_view, parse_page
from desknotes.domain.page_tree import describe_structure
from desknotes.domain.sync_policy import PageState, SyncPolicy
from desknotes.infrastructure import storage
from desknotes.infrastructure.accessibility import AccessibilityReader, PageReading

INTERVAL_SECONDS = 2.0

_log = logging.getLogger(__name__)


class PageReader(Protocol):
    """The part of the accessibility reader that the monitor needs."""

    error_types: tuple[type[Exception], ...]

    def read(self, window: int) -> PageReading | None:
        """Read the page in a window."""


class PageMonitor(QThread):
    """Thread that delivers the notes and the state of the page."""

    # Both signals carry Python objects to the thread of the user interface.
    snapshot_received = Signal(object)
    state_changed = Signal(object)

    def __init__(
        self,
        label: str,
        find_window: Callable[[], int | None],
        create_reader: Callable[[], PageReader] = AccessibilityReader,
    ) -> None:
        """Prepare the monitor.

        :param label: label of the notes to deliver
        :param find_window: returns the window of the page, if it is open.
            It is called in the thread of the monitor.
        :param create_reader: creates the reader within the thread
        """
        super().__init__()
        self._label = label
        self._find_window = find_window
        self._create_reader = create_reader
        self._stop_requested = threading.Event()
        self._reported_state: PageState | None = None
        self._last_structure = ""

    def set_label(self, label: str) -> None:
        """Deliver the notes of a different label from now on."""
        self._label = label

    def stop(self) -> None:
        """End the thread and wait for it."""
        self._stop_requested.set()
        self.wait()

    def run(self) -> None:
        """Read the page until the monitor is stopped."""
        try:
            reader = self._create_reader()
        except Exception:
            # Without the interface the program still shows the last notes.
            _log.exception("The accessibility interface is not available")
            self._report(PageState.LOADING)
            return
        label = self._label
        policy = SyncPolicy(label)
        while not self._stop_requested.wait(INTERVAL_SECONDS):
            if label != self._label:
                label = self._label
                policy = SyncPolicy(label)
            snapshot = self._read_once(reader, policy, label)
            if label != self._label:
                continue
            if snapshot:
                self.snapshot_received.emit(snapshot)
            self._report(policy.state)

    def _read_once(self, reader: PageReader, policy: SyncPolicy, label: str) -> Snapshot | None:
        """Read the page and return a snapshot if the notes have changed."""
        window = self._find_window()
        if window is None:
            policy.interrupt(PageState.NOT_OPEN)
            return None
        try:
            reading = reader.read(window)
        except reader.error_types:
            reading = None  # Windows can disappear at any time.
        except Exception:
            _log.exception("The page could not be read")  # Keeps the thread alive.
            reading = None
        if reading is None:
            policy.interrupt(PageState.LOADING)
            return None
        if reading.document is None:
            policy.interrupt(PageState.SIGN_IN)
            return None
        self._store_structure(reading)
        content = parse_page(reading.document, label)
        return policy.observe(label_of_view(reading.address), content, time.monotonic())

    def _store_structure(self, reading: PageReading) -> None:
        """Keep a content-free description of the cards for troubleshooting."""
        cards = find_cards(reading.document)
        structure = describe_structure(cards or [reading.document])
        if structure != self._last_structure:
            self._last_structure = structure
            try:
                storage.save_diagnosis(structure)
            except OSError:
                _log.warning("The diagnosis could not be stored")

    def _report(self, state: PageState) -> None:
        """Announce a state once."""
        if state is not self._reported_state:
            self._reported_state = state
            self.state_changed.emit(state)
