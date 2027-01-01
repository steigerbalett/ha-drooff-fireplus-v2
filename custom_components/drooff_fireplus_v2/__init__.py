"""
Drooff fire+ V2: custom integration for the Drooff fire+ combustion control.

Based on the original integration by Thorsten Ehlers (@tehlers).

For more details about this integration, please refer to
https://github.com/steigerbalett/ha-drooff-fireplus-v2
"""

from __future__ import annotations

import hashlib
import ipaddress
import logging
import socket
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import CONF_HOST, Platform
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.loader import async_get_loaded_integration

from custom_components.drooff_fireplus_v2.const import (
    CARD_FILENAME,
    CARD_URL,
    CARD_VERSION,
    CONF_FORCE_IPV4,
    CONF_FORCE_IPV4_DEFAULT,
    CONF_POLLING_INTERVAL,
    DEFAULT_POLLING_INTERVAL,
    DOMAIN,
    I18N_URL,
    STOVES_URL,
)

from .api import FireplusApiClient
from .coordinator import FireplusDataUpdateCoordinator, issue_id, statistics_store, status_store, versions_store
from .data import FireplusData

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.typing import ConfigType

    from .data import FireplusConfigEntry

_LOGGER = logging.getLogger(__name__)

EVENTS_INTERVAL = timedelta(seconds=60)

BLUEPRINTS = Path(__file__).parent / "blueprints"

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.NUMBER,
    Platform.BUTTON,
]

# Notices (repairs) the integration shows for a config entry
ISSUES = ("firmware_updated", "update_postponed", "update_failed", "shut_down")

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(
    hass: HomeAssistant,
    config: ConfigType,  # noqa: ARG001 Unused function argument: `config`
) -> bool:
    """Serve the dashboard card and load it in the frontend."""
    if hass.http is not None:
        card = Path(__file__).parent / "frontend" / CARD_FILENAME
        # the address carries the version and a hash of the card: browsers may keep it (cache
        # headers) and load it again only when it changed, not at every start of the frontend
        digest = await hass.async_add_executor_job(lambda: hashlib.sha256(card.read_bytes()).hexdigest()[:8])
        stoves = Path(__file__).parent / "frontend" / "stoves"
        i18n = Path(__file__).parent / "frontend" / "i18n"
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(CARD_URL, str(card), cache_headers=True),
                StaticPathConfig(STOVES_URL, str(stoves), cache_headers=True),
                # no version in the address, so the browser has to ask whether a file has changed
                StaticPathConfig(I18N_URL, str(i18n), cache_headers=False),
            ]
        )
        add_extra_js_url(hass, f"{CARD_URL}?v={CARD_VERSION}-{digest}")

    # after start, so Home Assistant has created the blueprint folders with its own examples first
    async_at_started(hass, async_install_blueprints)
    return True


# hashes of blueprint files shipped by earlier versions, so an unchanged copy from before the
# hash was stored is still updated
SHIPPED_BLUEPRINTS = {
    "automation/wood_required_notification.yaml": {
        "23572f5a081f4075a9689632d8907d0d74cd3f40b06400f67e4d2d5247b75311",
        "bb69d55f039fb1fbb57327e4ef5d2575f95b5a87add43df1c45a745765dfc807",
        "ee42f4128e9e72f4ef61b938034012e9748d7c5dabe1c6495af18d3fa35e05bc",
        "05883a459d72809ec019b4853ff53d0f0590353bc372e48d67ed74c90f521b65",
        "bb9f84a98eb1add5bca05d68dae4f1fc8cbaaf28e4b76eb0f6bbf04fc474cf73",
        "f15d0a95a134f4feca1442814a570134b09ff814929eb4565ef31319c4d42d78",
        "2019b1ed0ac8f6a3dc312089e4b9334690bfd0f80a6bc1384f08a5248e92dd78",
        "b7e0e0f51b3b2c17570646580a1514c4204716d93119247808c465763ad336b5",
        "448cb3f46e1c23cb747c47a12f4e33665ca672df0f6b25472a2632489922e64e",
        "17c9f78642e5f848fd7689598015a88875078279124a4bb0b5feb58a555faa55",
        "72079e41951d5c0e576da3b412cbf6030508fa9f66fe4359a1c43c55c793a056",
        "2a7549dcfc331a49e70566b5055cc1b5293ae3f5a67857a48f72e76e0339e521",
        "35f2d335acf0bba591a4e665dec49b48200b6eeb7ebe28d57bae2f67ca8f0a67",
        "d32639c1b412e76adab6e3ddce6de59d02f7b8a83ac30fc4732c138d908e3071",
        "f3a22beded918f5205ad9d1aa7665ffdcf11e1c7c0fa2762ec77e103510b8478",
        "661bff630763c475abc237320923d0eb13f1b191708f4484079815a837a41068",
        "71ef1171f55948c231ab56d656857f33a69f7e32fd75685f7ebb62be080091b9",
        "2ce4e3aea3c3a94e9d72b2d631b912dc45cffe9a4ca6476f81e4128b2bbbc8a4",
        "5babfa8f83f970d952e54c86a29220cd45013bd6f90f3d71cf56c9e383462d3f",
        "8073aad102daf19c6e43633014bdd09795089549eef43dc442222b9b11016517",
        "dbde96814f3df0631b29f8cae150a588f305cd53bf2af4291225adf694cf0d97",
        "13fc028a8fcc3cbf0fd3e3dcbd35aca7dbce98fda2892fd1487eb24f47142766",
        "097d278b4227ceb9d471f56a76237373a6e548f809ff9153dc0c54c15e5a8518",
        "a9a3e16746dab4ad3b72657822b76a5c8fbb3de22fea894684a6e51b2f8d17ef",
        "9ac28de67411497b58ea20ac34a23ae696c3ec062a984269e44615108676b86c",
        "ce57825ce1a68ca02f9c46b693ea1bda930b2f549c00045953bae6b6226b4dc0",
        "acbf80eb66d2c5562b7164cb6752e62e33cd807cc38885603dd69bb3bf727a40",
        "2f0e0c3bf189ff0317331ef110fa676c5d5c1d8e2f7cfe6010608fe0a84b5c77",
        "3de9a49c1cfa29e1e731a506020fcb65e742025cf534f8f58baed82e68c3e932",
        "1978b7bfbc8994eff025782e71e666544f52983de2c4b3ccad6a3bc197ebccf2",
        "868dd6e9b2035447d7085dea98f89afe533d8e0ccfa08ff08defd95d9ff9aa91",
        "76d3f7e0486c6100156af4809b26431912453135333d8d32fc47f3ee6a642242",
        "c96364e56ac8c82d06f3ff8a49e25e9fce0534560e1da4afc8e837b469e1bd7c",
        "27476a739efb20d30e12b9eaf98728b663319998e9d57d5260240ebc0cc2cc0b",
        "f9feabfd7fe75cdf582db0bda0219f701c070f3f1d0edaef43fdcba0e933ecda",
        "4a6019fc74c3f9a0054e5798f1fb459b6e95fce59daa3c37725ea90e1b6de906",
        "6a687146a3a6403bce45d947132c2d5959cccf15c85c09d64ccdce4df16ea52a",
        "2cd1ba76144367be84973a39a9cac3725b6e5ed2cca414ad6a8c23a7bf4ed445",
        "643e2e23f38ded47a2ebaef53df3a86e7ce405bb85a11c184ccdd3eb3c8f7d8c",
        "19a3a3067c1dc078b5d757733f7a91d0f6b8ead76f62b7aeffc554fafda1a7ba",
    },
}


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _copy_blueprints(hass: HomeAssistant, installed: dict[str, str]) -> set[str]:
    """
    Copy the blueprints of the integration to the configuration, return the domains of updated ones.

    `installed` maps each blueprint to the hash of the version the integration wrote last and is
    updated in place. A copy that no longer matches that hash was changed by the user and is kept.
    """
    updated = set()
    for source in sorted(BLUEPRINTS.glob("*/*.yaml")):
        blueprint_domain = source.parent.name
        key = f"{blueprint_domain}/{source.name}"
        target = Path(hass.config.path("blueprints", blueprint_domain, DOMAIN, source.name))
        content = source.read_bytes()
        shipped = _sha256(content)
        if target.is_file():
            current = _sha256(target.read_bytes())
            if current == shipped:
                installed[key] = shipped
                continue
            ours = current == installed.get(key) or (
                key not in installed and current in SHIPPED_BLUEPRINTS.get(key, ())
            )
            if not ours:
                _LOGGER.info("Blueprint %s was changed, it is not updated", target)
                continue
            updated.add(blueprint_domain)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        installed[key] = shipped
        _LOGGER.info("Installed blueprint %s", target)
    return updated


async def async_install_blueprints(hass: HomeAssistant) -> None:
    """Install the blueprints of the integration, update copies the user has not changed."""
    store = blueprint_store(hass)
    installed: dict[str, str] = dict(await store.async_load() or {})
    try:
        updated = await hass.async_add_executor_job(_copy_blueprints, hass, installed)
    except OSError as err:
        _LOGGER.warning("Could not install the blueprints: %s", err)
        return
    await store.async_save(installed)
    # automations keep the blueprint they were loaded with, a reload picks up the new version
    if "automation" in updated and hass.services.has_service("automation", "reload"):
        await hass.services.async_call("automation", "reload")


def blueprint_store(hass: HomeAssistant) -> Store[dict[str, str]]:
    """Return the store with the hashes of the installed blueprints."""
    return Store(hass, 1, f"{DOMAIN}.blueprints")


# https://developers.home-assistant.io/docs/config_entries_index/#setting-up-an-entry
def web_host(host: str, address: str | None) -> str:
    """
    Return the host for the link to the web app of the fire+.

    A host name may also resolve to IPv6 addresses. Over IPv6 the fire+ shows its Wi-Fi
    setup portal instead of the web app, and browsers prefer IPv6. So the link uses the
    IPv4 address the integration reached the fire+ at.
    """
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        return host
    try:
        ip = ipaddress.ip_address(address or "")
    except ValueError:
        return host
    return str(ip) if ip.version == 4 else host  # noqa: PLR2004


async def async_setup_entry(
    hass: HomeAssistant,
    entry: FireplusConfigEntry,
) -> bool:
    """Set up this integration using UI."""
    coordinator = FireplusDataUpdateCoordinator(
        hass=hass,
        config_entry=entry,
        update_interval=timedelta(seconds=entry.data.get(CONF_POLLING_INTERVAL, DEFAULT_POLLING_INTERVAL)),
        host=entry.data[CONF_HOST],
    )
    entry.runtime_data = FireplusData(
        client=FireplusApiClient(
            host=entry.data[CONF_HOST],
            session=async_get_clientsession(
                hass,
                family=socket.AF_INET if entry.data.get(CONF_FORCE_IPV4, CONF_FORCE_IPV4_DEFAULT) else socket.AF_UNSPEC,
            ),
        ),
        integration=async_get_loaded_integration(hass, entry.domain),
        coordinator=coordinator,
    )

    # since when the operation status holds, kept across restarts for the blueprint
    await coordinator.async_load_status()
    # https://developers.home-assistant.io/docs/integration_fetching_data#coordinated-single-api-poll-for-data-for-all-entities
    await coordinator.async_config_entry_first_refresh()
    coordinator.web_host = web_host(entry.data[CONF_HOST], entry.runtime_data.client.address)
    # notice when the software of the fire+ changed since it was last seen
    await coordinator.async_load_versions()

    # statistics from the event log, read less often than the values
    await coordinator.async_load_statistics()
    await coordinator.async_update_statistics()
    entry.async_on_unload(async_track_time_interval(hass, coordinator.async_update_statistics, EVENTS_INTERVAL))
    # result of the last software update for the notices about postponed or failed updates
    await coordinator.async_update_update_status(force=True)
    entry.async_on_unload(async_track_time_interval(hass, coordinator.async_update_update_status, EVENTS_INTERVAL))

    # reconfiguration and a new IP address from DHCP reload the entry themselves
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: FireplusConfigEntry,
) -> bool:
    """Handle removal of an entry."""
    await entry.runtime_data.coordinator.async_save_statistics()
    await entry.runtime_data.coordinator.async_save_status()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(
    hass: HomeAssistant,
    entry: FireplusConfigEntry,
) -> None:
    """Delete the stored statistics, versions and notices of a removed entry."""
    await statistics_store(hass, entry.entry_id).async_remove()
    await versions_store(hass, entry.entry_id).async_remove()
    await status_store(hass, entry.entry_id).async_remove()
    for key in ISSUES:
        ir.async_delete_issue(hass, DOMAIN, issue_id(key, entry.entry_id))
