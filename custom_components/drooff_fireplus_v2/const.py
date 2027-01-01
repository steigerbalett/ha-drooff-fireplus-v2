"""Constants for drooff_fireplus_v2."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "drooff_fireplus_v2"

DEFAULT_HOST = "fire"

UPDATE_FAILED_MSG = "Unable to retrieve updated data from Drooff fire+ API"

CONF_FORCE_IPV4 = "force_ipv4"

CONF_FORCE_IPV4_DEFAULT = True

CONF_POLLING_INTERVAL = "polling_interval"

DEFAULT_POLLING_INTERVAL = 5

MIN_POLLING_INTERVAL = 1

MAX_POLLING_INTERVAL = 60

ETHERNET_LINK = 5

MANUFACTURER = "Drooff"

MODEL = "fire+"

CARD_FILENAME = "drooff-fireplus-card.js"

CARD_URL = f"/{DOMAIN}/{CARD_FILENAME}"

# product pictures of Drooff for the card, see frontend/stoves/LICENSE.md
STOVES_URL = f"/{DOMAIN}/stoves"
# texts of the card, one file per language
I18N_URL = f"/{DOMAIN}/i18n"

CARD_VERSION = "1.0.27"

# New bug report with the form of the repository, e.g. from the notice about a failed update
BUG_REPORT_URL = "https://github.com/steigerbalett/ha-drooff-fireplus-v2/issues/new?template=bug.yml"
