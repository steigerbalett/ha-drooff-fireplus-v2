"""Tests for the wood required blueprint and its installation."""

from __future__ import annotations

import asyncio
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any
from unittest.mock import patch

import pytest
import yaml
from homeassistant.components import persistent_notification
from homeassistant.const import CONF_HOST
from homeassistant.core import CoreState
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed, async_mock_service

from custom_components.drooff_fireplus_v2 import (
    BLUEPRINTS,
    SHIPPED_BLUEPRINTS,
    async_install_blueprints,
    blueprint_store,
)
from custom_components.drooff_fireplus_v2.const import DOMAIN

from .conftest import mock_fireplus, setup_integration
from .test_entities import entity_id

if TYPE_CHECKING:
    from freezegun.api import FrozenDateTimeFactory
    from homeassistant.core import HomeAssistant
    from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

BLUEPRINT = "drooff_fireplus_v2/wood_required_notification.yaml"
STATUS = "sensor.drooff_fire_operation_status"
KEY = "automation/wood_required_notification.yaml"
RIGHT_AWAY = {"hours": 0, "minutes": 0, "seconds": 0}


def installed(hass: HomeAssistant) -> Path:
    """Return the path of the installed blueprint."""
    return Path(hass.config.path("blueprints", "automation", BLUEPRINT))


async def test_blueprint_is_installed_and_updated(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """The blueprint is installed, an unchanged older copy is updated and automations reloaded."""
    mock_fireplus(aioclient_mock)
    await setup_integration(hass, config_entry)
    source = BLUEPRINTS / "automation" / "wood_required_notification.yaml"
    assert installed(hass).read_bytes() == source.read_bytes()

    reloads = async_mock_service(hass, "automation", "reload")
    await async_install_blueprints(hass)
    assert reloads == []

    # an older version the integration installed itself
    old = b"old version"
    installed(hass).write_bytes(old)
    await blueprint_store(hass).async_save({KEY: hashlib.sha256(old).hexdigest()})
    await async_install_blueprints(hass)
    assert installed(hass).read_bytes() == source.read_bytes()
    assert len(reloads) == 1


async def test_changed_blueprint_is_kept(hass: HomeAssistant) -> None:
    """A copy the user changed is neither overwritten at the next start nor by an update."""
    reloads = async_mock_service(hass, "automation", "reload")
    await async_install_blueprints(hass)
    changed = installed(hass).read_text(encoding="utf-8").replace("Holz nachlegen", "Holz holen")
    installed(hass).write_text(changed, encoding="utf-8")

    await async_install_blueprints(hass)
    assert installed(hass).read_text(encoding="utf-8") == changed

    # also when the integration ships a new version
    await blueprint_store(hass).async_save({KEY: "hash of an older version"})
    await async_install_blueprints(hass)
    assert installed(hass).read_text(encoding="utf-8") == changed
    assert reloads == []


@pytest.mark.parametrize("shipped", sorted(SHIPPED_BLUEPRINTS[KEY]))
async def test_unchanged_copy_of_an_earlier_version_is_updated(hass: HomeAssistant, shipped: str) -> None:
    """Copies installed before the hash was stored are updated when they match a shipped version."""
    reloads = async_mock_service(hass, "automation", "reload")
    old = b"shipped by an earlier version"
    installed(hass).parent.mkdir(parents=True, exist_ok=True)
    installed(hass).write_bytes(old)
    with patch.dict(SHIPPED_BLUEPRINTS, {KEY: {shipped, hashlib.sha256(old).hexdigest()}}):
        await async_install_blueprints(hass)
    source = BLUEPRINTS / "automation" / "wood_required_notification.yaml"
    assert installed(hass).read_bytes() == source.read_bytes()
    assert len(reloads) == 1


async def test_unknown_copy_without_hash_is_kept(hass: HomeAssistant) -> None:
    """A copy that matches no shipped version and has no stored hash is treated as changed by the user."""
    installed(hass).parent.mkdir(parents=True, exist_ok=True)
    installed(hass).write_bytes(b"my own version")
    await async_install_blueprints(hass)
    assert installed(hass).read_bytes() == b"my own version"


async def test_deleted_blueprint_is_installed_again(hass: HomeAssistant) -> None:
    """A deleted copy is installed again."""
    await async_install_blueprints(hass)
    installed(hass).unlink()
    await async_install_blueprints(hass)
    assert installed(hass).is_file()


def shown(calls: list[Any]) -> list[dict[str, Any]]:
    """Return title and message of each Home Assistant notification, without its id."""
    return [{key: value for key, value in call.data.items() if key != "data"} for call in calls]


def notify(action: str, **data: Any) -> list[dict[str, Any]]:
    """Return a notify action as the blueprint editor creates it."""
    return [{"action": action, "data": {"title": "{{ title }}", "message": "{{ text }}", **data}}]


async def setup_automation(
    hass: HomeAssistant, inputs: dict[str, Any], *, required: bool = True, default_delay: bool = False
) -> None:
    """Install the blueprint and create an automation from it, by default with "wood required" switched on."""
    if required:
        inputs = {"required_enabled": True, **inputs}
    # most tests check what is sent, so "wood required" notifies right away there
    if not default_delay:
        inputs = {"required_for": RIGHT_AWAY, **inputs}
    await async_install_blueprints(hass)
    hass.states.async_set(STATUS, "regular")
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": {
                "id": "wood",
                "use_blueprint": {"path": BLUEPRINT, "input": {"status_sensor": STATUS, **inputs}},
            }
        },
    )
    await hass.async_block_till_done()


async def settle() -> None:
    """Let the automation run until it waits for a delay (async_block_till_done would wait for the delay too)."""
    for _ in range(50):
        await asyncio.sleep(0)


async def set_status(hass: HomeAssistant, status: str) -> None:
    """Change the operation status."""
    hass.states.async_set(STATUS, status)
    await settle()


async def wait(hass: HomeAssistant, minutes: int) -> None:
    """Let some minutes pass."""
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=minutes, seconds=1))
    await settle()


async def test_default_is_a_home_assistant_notification(hass: HomeAssistant) -> None:
    """By default a Home Assistant notification is created."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {})
    await set_status(hass, "wood_required")
    assert shown(persistent) == [{"title": "Kaminofen", "message": "Bitte Holz nachlegen."}]


async def test_only_urgent_notifies_by_default(hass: HomeAssistant) -> None:
    """Without switching it on, "wood required" stays silent and "wood urgently required" notifies."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {}, required=False)
    await set_status(hass, "wood_required")
    await wait(hass, 1)
    assert persistent == []
    await set_status(hass, "wood_urgently_required")
    assert shown(persistent) == [{"title": "Kaminofen", "message": "Dringend Holz nachlegen!"}]


async def test_all_channels_can_be_empty(hass: HomeAssistant, caplog: pytest.LogCaptureFixture) -> None:
    """Every channel is optional."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {"notify_actions": []})
    await set_status(hass, "wood_required")
    await wait(hass, 1)
    assert persistent == []
    assert "Error" not in caplog.text


async def test_pushover_preset_is_off(hass: HomeAssistant) -> None:
    """The preset Pushover action is switched off, the Home Assistant notification is on."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    pushover = async_mock_service(hass, "notify", "pushover")
    await setup_automation(hass, {})
    await set_status(hass, "wood_required")
    assert len(persistent) == 1
    assert pushover == []


def preset(key: str) -> list[dict[str, Any]]:
    """Return the default of an input of the blueprint."""
    loader = type("Loader", (yaml.SafeLoader,), {})
    loader.add_constructor("!input", lambda ldr, node: ldr.construct_scalar(node))
    source = (BLUEPRINTS / "automation" / "wood_required_notification.yaml").read_text(encoding="utf-8")
    blueprint = yaml.load(source, Loader=loader)["blueprint"]  # noqa: S506
    sections = blueprint["input"].values()
    return next(section["input"][key]["default"] for section in sections if key in section.get("input", {}))


@pytest.mark.parametrize(
    ("key", "status", "priority", "sound"),
    [
        ("notify_actions", "wood_required", 0, "pushover"),
        ("urgent_notify_actions", "wood_urgently_required", 1, "siren"),
    ],
)
async def test_pushover_preset_switched_on(
    hass: HomeAssistant, key: str, status: str, priority: int, sound: str
) -> None:
    """Switching the preset Pushover action on sends title, message, priority and sound."""
    pushover = async_mock_service(hass, "notify", "pushover")
    actions = [{**action, "enabled": True} for action in preset(key) if action["action"] == "notify.pushover"]
    await setup_automation(hass, {"urgent_enabled": True, key: actions})
    await set_status(hass, status)
    assert len(pushover) == 1
    assert pushover[0].data["data"] == {"priority": priority, "sound": sound}
    assert pushover[0].data["title"] == "Kaminofen"


@pytest.mark.parametrize(
    "inputs",
    [
        {"notify_actions": [], "alexa_notify_entities": ["notify.kitchen_announce"]},
        {
            "notify_actions": None,
            "custom_actions": None,
            "alexa_notify_entities": ["notify.kitchen_announce"],
            "notify_delay": None,
            "echo_delay": None,
            "custom_delay": None,
            "title": None,
            "message": None,
            "echo_message": None,
        },
    ],
)
async def test_echo_only(hass: HomeAssistant, inputs: dict[str, Any], caplog: pytest.LogCaptureFixture) -> None:
    """Echo alone is enough, also when the editor stores empty inputs as null."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    send_message = async_mock_service(hass, "notify", "send_message")
    await setup_automation(hass, inputs)
    await set_status(hass, "wood_required")
    assert persistent == []
    assert [call.data for call in send_message] == [
        {"entity_id": ["notify.kitchen_announce"], "message": "Bitte Holz nachlegen."}
    ]
    assert "Error" not in caplog.text


async def test_notification_only(hass: HomeAssistant, caplog: pytest.LogCaptureFixture) -> None:
    """A notification alone is enough, Echo stays silent."""
    pushover = async_mock_service(hass, "notify", "pushover")
    alexa = async_mock_service(hass, "notify", "alexa_media")
    send_message = async_mock_service(hass, "notify", "send_message")
    await setup_automation(hass, {"notify_actions": notify("notify.pushover")})
    await set_status(hass, "wood_required")
    assert len(pushover) == 1
    assert alexa == []
    assert send_message == []
    assert "Error" not in caplog.text


async def test_all_channels_once_the_status_held(hass: HomeAssistant) -> None:
    """With "notify when wood required has been shown for", every channel waits until the status held that long."""
    pushover = async_mock_service(hass, "notify", "pushover")
    alexa = async_mock_service(hass, "notify", "send_message")
    lights = async_mock_service(hass, "light", "turn_on")
    await setup_automation(
        hass,
        {
            "required_for": {"minutes": 10},
            "notify_actions": notify("notify.pushover", data={"priority": 1}),
            "alexa_notify_entities": ["notify.echo_dot_wohnzimmer_1_sprechen"],
            "echo_message": "Holz bitte",
            "custom_actions": [{"action": "light.turn_on", "data": {"entity_id": "light.hall", "flash": "short"}}],
        },
    )
    await set_status(hass, "wood_required")
    await wait(hass, 5)
    assert pushover == []
    assert alexa == []
    assert lights == []

    await wait(hass, 10)
    assert pushover[0].data == {"title": "Kaminofen", "message": "Bitte Holz nachlegen.", "data": {"priority": 1}}
    assert alexa[0].data == {"entity_id": ["notify.echo_dot_wohnzimmer_1_sprechen"], "message": "Holz bitte"}
    assert len(lights) == 1


async def test_held_time_starts_again(hass: HomeAssistant) -> None:
    """A short change of the status starts the time again."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {"required_for": {"minutes": 10}})
    await set_status(hass, "wood_required")
    await wait(hass, 6)
    await set_status(hass, "regular")
    await set_status(hass, "wood_required")
    await wait(hass, 6)
    assert persistent == []
    await wait(hass, 11)
    assert len(persistent) == 1


@pytest.mark.parametrize("old", ["notify_delay", "echo_delay", "custom_delay", "urgent_notify_delay"])
async def test_delays_of_older_versions_are_ignored(hass: HomeAssistant, old: str) -> None:
    """Automations from 2.0.8 and earlier still have the delays of each channel, they are ignored."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {old: {"minutes": 10}})
    await set_status(hass, "wood_urgently_required")
    assert len(persistent) == 1


async def test_urgent_uses_normal_actions_until_enabled(hass: HomeAssistant) -> None:
    """Without own urgent actions, the actions for wood required are used with the urgent text."""
    pushover = async_mock_service(hass, "notify", "pushover")
    await setup_automation(
        hass, {"notify_actions": notify("notify.pushover"), "urgent_notify_actions": notify("notify.pushover")}
    )
    await set_status(hass, "wood_urgently_required")
    assert [call.data["message"] for call in pushover] == ["Dringend Holz nachlegen!"]


async def test_urgent_actions(hass: HomeAssistant) -> None:
    """With own urgent actions enabled, wood urgently required has its own channels."""
    pushover = async_mock_service(hass, "notify", "pushover")
    phone = async_mock_service(hass, "notify", "mobile_app_phone")
    sirens = async_mock_service(hass, "siren", "turn_on")
    lights = async_mock_service(hass, "light", "turn_on")
    await setup_automation(
        hass,
        {
            "notify_actions": notify("notify.mobile_app_phone"),
            "custom_actions": [{"action": "light.turn_on", "target": {"entity_id": "light.hall"}}],
            "urgent_enabled": True,
            "urgent_notify_actions": notify("notify.pushover", data={"priority": 2}),
            "urgent_custom_actions": [{"action": "siren.turn_on", "data": {"entity_id": "siren.hall"}}],
        },
    )
    await set_status(hass, "wood_required")
    assert len(phone) == 1
    assert len(lights) == 1

    await set_status(hass, "wood_urgently_required")
    assert [call.data for call in pushover] == [
        {"title": "Kaminofen", "message": "Dringend Holz nachlegen!", "data": {"priority": 2}}
    ]
    assert len(sirens) == 1
    assert len(phone) == 1
    assert len(lights) == 1


@pytest.mark.parametrize("required", ["on", "off"])
@pytest.mark.parametrize("old_status", ["wood_required", "wood_urgently_required"])
@pytest.mark.parametrize("new_status", ["regular", "heating"])
async def test_no_new_notification_after_wood_was_added(
    hass: HomeAssistant, required: str, old_status: str, new_status: str
) -> None:
    """Going on to regular or heating after wood was added sends nothing new."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {}, required=required == "on")
    await set_status(hass, old_status)
    sent = len(persistent)
    assert sent == (1 if required == "on" or old_status == "wood_urgently_required" else 0)
    await set_status(hass, new_status)
    await set_status(hass, "regular")
    await wait(hass, 30)
    assert len(persistent) == sent


@pytest.mark.parametrize("new_status", ["regular", "heating", "unavailable"])
async def test_no_reminder_once_wood_was_added(hass: HomeAssistant, new_status: str) -> None:
    """A pending reminder is dropped when wood is no longer required."""
    phone = async_mock_service(hass, "notify", "mobile_app_phone")
    await setup_automation(hass, {"notify_actions": notify("notify.mobile_app_phone"), "required_for": {"minutes": 10}})
    await set_status(hass, "wood_required")
    await set_status(hass, new_status)
    await wait(hass, 10)
    assert phone == []


async def test_no_reminder_on_the_way_back_from_urgent(hass: HomeAssistant) -> None:
    """After wood was added, the fire+ passes from urgent through wood required to regular without a reminder."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {})
    await set_status(hass, "wood_urgently_required")
    assert [call.data["message"] for call in persistent] == ["Dringend Holz nachlegen!"]
    await set_status(hass, "wood_required")
    await set_status(hass, "regular")
    await wait(hass, 1)
    assert len(persistent) == 1


async def test_urgent_reminder_dropped_on_the_way_back(hass: HomeAssistant) -> None:
    """A pending urgent reminder is dropped once the status goes back to wood required."""
    phone = async_mock_service(hass, "notify", "mobile_app_phone")
    await setup_automation(hass, {"notify_actions": notify("notify.mobile_app_phone"), "urgent_for": {"minutes": 10}})
    await set_status(hass, "wood_urgently_required")
    await set_status(hass, "wood_required")
    await wait(hass, 10)
    assert phone == []


async def test_notify_entities_and_wood_load(hass: HomeAssistant) -> None:
    """Notify entities get the message with the recommended wood load."""
    send_message = async_mock_service(hass, "notify", "send_message")
    hass.states.async_set("sensor.drooff_fire_wood_load", "1.5")
    await setup_automation(
        hass,
        {
            "wood_load_sensor": "sensor.drooff_fire_wood_load",
            "notify_actions": [
                {
                    "action": "notify.send_message",
                    "target": {"entity_id": "notify.phone"},
                    "data": {"message": "{{ text }}"},
                }
            ],
            "alexa_notify_entities": ["notify.kitchen_announce"],
        },
    )
    await set_status(hass, "wood_required")
    assert sorted((str(call.data["entity_id"]), call.data["message"]) for call in send_message) == [
        ("['notify.kitchen_announce']", "Bitte Holz nachlegen. (2 Holzscheite)"),
        ("['notify.phone']", "Bitte Holz nachlegen. (2 Holzscheite)"),
    ]


@pytest.mark.parametrize(
    ("load", "inputs", "expected"),
    [
        # by default the number of logs, 0.7 kg per log
        ("1.4", {}, "Bitte Holz nachlegen. (2 Holzscheite)"),
        ("0.5", {}, "Bitte Holz nachlegen. (Ein Holzscheit)"),
        # at least one log, also for a very small amount
        ("0.1", {}, "Bitte Holz nachlegen. (Ein Holzscheit)"),
        ("2.6", {"log_weight": 1.3}, "Bitte Holz nachlegen. (2 Holzscheite)"),
        ("1.5", {"wood_load_unit": "kg"}, "Bitte Holz nachlegen. (1.5 kg)"),
        ("1.5", {"wood_load_unit": "both"}, "Bitte Holz nachlegen. (2 Holzscheite, 1.5 kg)"),
        ("2.1", {"language": "en"}, "Please add wood. (3 logs)"),
        ("0.6", {"language": "en"}, "Please add wood. (one log)"),
        ("1.4", {"language": "fr"}, "Veuillez recharger du bois. (2 bûches)"),
        ("0.6", {"language": "fr"}, "Veuillez recharger du bois. (une bûche)"),
        # no recommendation from the fire+, no amount
        ("0", {}, "Bitte Holz nachlegen."),
    ],
)
async def test_wood_load_as_logs_or_kg(hass: HomeAssistant, load: str, inputs: dict[str, Any], expected: str) -> None:
    """The wood load is shown as logs by default, or in kg, or both."""
    pushover = async_mock_service(hass, "notify", "pushover")
    hass.states.async_set("sensor.drooff_fire_wood_load", load)
    await setup_automation(
        hass,
        {"wood_load_sensor": "sensor.drooff_fire_wood_load", "notify_actions": notify("notify.pushover"), **inputs},
    )
    await set_status(hass, "wood_required")
    assert [call.data["message"] for call in pushover] == [expected]


async def test_english_and_own_texts(hass: HomeAssistant) -> None:
    """The language selects the default texts, own texts replace them."""
    pushover = async_mock_service(hass, "notify", "pushover")
    await setup_automation(
        hass,
        {
            "language": "en",
            "notify_actions": notify("notify.pushover"),
            "urgent_enabled": True,
            "urgent_notify_actions": notify("notify.pushover"),
            "urgent_title": "Stove",
            "urgent_message": "Wood, quickly!",
        },
    )
    await set_status(hass, "wood_required")
    await set_status(hass, "wood_urgently_required")
    assert [(call.data["title"], call.data["message"]) for call in pushover] == [
        ("Fireplace", "Please add wood."),
        ("Stove", "Wood, quickly!"),
    ]


async def test_french_default_texts(hass: HomeAssistant) -> None:
    """French has its own title and texts for both reminders."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {"language": "fr"})
    await set_status(hass, "wood_required")
    await set_status(hass, "wood_urgently_required")
    assert [(call.data["title"], call.data["message"]) for call in persistent] == [
        ("Poêle", "Veuillez recharger du bois."),
        ("Poêle", "Rechargez du bois maintenant !"),
    ]


def test_source_url_points_to_the_release() -> None:
    """The source_url names the tag of this version, so tools fetch exactly the installed blueprint."""
    manifest = json.loads((BLUEPRINTS.parent / "manifest.json").read_text(encoding="utf-8"))
    for path in BLUEPRINTS.glob("*/*.yaml"):
        text = path.read_text(encoding="utf-8")
        line = next(x for x in text.splitlines() if x.strip().startswith("source_url:"))
        rel = path.relative_to(BLUEPRINTS.parent.parent.parent).as_posix()
        assert line.split(":", 1)[1].strip() == (
            f"https://github.com/steigerbalett/ha-drooff-fireplus-v2/blob/v{manifest['version']}/{rel}"
        )


DOOR = "binary_sensor.drooff_fire_door_open_too_long"
ERROR = "sensor.drooff_fire_error_message"


async def setup_warnings(hass: HomeAssistant, inputs: dict[str, Any]) -> None:
    """Create an automation with both warnings (on by default) and their sensors in the normal state."""
    hass.states.async_set(DOOR, "off")
    hass.states.async_set(ERROR, "none")
    await setup_automation(hass, {"door_sensor": DOOR, "draught_sensor": ERROR, **inputs}, required=False)


async def test_door_open_too_long(hass: HomeAssistant) -> None:
    """A door open too long is reported once, without waiting like the wood reminders."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_warnings(hass, {"required_for": {"minutes": 10}, "urgent_for": {"minutes": 10}})
    hass.states.async_set(DOOR, "on")
    await settle()
    assert shown(persistent) == [{"title": "Kaminofen", "message": "Die Ofentür ist zu lange offen!"}]
    hass.states.async_set(DOOR, "off")
    await settle()
    assert len(persistent) == 1


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        ("chimney_draught_too_low", "The chimney has too little draught!"),
        ("no_chimney_draught", "The chimney has no draught!"),
    ],
)
async def test_too_little_draught(hass: HomeAssistant, error: str, expected: str) -> None:
    """Too little or no chimney draught is reported, other errors are not, and no wood load is added."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    hass.states.async_set("sensor.wood", "1.4")
    await setup_warnings(hass, {"language": "en", "wood_load_sensor": "sensor.wood"})
    hass.states.async_set(ERROR, "air_slider_stuck")
    await settle()
    assert persistent == []
    hass.states.async_set(ERROR, error)
    await settle()
    assert shown(persistent) == [{"title": "Fireplace", "message": expected}]


async def test_warnings_switched_off(hass: HomeAssistant, caplog: pytest.LogCaptureFixture) -> None:
    """Switched off, there are no warnings, also with sensors, and no errors."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_warnings(hass, {"door_enabled": False, "draught_enabled": False})
    hass.states.async_set(DOOR, "on")
    hass.states.async_set(ERROR, "chimney_draught_too_low")
    await settle()
    assert persistent == []
    assert "Error" not in caplog.text


async def test_warning_without_sensor_of_the_fire_plus(hass: HomeAssistant, caplog: pytest.LogCaptureFixture) -> None:
    """A warning switched on finds no sensor when the status sensor belongs to no fire+, without errors."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    hass.states.async_set(DOOR, "off")
    await setup_automation(hass, {}, required=False)
    hass.states.async_set(DOOR, "on")
    hass.states.async_set(ERROR, "chimney_draught_too_low")
    await settle()
    assert persistent == []
    assert "Error" not in caplog.text


@pytest.mark.parametrize(("channels", "service"), [("urgent", "pushover"), ("required", "mobile_app_phone")])
async def test_warning_actions(hass: HomeAssistant, channels: str, service: str) -> None:
    """The warnings use the urgent actions by default, or those of wood required, with own texts."""
    calls = {name: async_mock_service(hass, "notify", name) for name in ("pushover", "mobile_app_phone")}
    await setup_warnings(
        hass,
        {
            "notify_actions": notify("notify.mobile_app_phone"),
            "urgent_enabled": True,
            "urgent_notify_actions": notify("notify.pushover"),
            "warning_channels": channels,
            "door_message": "Tür zu!",
        },
    )
    hass.states.async_set(DOOR, "on")
    await settle()
    assert [call.data["message"] for call in calls[service]] == ["Tür zu!"]
    assert sum(len(found) for found in calls.values()) == 1


async def test_french_warning_texts(hass: HomeAssistant) -> None:
    """The warnings have French default texts."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_warnings(hass, {"language": "fr"})
    hass.states.async_set(DOOR, "on")
    hass.states.async_set(ERROR, "chimney_draught_too_low")
    await settle()
    assert [call.data["message"] for call in persistent] == [
        "La porte du poêle est ouverte depuis trop longtemps !",
        "La cheminée n'a pas assez de tirage !",
    ]


def doors_closed_long_ago(hass: HomeAssistant) -> None:
    """Let the doors of the fire+ be closed for an hour, as if the setup was long ago."""
    old = (dt_util.utcnow() - timedelta(hours=1)).timestamp()
    for state in hass.states.async_all("binary_sensor"):
        if state.attributes.get("device_class") == "door":
            hass.states.async_set(state.entity_id, "unknown", state.attributes)
            hass.states.async_set(state.entity_id, state.state, state.attributes, timestamp=old)


async def setup_found_automatically(hass: HomeAssistant, inputs: dict[str, Any]) -> None:
    """Create an automation without sensors, it finds them at the fire+."""
    doors_closed_long_ago(hass)
    inputs = {"required_for": RIGHT_AWAY, **inputs}
    await async_install_blueprints(hass)
    assert await async_setup_component(
        hass,
        "automation",
        {"automation": {"id": "wood", "use_blueprint": {"path": BLUEPRINT, "input": inputs}}},
    )
    await hass.async_block_till_done()


def change(hass: HomeAssistant, entity: str, state: str) -> None:
    """Change the state of an entity of the integration, its attributes stay."""
    hass.states.async_set(entity, state, hass.states.get(entity).attributes)


async def test_sensors_found_automatically(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """With one fire+ the sensors can stay empty: status, wood load and both warnings are found."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    mock_fireplus(aioclient_mock)
    await setup_integration(hass, config_entry)
    # both warnings are on by default
    await setup_found_automatically(hass, {"required_enabled": True})
    status = entity_id(hass, config_entry, "sensor.operation_status")
    door = entity_id(hass, config_entry, "binary_sensor.door_open_too_long")
    error = entity_id(hass, config_entry, "sensor.error_message")

    change(hass, status, "wood_required")
    await settle()
    change(hass, door, "on")
    await settle()
    change(hass, error, "no_chimney_draught")
    await settle()
    # the other problem sensors are no door warning
    change(hass, entity_id(hass, config_entry, "binary_sensor.error"), "on")
    await settle()
    assert [call.data["message"] for call in persistent] == [
        # 1.5 kg recommended by the fire+
        "Bitte Holz nachlegen. (2 Holzscheite)",
        "Die Ofentür ist zu lange offen!",
        "Der Schornstein hat keinen Zug!",
    ]


async def test_found_status_ignores_unavailable(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """The status found reports nothing when it comes back with a reminder that was due before, or wood was added."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    mock_fireplus(aioclient_mock)
    await setup_integration(hass, config_entry)
    await setup_found_automatically(hass, {"required_enabled": True})
    status = entity_id(hass, config_entry, "sensor.operation_status")
    attributes = {
        **hass.states.get(status).attributes,
        "status_since": dt_util.utcnow() - timedelta(minutes=30),
        "interrupted_at": dt_util.utcnow() - timedelta(minutes=1),
    }
    hass.states.async_set(status, "unavailable", {})
    await settle()
    hass.states.async_set(status, "wood_required", attributes)
    await settle()
    for state in ("wood_urgently_required", "wood_required"):
        change(hass, status, state)
        await settle()
    assert [call.data["message"] for call in persistent] == ["Dringend Holz nachlegen! (2 Holzscheite)"]


@pytest.mark.parametrize(
    ("inputs", "expected"),
    [
        ({"wood_load_unit": "none"}, "Bitte Holz nachlegen."),
        ({"wood_load_unit": "kg"}, "Bitte Holz nachlegen. (1.5 kg)"),
        ({"wood_load_sensor": "sensor.wood"}, "Bitte Holz nachlegen. (3 Holzscheite)"),
    ],
)
async def test_found_wood_load(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    inputs: dict[str, Any],
    expected: str,
) -> None:
    """The wood load found can be left out of the message or replaced by another sensor."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    hass.states.async_set("sensor.wood", "2.1")
    mock_fireplus(aioclient_mock)
    await setup_integration(hass, config_entry)
    await setup_found_automatically(hass, {"required_enabled": True, **inputs})
    change(hass, entity_id(hass, config_entry, "sensor.operation_status"), "wood_required")
    await settle()
    assert [call.data["message"] for call in persistent] == [expected]


async def test_two_fire_plus(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """With two fire+ nothing is guessed, a chosen status sensor brings the other sensors of its fire+."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    mock_fireplus(aioclient_mock)
    mock_fireplus(aioclient_mock, host="fire2")
    await setup_integration(hass, config_entry)
    second = MockConfigEntry(domain=DOMAIN, title="Drooff fire+ 2", unique_id=f"{DOMAIN}_2", data={CONF_HOST: "fire2"})
    await setup_integration(hass, second)
    doors_closed_long_ago(hass)
    await async_install_blueprints(hass)
    found = {"message": "found", "door_message": "found"}
    chosen = {
        "status_sensor": entity_id(hass, second, "sensor.operation_status"),
        "message": "chosen",
        "door_message": "chosen",
    }
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": [
                {"id": "found", "use_blueprint": {"path": BLUEPRINT, "input": found}},
                {"id": "chosen", "use_blueprint": {"path": BLUEPRINT, "input": chosen}},
            ]
        },
    )
    await hass.async_block_till_done()

    for entry in (config_entry, second):
        change(hass, entity_id(hass, entry, "sensor.operation_status"), "wood_urgently_required")
        await settle()
        change(hass, entity_id(hass, entry, "binary_sensor.door_open_too_long"), "on")
        await settle()
    assert [call.data["message"] for call in persistent] == ["chosen (2 Holzscheite)", "chosen"]


RELOAD = "sensor.drooff_fire_last_reload"


@pytest.mark.parametrize(
    ("minutes_ago", "inputs", "sent"),
    [
        # wood added 10 minutes before: the fire+ may still ask for wood, nothing is sent
        (10, {}, 0),
        (20, {}, 1),
        (10, {"reload_quiet": {"minutes": 5}}, 1),
        (10, {"reload_quiet": {"minutes": 0}}, 1),
        # never added wood
        (None, {}, 1),
    ],
)
async def test_no_reminder_right_after_adding_wood(
    hass: HomeAssistant, minutes_ago: int | None, inputs: dict[str, Any], sent: int
) -> None:
    """Wood added shortly before keeps "wood required" and "urgent" silent (default 15 minutes)."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    last = (dt_util.utcnow() - timedelta(minutes=minutes_ago)).isoformat() if minutes_ago else "unknown"
    hass.states.async_set(RELOAD, last, {"device_class": "timestamp"})
    await setup_automation(hass, {"reload_sensor": RELOAD, **inputs})
    await set_status(hass, "wood_required")
    await set_status(hass, "wood_urgently_required")
    assert len(persistent) == 2 * sent


async def test_wood_added_while_waiting(hass: HomeAssistant) -> None:
    """Wood added while "urgent" waits for its time: nothing is sent, even if the fire+ still shows it."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    hass.states.async_set(RELOAD, "unknown", {"device_class": "timestamp"})
    await setup_automation(hass, {"reload_sensor": RELOAD, "urgent_for": {"minutes": 10}})
    await set_status(hass, "wood_urgently_required")
    await wait(hass, 3)
    hass.states.async_set(RELOAD, dt_util.utcnow().isoformat(), {"device_class": "timestamp"})
    await wait(hass, 11)
    assert persistent == []


async def test_reload_found_automatically(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """With one fire+ the sensor "Last reload" and the door are found, an open door holds the reminder back."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    mock_fireplus(aioclient_mock)
    await setup_integration(hass, config_entry)
    await setup_found_automatically(hass, {"required_enabled": True, "door_enabled": False})
    status = entity_id(hass, config_entry, "sensor.operation_status")
    reload = entity_id(hass, config_entry, "sensor.last_reload")
    door = entity_id(hass, config_entry, "binary_sensor.door_open")

    change(hass, reload, (dt_util.utcnow() - timedelta(minutes=5)).isoformat())
    change(hass, status, "wood_urgently_required")
    await settle()
    assert persistent == []

    change(hass, reload, (dt_util.utcnow() - timedelta(hours=2)).isoformat())
    change(hass, status, "regular")
    change(hass, door, "on")
    change(hass, status, "wood_required")
    await settle()
    assert persistent == []

    # the fire+ goes back to regular while the reminder is held back: nothing is sent
    change(hass, door, "off")
    change(hass, status, "regular")
    await settle()
    await tick(hass, freezer, 11)
    change(hass, status, "wood_urgently_required")
    await settle()
    assert [call.data["message"] for call in persistent] == ["Dringend Holz nachlegen! (2 Holzscheite)"]


async def door_test(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry, inputs: dict[str, Any]
) -> tuple[str, str]:
    """Set up one fire+ with an automation found automatically, return its status and door sensors."""
    mock_fireplus(aioclient_mock)
    await setup_integration(hass, config_entry)
    await setup_found_automatically(hass, {"required_enabled": True, **inputs})
    return entity_id(hass, config_entry, "sensor.operation_status"), entity_id(
        hass, config_entry, "binary_sensor.door_open"
    )


async def tick(hass: HomeAssistant, freezer: FrozenDateTimeFactory, minutes: int) -> None:
    """Let some minutes pass, also for now() in templates."""
    freezer.tick(timedelta(minutes=minutes))
    async_fire_time_changed(hass)
    await settle()


async def test_door_holds_the_reminder_back(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """After the door was opened the reminder waits until it has been closed for 10 minutes (default)."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    status, door = await door_test(hass, aioclient_mock, config_entry, {"door_enabled": False})
    change(hass, door, "on")
    change(hass, status, "wood_required")
    await settle()
    await tick(hass, freezer, 10)
    assert persistent == []

    change(hass, door, "off")
    await settle()
    await tick(hass, freezer, 8)
    assert persistent == []
    await tick(hass, freezer, 3)
    assert [call.data["message"] for call in persistent] == ["Bitte Holz nachlegen. (2 Holzscheite)"]


async def test_door_opened_shortly_before(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """A door closed 2 minutes before the status holds the reminder for the remaining 8 minutes."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    status, door = await door_test(hass, aioclient_mock, config_entry, {"door_enabled": False})
    change(hass, door, "on")
    await tick(hass, freezer, 1)
    change(hass, door, "off")
    await tick(hass, freezer, 2)
    change(hass, status, "wood_urgently_required")
    await settle()
    assert persistent == []
    await tick(hass, freezer, 7)
    assert persistent == []
    await tick(hass, freezer, 2)
    assert len(persistent) == 1


async def test_door_hold_off(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """door_hold 0 sends right away, also with the door open."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    status, door = await door_test(
        hass, aioclient_mock, config_entry, {"door_enabled": False, "door_hold": {"minutes": 0}}
    )
    change(hass, door, "on")
    change(hass, status, "wood_required")
    await settle()
    assert len(persistent) == 1


async def test_warning_while_the_reminder_is_held_back(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """The warning "door open too long" is not delayed by a reminder that waits for the door."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    status, door = await door_test(hass, aioclient_mock, config_entry, {})
    change(hass, door, "on")
    change(hass, status, "wood_urgently_required")
    await settle()
    change(hass, entity_id(hass, config_entry, "binary_sensor.door_open_too_long"), "on")
    await settle()
    assert [call.data["message"] for call in persistent] == ["Die Ofentür ist zu lange offen!"]


async def test_notification_has_its_own_id(hass: HomeAssistant) -> None:
    """The preset notification carries an id of its own, so it can be removed later."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {})
    await set_status(hass, "wood_required")
    await set_status(hass, "regular")
    await wait(hass, 1)
    await set_status(hass, "wood_required")
    ids = [call.data["data"]["notification_id"] for call in persistent]
    assert len(ids) == 2
    assert all(notification_id.startswith("drooff_fireplus_v2_required_") for notification_id in ids)
    assert ids[0] != ids[1]


async def setup_notifications(hass: HomeAssistant) -> dict[str, Any]:
    """Set up the real Home Assistant notifications and return them."""
    assert await async_setup_component(hass, "persistent_notification", {})
    assert await async_setup_component(hass, "notify", {})
    return persistent_notification._async_get_or_create_notifications(hass)  # noqa: SLF001


async def test_notification_disappears_after_one_hour(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """By default the Home Assistant notification is removed after one hour."""
    notifications = await setup_notifications(hass)
    await setup_automation(hass, {})
    await set_status(hass, "wood_required")
    assert [n["message"] for n in notifications.values()] == ["Bitte Holz nachlegen."]
    await tick(hass, freezer, 59)
    assert len(notifications) == 1
    await tick(hass, freezer, 2)
    assert notifications == {}


async def test_each_notification_disappears_on_its_own(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """A second notification within the hour stays until its own hour is over."""
    notifications = await setup_notifications(hass)
    await setup_automation(hass, {"notification_lifetime": {"minutes": 30}})
    await set_status(hass, "wood_required")
    await tick(hass, freezer, 20)
    await set_status(hass, "wood_urgently_required")
    assert len(notifications) == 2
    await tick(hass, freezer, 11)
    assert [n["message"] for n in notifications.values()] == ["Dringend Holz nachlegen!"]
    await tick(hass, freezer, 20)
    assert notifications == {}


async def test_notification_stays_with_lifetime_zero(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """0 keeps the notification until it is dismissed, as before."""
    notifications = await setup_notifications(hass)
    await setup_automation(hass, {"notification_lifetime": {"hours": 0, "minutes": 0, "seconds": 0}})
    await set_status(hass, "wood_required")
    await tick(hass, freezer, 600)
    assert len(notifications) == 1


async def door_notification_test(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry, inputs: dict[str, Any]
) -> tuple[dict[str, Any], str, str]:
    """Set up the real notifications and one fire+, return them with the status and door sensors."""
    notifications = await setup_notifications(hass)
    status, door = await door_test(hass, aioclient_mock, config_entry, {"door_enabled": False, **inputs})
    return notifications, status, door


@pytest.mark.parametrize("status_name", ["wood_required", "wood_urgently_required"])
async def test_notification_disappears_when_the_door_is_opened(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
    status_name: str,
) -> None:
    """Opening the door removes "wood required" and "urgent" before the hour is over."""
    notifications, status, door = await door_notification_test(hass, aioclient_mock, config_entry, {})
    change(hass, status, status_name)
    await settle()
    assert len(notifications) == 1
    await tick(hass, freezer, 5)
    change(hass, door, "on")
    await settle()
    assert notifications == {}


async def test_notification_disappears_when_a_reload_is_reported(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """A reload in the event log (door opened and closed between two polls) removes the notification too."""
    notifications, status, _ = await door_notification_test(hass, aioclient_mock, config_entry, {})
    reload = entity_id(hass, config_entry, "sensor.last_reload")
    change(hass, status, "wood_urgently_required")
    await settle()
    assert [n["message"] for n in notifications.values()] == ["Dringend Holz nachlegen! (2 Holzscheite)"]
    await tick(hass, freezer, 5)
    change(hass, reload, dt_util.utcnow().isoformat())
    await settle()
    assert notifications == {}


async def test_door_removes_the_notification_with_lifetime_zero(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """With the time set to 0 the notification stays until the door is opened."""
    notifications, status, door = await door_notification_test(
        hass, aioclient_mock, config_entry, {"notification_lifetime": {"hours": 0, "minutes": 0, "seconds": 0}}
    )
    change(hass, status, "wood_required")
    await settle()
    await tick(hass, freezer, 600)
    assert len(notifications) == 1
    change(hass, door, "on")
    await settle()
    assert notifications == {}


async def test_door_open_before_counts_when_opened_again(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """A door already open when the reminder is sent (no hold back) only counts once it is opened again."""
    notifications, status, door = await door_notification_test(
        hass, aioclient_mock, config_entry, {"door_hold": {"minutes": 0}}
    )
    change(hass, door, "on")
    change(hass, status, "wood_required")
    await settle()
    assert len(notifications) == 1
    await tick(hass, freezer, 1)
    assert len(notifications) == 1
    change(hass, door, "off")
    await settle()
    assert len(notifications) == 1
    change(hass, door, "on")
    await settle()
    assert notifications == {}


async def test_door_keeps_the_notification_when_switched_off(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Switched off, only the time removes the notification, as before."""
    notifications, status, door = await door_notification_test(
        hass, aioclient_mock, config_entry, {"dismiss_on_door": False}
    )
    change(hass, status, "wood_required")
    await settle()
    change(hass, door, "on")
    await settle()
    assert len(notifications) == 1
    change(hass, door, "off")
    await tick(hass, freezer, 61)
    assert notifications == {}


async def test_door_warning_is_not_removed_by_the_door(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """The warning "door open too long" stays until its time is over."""
    notifications = await setup_notifications(hass)
    _, door = await door_test(hass, aioclient_mock, config_entry, {})
    change(hass, door, "on")
    change(hass, entity_id(hass, config_entry, "binary_sensor.door_open_too_long"), "on")
    await settle()
    change(hass, door, "off")
    await settle()
    change(hass, door, "on")
    await settle()
    assert [n["message"] for n in notifications.values()] == ["Die Ofentür ist zu lange offen!"]
    await tick(hass, freezer, 61)
    assert notifications == {}


async def test_wood_required_waits_three_minutes_by_default(hass: HomeAssistant) -> None:
    """By default "wood required" notifies once it has been shown for 3 minutes, a short yellow stays silent."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {}, default_delay=True)
    await set_status(hass, "wood_required")
    await wait(hass, 2)
    await set_status(hass, "regular")
    await wait(hass, 5)
    assert persistent == []

    await set_status(hass, "wood_required")
    await wait(hass, 2)
    assert persistent == []
    await wait(hass, 3)
    assert [call.data["message"] for call in persistent] == ["Bitte Holz nachlegen."]


async def test_urgent_still_notifies_right_away_by_default(hass: HomeAssistant) -> None:
    """The default delay is only for "wood required"."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {}, default_delay=True)
    await set_status(hass, "wood_urgently_required")
    assert len(persistent) == 1


async def temperature_test(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry, drop: float
) -> tuple[list[Any], str, str]:
    """Set up one fire+ with a target temperature of 480 degrees, return the notifications, status and temperature."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    status, _ = await door_test(hass, aioclient_mock, config_entry, {"door_enabled": False, "temperature_drop": drop})
    assert hass.states.get(entity_id(hass, config_entry, "sensor.target_temperature")).state == "480"
    return persistent, status, entity_id(hass, config_entry, "sensor.temperature")


async def test_wait_until_the_temperature_dropped(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """With a temperature drop set, the reminder waits until the temperature is that far below the target."""
    persistent, status, temperature = await temperature_test(hass, aioclient_mock, config_entry, 50)
    change(hass, temperature, "460")
    change(hass, status, "wood_urgently_required")
    await settle()
    change(hass, temperature, "440")
    await settle()
    assert persistent == []
    change(hass, temperature, "430")
    await settle()
    assert [call.data["message"] for call in persistent] == ["Dringend Holz nachlegen! (2 Holzscheite)"]


async def test_temperature_already_dropped(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """A temperature already far enough below the target sends right away."""
    persistent, status, temperature = await temperature_test(hass, aioclient_mock, config_entry, 50)
    change(hass, temperature, "400")
    change(hass, status, "wood_required")
    await settle()
    assert len(persistent) == 1


async def test_nothing_when_the_status_changes_before_the_temperature_dropped(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """Wood added while waiting for the temperature: nothing is sent."""
    persistent, status, temperature = await temperature_test(hass, aioclient_mock, config_entry, 50)
    change(hass, temperature, "500")
    change(hass, status, "wood_required")
    await settle()
    change(hass, status, "regular")
    await settle()
    change(hass, temperature, "400")
    await settle()
    assert persistent == []


async def test_temperature_drop_off_by_default(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """0 (default) does not look at the temperature."""
    persistent, status, temperature = await temperature_test(hass, aioclient_mock, config_entry, 0)
    change(hass, temperature, "479")
    change(hass, status, "wood_urgently_required")
    await settle()
    assert len(persistent) == 1


async def test_inputs_of_alexa_media_player_are_ignored(hass: HomeAssistant) -> None:
    """Automations that still have the removed Alexa Media Player inputs keep working, without notify.alexa_media."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    alexa_media = async_mock_service(hass, "notify", "alexa_media")
    await setup_automation(
        hass,
        {
            "alexa_media_players": ["media_player.kitchen"],
            "alexa_media_type": "tts",
            "urgent_alexa_media_players": ["media_player.kitchen"],
            "urgent_alexa_media_type": "announce",
        },
    )
    await set_status(hass, "wood_urgently_required")
    assert len(persistent) == 1
    assert alexa_media == []


async def setup_after_restart(
    hass: HomeAssistant, status: str, attributes: dict[str, Any], inputs: dict[str, Any]
) -> None:
    """Start Home Assistant with an automation while the status sensor already shows a status."""
    hass.set_state(CoreState.not_running)
    await async_install_blueprints(hass)
    hass.states.async_set(STATUS, status, attributes)
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": {
                "id": "wood",
                "use_blueprint": {
                    "path": BLUEPRINT,
                    "input": {"status_sensor": STATUS, "required_enabled": True, **inputs},
                },
            }
        },
    )
    await hass.async_start()
    await settle()


def minutes_ago(minutes: float) -> datetime:
    """Return the time some minutes ago."""
    return dt_util.utcnow() - timedelta(minutes=minutes)


async def test_restart_waits_for_the_rest_of_the_time(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """A restart while "wood required" waits: after the start only the rest of the 3 minutes is waited."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_after_restart(
        hass, "wood_required", {"status_since": minutes_ago(1), "interrupted_at": minutes_ago(0.5)}, {}
    )
    assert persistent == []
    await tick(hass, freezer, 1)
    assert persistent == []
    await tick(hass, freezer, 2)
    assert [call.data["message"] for call in persistent] == ["Bitte Holz nachlegen."]


async def test_restart_after_the_reminder_was_sent(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """The reminder was due before Home Assistant stopped: it was sent then and is not sent again."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_after_restart(
        hass, "wood_required", {"status_since": minutes_ago(10), "interrupted_at": minutes_ago(1)}, {}
    )
    await tick(hass, freezer, 5)
    assert persistent == []


async def test_reminder_due_while_stopped(hass: HomeAssistant) -> None:
    """The reminder became due while Home Assistant was stopped: it is sent right after the start."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_after_restart(
        hass, "wood_required", {"status_since": minutes_ago(10), "interrupted_at": minutes_ago(9)}, {}
    )
    # due 3 minutes after the status began, Home Assistant stopped 1 minute after it began
    assert [call.data["message"] for call in persistent] == ["Bitte Holz nachlegen."]


async def test_restart_without_known_interruption(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Without a stored status (first start) the status holds since the start, the whole time is waited."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_after_restart(hass, "wood_required", {"status_since": dt_util.utcnow(), "interrupted_at": None}, {})
    await tick(hass, freezer, 2)
    assert persistent == []
    await tick(hass, freezer, 2)
    assert len(persistent) == 1


async def test_restart_wood_added_while_waiting(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Wood added while the rest of the time is waited: nothing is sent."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_after_restart(hass, "wood_required", {"status_since": minutes_ago(1), "interrupted_at": None}, {})
    hass.states.async_set(STATUS, "regular", {"status_since": dt_util.utcnow()})
    await settle()
    await tick(hass, freezer, 5)
    assert persistent == []


async def test_restart_after_wood_was_added(hass: HomeAssistant) -> None:
    """From "urgent" to "wood required" while Home Assistant was stopped means wood was added: nothing is sent."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_after_restart(
        hass,
        "wood_required",
        {
            "status_since": minutes_ago(10),
            "previous_status": "wood_urgently_required",
            "interrupted_at": minutes_ago(20),
        },
        {"required_for": RIGHT_AWAY},
    )
    assert persistent == []


async def test_restart_with_a_sensor_without_status_since(hass: HomeAssistant) -> None:
    """A status sensor without the attribute status_since (not of the integration) stays silent after a start."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_after_restart(hass, "wood_urgently_required", {}, {})
    assert persistent == []


async def test_status_back_after_a_lost_connection(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """The status comes back after a lost connection during the time: the rest of the time is waited."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    await setup_automation(hass, {"required_for": {"minutes": 3}})
    since = dt_util.utcnow()
    await set_status(hass, "wood_required")
    await tick(hass, freezer, 1)
    hass.states.async_set(STATUS, "unavailable", {})
    await settle()
    await tick(hass, freezer, 1)
    hass.states.async_set(STATUS, "wood_required", {"status_since": since, "interrupted_at": minutes_ago(1)})
    await settle()
    assert persistent == []
    await tick(hass, freezer, 1)
    assert len(persistent) == 1
    await tick(hass, freezer, 5)
    assert len(persistent) == 1


async def test_back_while_waiting_for_the_temperature(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """Due before the interruption, but the temperature has not dropped yet: the reminder still waits for it."""
    persistent, status, temperature = await temperature_test(hass, aioclient_mock, config_entry, 50)
    change(hass, temperature, "460")
    attributes = {
        **hass.states.get(status).attributes,
        "status_since": minutes_ago(30),
        "interrupted_at": minutes_ago(1),
    }
    hass.states.async_set(status, "unavailable", {})
    await settle()
    hass.states.async_set(status, "wood_urgently_required", attributes)
    await settle()
    assert persistent == []
    change(hass, temperature, "420")
    await settle()
    assert [call.data["message"] for call in persistent] == ["Dringend Holz nachlegen! (2 Holzscheite)"]


async def test_back_after_a_restart_door_not_held(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, config_entry: MockConfigEntry
) -> None:
    """The restart also changes the door sensor; the event log says the door was opened long ago, so nothing waits."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    status, door = await door_test(hass, aioclient_mock, config_entry, {"door_enabled": False})
    reload = entity_id(hass, config_entry, "sensor.last_reload")
    change(hass, reload, minutes_ago(120).isoformat())
    attributes = {**hass.states.get(status).attributes, "status_since": minutes_ago(30), "interrupted_at": None}
    hass.states.async_set(status, "unavailable", {})
    hass.states.async_set(door, "unavailable", {})
    await settle()
    hass.states.async_set(door, "off", {"device_class": "door"})
    hass.states.async_set(status, "wood_urgently_required", attributes)
    await settle()
    assert len(persistent) == 1


async def test_back_after_a_restart_door_opened_shortly_before(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    config_entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
) -> None:
    """The event log says the door was opened 4 minutes before: the reminder waits the remaining 6 minutes."""
    persistent = async_mock_service(hass, "notify", "persistent_notification")
    # without "no reminder after adding wood", which would keep it silent anyway
    status, door = await door_test(
        hass, aioclient_mock, config_entry, {"door_enabled": False, "reload_quiet": {"minutes": 0}}
    )
    reload = entity_id(hass, config_entry, "sensor.last_reload")
    change(hass, reload, minutes_ago(4).isoformat())
    attributes = {**hass.states.get(status).attributes, "status_since": minutes_ago(30), "interrupted_at": None}
    hass.states.async_set(status, "unavailable", {})
    await settle()
    hass.states.async_set(door, "off", {"device_class": "door"})
    hass.states.async_set(status, "wood_urgently_required", attributes)
    await settle()
    await tick(hass, freezer, 5)
    assert persistent == []
    await tick(hass, freezer, 2)
    assert len(persistent) == 1
