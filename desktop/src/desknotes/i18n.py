"""Texts of the user interface in the supported languages.

Each language is a JSON file in ``locales``. A new language needs a new file
with the same keys and an entry in ``LANGUAGES``.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from functools import cache
from importlib.resources import files

DEFAULT_LANGUAGE = "en"
LANGUAGES = ("en", "de")

_current_language = DEFAULT_LANGUAGE


@cache
def load_texts(language: str) -> dict[str, str]:
    """Return all texts of a language."""
    resource = files("desknotes").joinpath("locales", f"{language}.json")
    return json.loads(resource.read_text(encoding="utf-8"))


def choose_language(preference: str, system_languages: Iterable[str]) -> str:
    """Return the language to use.

    :param preference: language chosen by the user, or an empty text
    :param system_languages: languages of the system in order of preference,
        for example ``["de-DE", "en-US"]``. Only the first one counts,
        because it is the language in which the system itself is displayed.
    """
    if preference in LANGUAGES:
        return preference
    system_language = next(iter(system_languages), "")
    code = system_language.replace("_", "-").split("-")[0].lower()
    return code if code in LANGUAGES else DEFAULT_LANGUAGE


def set_language(language: str) -> None:
    """Use a language for all following texts."""
    global _current_language
    _current_language = language if language in LANGUAGES else DEFAULT_LANGUAGE


def current_language() -> str:
    """Return the code of the language in use."""
    return _current_language


def tr(key: str, **values: str) -> str:
    """Return a text in the current language.

    :param key: name of the text in the language files
    :param values: values for the placeholders of the text
    """
    return load_texts(_current_language)[key].format(**values)
