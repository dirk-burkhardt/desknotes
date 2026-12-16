"""Reads the notes page through the accessibility interface of Windows.

UI Automation is the interface that screen readers use. Browsers offer the
displayed content there on request. The reader only looks at windows that it
is given, and within them only at the notes page.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass

from desknotes.domain.page_parser import PAGE_ADDRESS, SIGN_IN_ADDRESS, TITLE_CLASS
from desknotes.domain.page_tree import ControlType, Node

_PROPERTY_CONTROL_TYPE = 30003
_PROPERTY_NAME = 30005
_PROPERTY_CLASS_NAME = 30012
_PROPERTY_VALUE = 30045
_PROPERTY_TOGGLE_STATE = 30086
_PATTERN_TEXT = 10014
_ATTRIBUTE_BACKGROUND_COLOR = 40001
_SCOPE_DESCENDANTS = 4
_SCOPE_SUBTREE = 7


@dataclass(frozen=True)
class PageReading:
    """Address and content of the page. The sign-in page has no content."""

    address: str
    document: Node | None


def color_from_windows(value: object) -> str | None:
    """Convert a Windows colour, which is ordered blue, green, red."""
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 0xFFFFFF:
        return None
    return f"#{value & 0xFF:02x}{value >> 8 & 0xFF:02x}{value >> 16 & 0xFF:02x}"


class AccessibilityReader:
    """Client of UI Automation.

    An instance must be created and used in the same thread, which must not be
    the thread of the user interface.
    """

    def __init__(self) -> None:
        sys.coinit_flags = 0  # Multithreaded COM, as recommended for clients.
        import comtypes
        import comtypes.client

        comtypes.client.GetModule("UIAutomationCore.dll")
        from comtypes.gen import UIAutomationClient

        # comtypes raises ValueError if an element has just disappeared.
        self.error_types = (comtypes.COMError, OSError, ValueError)
        self._client = UIAutomationClient
        self._automation = comtypes.client.CreateObject(
            UIAutomationClient.CUIAutomation, interface=UIAutomationClient.IUIAutomation
        )
        self._is_document = self._automation.CreatePropertyCondition(
            _PROPERTY_CONTROL_TYPE, int(ControlType.DOCUMENT)
        )
        self._request = self._automation.CreateCacheRequest()
        for property_id in (
            _PROPERTY_CONTROL_TYPE,
            _PROPERTY_NAME,
            _PROPERTY_CLASS_NAME,
            _PROPERTY_TOGGLE_STATE,
        ):
            self._request.AddProperty(property_id)
        self._request.TreeScope = _SCOPE_SUBTREE
        self._request.TreeFilter = self._automation.RawViewCondition

    def read(self, window: int) -> PageReading | None:
        """Read the page in a window.

        :return: None if the window shows neither the page nor the sign-in
        """
        root = self._automation.ElementFromHandle(window)
        documents = root.FindAll(_SCOPE_DESCENDANTS, self._is_document)
        for index in range(documents.Length if documents else 0):
            document = documents.GetElement(index)
            address = document.GetCurrentPropertyValue(_PROPERTY_VALUE)
            if not isinstance(address, str):
                continue
            if address.startswith(PAGE_ADDRESS):
                tree = self._convert(document.BuildUpdatedCache(self._request))
                return PageReading(address, tree)
            if address.startswith(SIGN_IN_ADDRESS):
                return PageReading(SIGN_IN_ADDRESS, None)
        return None

    def _convert(self, element) -> Node:  # noqa: ANN001
        """Copy a cached element and its descendants."""
        control_type = element.GetCachedPropertyValue(_PROPERTY_CONTROL_TYPE) or 0
        name = element.GetCachedPropertyValue(_PROPERTY_NAME)
        classes = element.GetCachedPropertyValue(_PROPERTY_CLASS_NAME)
        node = Node(
            control_type=int(control_type),
            name=name if isinstance(name, str) else "",
            classes=frozenset(classes.split()) if isinstance(classes, str) else frozenset(),
        )
        if control_type == ControlType.CHECKBOX:
            node.is_checked = element.GetCachedPropertyValue(_PROPERTY_TOGGLE_STATE) == 1
        if TITLE_CLASS in node.classes:
            node.background = self._read_background(element)
        children = element.GetCachedChildren()
        if children:
            node.children = [
                self._convert(children.GetElement(index)) for index in range(children.Length)
            ]
        return node

    def _read_background(self, element) -> str | None:  # noqa: ANN001
        """Return the colour behind a text, if the browser provides it."""
        try:
            pattern = element.GetCurrentPattern(_PATTERN_TEXT)
            if not pattern:
                return None
            text = pattern.QueryInterface(self._client.IUIAutomationTextPattern)
            return color_from_windows(
                text.DocumentRange.GetAttributeValue(_ATTRIBUTE_BACKGROUND_COLOR)
            )
        except self.error_types:
            return None  # The colour is a decoration and must not stop the reading.
