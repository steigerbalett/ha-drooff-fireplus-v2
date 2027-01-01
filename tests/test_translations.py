"""Tests for the translations of the integration and of the dashboard card."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

from custom_components.drooff_fireplus_v2.api import _OPERATION_STATUS_LOOKUP

ROOT = Path(__file__).parent.parent
COMPONENT = ROOT / "custom_components" / "drooff_fireplus_v2"
CARD = COMPONENT / "frontend" / "drooff-fireplus-card.js"
CARD_TEXTS = COMPONENT / "frontend" / "i18n"
LANGUAGES = sorted(path.stem for path in (COMPONENT / "translations").glob("*.json"))
CARD_LANGUAGES = sorted(path.stem for path in CARD_TEXTS.glob("*.json"))


def keys(data: dict, prefix: str = "") -> set[str]:
    """Return the dotted keys of a translation file."""
    result = set()
    for key, value in data.items():
        if isinstance(value, dict):
            result |= keys(value, f"{prefix}{key}.")
        else:
            result.add(f"{prefix}{key}")
    return result


def placeholders(text: str) -> set[str]:
    """Return the placeholders like {host} of a text."""
    return {part.split("}")[0] for part in text.split("{")[1:]}


def lookup(data: dict, key: str) -> str:
    """Return the text of a dotted key."""
    for part in key.split("."):
        data = data[part]
    return data


def load(path: Path) -> dict:
    """Read a JSON file."""
    return json.loads(path.read_text(encoding="utf-8"))


def compare(reference: dict, translation: dict) -> None:
    """Check for the same keys, the same placeholders and no empty text."""
    assert sorted(keys(reference) - keys(translation)) == [], "missing texts"
    assert sorted(keys(translation) - keys(reference)) == [], "unknown texts"
    for key in keys(reference):
        assert lookup(translation, key).strip(), key
        assert placeholders(lookup(translation, key)) == placeholders(lookup(reference, key)), key


@pytest.mark.parametrize("language", LANGUAGES)
def test_translation_has_every_key(language: str) -> None:
    """Every language translates exactly the texts of strings.json, with the same placeholders."""
    compare(load(COMPONENT / "strings.json"), load(COMPONENT / "translations" / f"{language}.json"))


@pytest.mark.parametrize("language", CARD_LANGUAGES)
def test_card_translation_has_every_key(language: str) -> None:
    """Every language of the card translates exactly the texts of en.json, with the same placeholders."""
    compare(load(CARD_TEXTS / "en.json"), load(CARD_TEXTS / f"{language}.json"))


def test_card_languages() -> None:
    """The card offers exactly the languages it has a file for."""
    card = CARD.read_text(encoding="utf-8")
    names = card[card.index("const LANG_NAMES = {") :]
    names = names[: names.index("};")]
    assert sorted(re.findall(r'^  (\w+): "[^"]+",$', names, re.MULTILINE)) == CARD_LANGUAGES


def test_card_english_is_built_in() -> None:
    """The English texts in the card, shown when a language can not be loaded, are those of en.json."""
    card = CARD.read_text(encoding="utf-8")
    texts, _ = json.JSONDecoder().raw_decode(card, card.index("const I18N_EN = {") + len("const I18N_EN = "))
    assert texts == load(CARD_TEXTS / "en.json")


@pytest.mark.parametrize(("name", "language"), [("translations-template", "en"), ("translations-example-de", "de")])
def test_examples_for_own_translations(name: str, language: str) -> None:
    """The examples list the texts of the card."""
    example = yaml.safe_load((ROOT / "docs" / "examples" / f"{name}.yaml").read_text(encoding="utf-8"))
    assert example["translations"] == load(CARD_TEXTS / f"{language}.json")


def test_led_states_are_translated() -> None:
    """The tile has a text for each LED status the integration knows."""
    card = CARD.read_text(encoding="utf-8")
    table = card[card.index("const LED_STATE = {") :]
    states = dict(re.findall(r'^  "?([\w ]+?)"?: "(\w+)",$', table[: table.index("};")], re.MULTILINE))
    assert set(states) == set(_OPERATION_STATUS_LOOKUP)
    assert set(states.values()) == set(load(CARD_TEXTS / "en.json")["led_states"])
