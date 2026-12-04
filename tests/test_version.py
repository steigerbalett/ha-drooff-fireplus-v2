"""The version scheme: Home Assistant and HACS must see every new version as an update."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from awesomeversion import AwesomeVersion

MANIFEST = Path(__file__).parents[1] / "custom_components" / "drooff_fireplus_v2" / "manifest.json"


def test_manifest_version_scheme() -> None:
    """Releases are 2.0.11, betas 2.0.11-beta.1 (not 2.0.11b1)."""
    version = json.loads(MANIFEST.read_text(encoding="utf-8"))["version"]
    assert re.fullmatch(r"\d+\.\d+\.\d+(-(alpha|beta|rc)\.\d+)?", version), version


@pytest.mark.parametrize(
    ("newer", "older"),
    [
        ("v2.0.11-beta.1", "v2.0.10"),
        ("v2.0.11-beta.2", "v2.0.11-beta.1"),
        ("v2.0.11-beta.10", "v2.0.11-beta.9"),
        ("v2.0.11-rc.1", "v2.0.11-beta.3"),
        ("v2.0.11", "v2.0.11-beta.2"),
        ("v2.0.11", "v2.0.10b3"),
    ],
)
def test_updates_are_shown(newer: str, older: str) -> None:
    """Like the update entity of Home Assistant, the newer version must compare as newer."""
    assert AwesomeVersion(newer) > AwesomeVersion(older)
    assert not AwesomeVersion(older) > AwesomeVersion(newer)
