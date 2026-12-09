"""Contract tests for the shared language table.

`app/languages.py` is imported by both the Flask handlers and the front-end
payloads, so a change here silently desynchronises the picker from the
`language_code` sent to the Live API.

`app/__init__.py` imports Flask and google-genai, so this module is loaded
directly from its path — that keeps the tests runnable with pytest alone.
"""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

LANGUAGES_PATH = Path(__file__).resolve().parents[1] / "app" / "languages.py"
_SPEC = importlib.util.spec_from_file_location("app_languages", LANGUAGES_PATH)
assert _SPEC is not None and _SPEC.loader is not None
languages = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(languages)

LANGUAGES = languages.LANGUAGES
label_of = languages.label_of

# auto-detection plus the languages the UI offers as explicit targets
AUTO_CODE = "auto"
EXPECTED_TARGETS = 16

# BCP 47 in the forms this app uses: `en`, `ja`, `zh-TW`, `zh-CN`.
BCP47 = re.compile(r"^[a-z]{2,3}(-[A-Z]{2})?$")


def test_auto_detect_is_first_and_unique() -> None:
    assert LANGUAGES[0]["code"] == AUTO_CODE
    assert [entry["code"] for entry in LANGUAGES].count(AUTO_CODE) == 1


def test_target_language_count_matches_readme_claim() -> None:
    targets = [entry for entry in LANGUAGES if entry["code"] != AUTO_CODE]
    assert len(targets) == EXPECTED_TARGETS


def test_codes_are_unique_and_well_formed() -> None:
    codes = [entry["code"] for entry in LANGUAGES]
    assert len(codes) == len(set(codes)), "duplicate language code"

    # `auto` is the app's sentinel for server-side detection, not a language tag.
    malformed = [code for code in codes if code != AUTO_CODE and not BCP47.match(code)]
    assert not malformed, f"codes are not BCP 47 shaped: {malformed}"


def test_every_entry_has_non_empty_labels() -> None:
    for entry in LANGUAGES:
        code = entry["code"]
        assert set(entry) == {"code", "label", "native"}, f"{code}: unexpected keys"
        for field in ("label", "native"):
            value = entry[field]
            assert isinstance(value, str), f"{code}.{field} is not a string"
            assert value.strip() == value, f"{code}.{field} has surrounding whitespace"
            assert value, f"{code}.{field} is empty"


def test_labels_are_distinct() -> None:
    labels = [entry["label"] for entry in LANGUAGES]
    assert len(labels) == len(set(labels)), "two languages share a display label"


@pytest.mark.parametrize("entry", LANGUAGES, ids=lambda entry: entry["code"])
def test_label_of_returns_own_label(entry: dict[str, str]) -> None:
    assert label_of(entry["code"]) == entry["label"]


def test_label_of_falls_back_to_the_code() -> None:
    assert label_of("xx-YY") == "xx-YY"
