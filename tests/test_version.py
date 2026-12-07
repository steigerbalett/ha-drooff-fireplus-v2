"""The version scheme: Home Assistant and HACS must see every new version as an update."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from awesomeversion import AwesomeVersion

MANIFEST = Path(__file__).parents[1] / "custom_components" / "drooff_fireplus_v2" / "manifest.json"


def test_manifest_version_scheme() -> None:
    """Like Home Assistant: year.month.number (2026.12.0), betas 2026.12.1-beta.1 (not 2026.12.1b1)."""
    version = json.loads(MANIFEST.read_text(encoding="utf-8"))["version"]
    assert re.fullmatch(r"20\d\d\.(1[0-2]|[1-9])\.\d+(-(alpha|beta|rc)\.\d+)?", version), version


@pytest.mark.parametrize(
    ("newer", "older"),
    [
        ("v2.0.11-beta.1", "v2.0.10"),
        ("v2.0.11-beta.2", "v2.0.11-beta.1"),
        ("v2.0.11-beta.10", "v2.0.11-beta.9"),
        ("v2.0.11-rc.1", "v2.0.11-beta.3"),
        ("v2.0.11", "v2.0.11-beta.2"),
        ("v2.0.11", "v2.0.10b3"),
        # Change to the Home Assistant scheme: newer than every 2.0.x
        ("v2026.12.0", "v2.0.11"),
        ("v2026.12.0", "v2.0.12-beta.1"),
        ("v2026.12.0", "v2.1.0"),
        ("v2026.12.0", "v2.0.10b3"),
        ("v2026.12.1-beta.1", "v2026.12.0"),
        ("v2026.12.1", "v2026.12.1-beta.1"),
        ("v2026.12.10", "v2026.12.10-beta.2"),
        ("v2026.12.10-beta.2", "v2026.12.10-beta.1"),
        ("v2026.12.10", "v2026.12.9"),
        ("v2027.1.0", "v2026.12.12"),
    ],
)
def test_updates_are_shown(newer: str, older: str) -> None:
    """Like the update entity of Home Assistant, the newer version must compare as newer."""
    assert AwesomeVersion(newer) > AwesomeVersion(older)
    assert not AwesomeVersion(older) > AwesomeVersion(newer)
