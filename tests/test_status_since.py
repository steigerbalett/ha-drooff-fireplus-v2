"""Tests for the operation status kept across restarts, used by the blueprint after a restart."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING
from unittest.mock import patch

import pytest
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.drooff_fireplus_v2.api import FireplusApiClientCommunicationError
from custom_components.drooff_fireplus_v2.const import DOMAIN

from .conftest import mock_fireplus, setup_integration
from .test_controls import panel
from .test_door_and_filter import refresh
from .test_entities import entity_id

if TYPE_CHECKING:
    from freezegun.api import FrozenDateTimeFactory
    from homeassistant.core import HomeAssistant
    from pytest_homeassistant_custom_component.common import MockConfigEntry
    from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker


def store(hass_storage: dict, config_entry: MockConfigEntry, data: dict) -> None:
    """Store an operation status as if Home Assistant ran before."""
    key = f"{DOMAIN}.{config_entry.entry_id}.status"
    hass_storage[key] = {"version": 1, "key": key, "data": data}


@pytest.mark.usefixtures("freezer")
async def test_first_start(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    hass_storage: dict,
) -> None:
    """Without a stored status the status holds since the first answer, no interruption is known."""
    mock_fireplus(aioclient_mock, panel=panel(i8="Gelb"))
    await setup_integration(hass, config_entry)
    state = hass.states.get(entity_id(hass, config_entry, "sensor.operation_status"))
    assert state.state == "wood_required"
    assert state.attributes["status_since"] == dt_util.utcnow()
    assert state.attributes["previous_status"] is None
    assert state.attributes["interrupted_at"] is None
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    stored = hass_storage[f"{DOMAIN}.{config_entry.entry_id}.status"]["data"]
    assert stored["status"] == "wood_required"


async def test_same_status_after_a_restart(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry, hass_storage: dict
) -> None:
    """The same status as before the restart keeps its time, the interruption is when the fire+ was last seen."""
    since = dt_util.utcnow() - timedelta(minutes=10)
    seen = dt_util.utcnow() - timedelta(minutes=2)
    store(
        hass_storage,
        config_entry,
        {"status": "wood_required", "since": since.isoformat(), "previous": "regular", "last_seen": seen.isoformat()},
    )
    mock_fireplus(aioclient_mock, panel=panel(i8="Gelb"))
    await setup_integration(hass, config_entry)
    state = hass.states.get(entity_id(hass, config_entry, "sensor.operation_status"))
    assert state.attributes["status_since"] == since
    assert state.attributes["previous_status"] == "regular"
    assert state.attributes["interrupted_at"] == seen


@pytest.mark.usefixtures("freezer")
async def test_other_status_after_a_restart(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    hass_storage: dict,
) -> None:
    """A status that changed while Home Assistant was stopped holds since the first answer."""
    since = dt_util.utcnow() - timedelta(minutes=10)
    store(
        hass_storage,
        config_entry,
        {
            "status": "wood_urgently_required",
            "since": since.isoformat(),
            "previous": "wood_required",
            "last_seen": since.isoformat(),
        },
    )
    mock_fireplus(aioclient_mock, panel=panel(i8="Gelb"))
    await setup_integration(hass, config_entry)
    state = hass.states.get(entity_id(hass, config_entry, "sensor.operation_status"))
    assert state.attributes["status_since"] == dt_util.utcnow()
    assert state.attributes["previous_status"] == "wood_urgently_required"


async def test_lost_connection(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """After a lost connection the interruption is the last answer before it, the status keeps its time."""
    mock_fireplus(aioclient_mock, panel=panel(i8="Gelb"))
    await setup_integration(hass, config_entry)
    status = entity_id(hass, config_entry, "sensor.operation_status")
    since = dt_util.utcnow()
    freezer.tick(timedelta(minutes=1))
    await refresh(hass, aioclient_mock, config_entry, panel(i8="Gelb"))
    seen = dt_util.utcnow()
    freezer.tick(timedelta(minutes=1))
    coordinator = config_entry.runtime_data.coordinator
    with (
        patch.object(
            config_entry.runtime_data.client, "async_get_data", side_effect=FireplusApiClientCommunicationError("x")
        ),
        patch("asyncio.sleep"),
    ):
        await coordinator.async_refresh()
    assert hass.states.get(status).state == "unavailable"
    freezer.tick(timedelta(minutes=1))
    await refresh(hass, aioclient_mock, config_entry, panel(i8="Gelb"))
    state = hass.states.get(status)
    assert state.state == "wood_required"
    assert state.attributes["status_since"] == since
    assert state.attributes["interrupted_at"] == seen


@pytest.mark.usefixtures("freezer")
async def test_status_is_saved_on_unload(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    hass_storage: dict,
) -> None:
    """Unloading writes when the fire+ was last seen."""
    mock_fireplus(aioclient_mock, panel=panel(i8="Gelb"))
    await setup_integration(hass, config_entry)
    assert await hass.config_entries.async_unload(config_entry.entry_id)
    stored = hass_storage[f"{DOMAIN}.{config_entry.entry_id}.status"]["data"]
    assert stored["last_seen"] == dt_util.utcnow().isoformat()
