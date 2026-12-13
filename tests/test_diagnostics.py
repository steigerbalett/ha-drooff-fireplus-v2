"""Tests for the diagnostics."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pytest_homeassistant_custom_component.components.diagnostics import get_diagnostics_for_config_entry

from .conftest import PANEL_V2_4, mock_fireplus, setup_integration

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from pytest_homeassistant_custom_component.common import MockConfigEntry
    from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker
    from pytest_homeassistant_custom_component.typing import ClientSessionGenerator


async def test_diagnostics(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
) -> None:
    """Diagnostics contain the values without host and serial number."""
    mock_fireplus(aioclient_mock)
    await setup_integration(hass, config_entry)
    diagnostics = await get_diagnostics_for_config_entry(hass, hass_client, config_entry)
    assert diagnostics["entry"]["data"]["host"] == "**REDACTED**"
    assert diagnostics["entry"]["unique_id"] == "**REDACTED**"
    assert diagnostics["data"]["serial_number"] == "**REDACTED**"
    assert diagnostics["data"]["temperature"] == 520
    assert diagnostics["data"]["operation_status"] == "REGULAR"
    assert len(diagnostics["raw_responses"]) == 2
    assert "ABC123" not in str(diagnostics)
    # read for the notices about postponed or failed updates, also with its sensors disabled
    assert diagnostics["update_status"]["result"] == "NO_UPDATES"


async def test_status_history(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
) -> None:
    """The diagnostics list the changes of the LED status with the values at that moment."""
    mock_fireplus(aioclient_mock)
    await setup_integration(hass, config_entry)
    coordinator = config_entry.runtime_data.coordinator
    panel = list(PANEL_V2_4)
    for led in ("Gelb", "Gelb", "Gelb blinkt"):
        panel[8] = led
        aioclient_mock.clear_requests()
        mock_fireplus(aioclient_mock, panel=panel)
        await coordinator.async_refresh()
    diagnostics = await get_diagnostics_for_config_entry(hass, hass_client, config_entry)
    history = diagnostics["status_history"]
    assert [entry["led_status"] for entry in history] == ["Gruen", "Gelb", "Gelb blinkt"]
    assert [entry["operation_status"] for entry in history] == ["REGULAR", "WOOD_REQUIRED", "WOOD_URGENTLY_REQUIRED"]
    assert history[-1]["temperature"] == 520
    assert history[-1]["door_open"] is False
    assert "Gelb blinkt" in history[-1]["panel"]
