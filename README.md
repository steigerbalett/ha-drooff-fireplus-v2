# Drooff fire+ V2 for Home Assistant

[![Marketplace / HACS Default](https://img.shields.io/badge/Marketplace%20%7C%20HACS-Default-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![Home Assistant 2026.3.1+](https://img.shields.io/badge/Home%20Assistant-2026.3.1%2B-41BDF5?logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![Release](https://img.shields.io/github/v/release/steigerbalett/ha-drooff-fireplus-v2)](https://github.com/steigerbalett/ha-drooff-fireplus-v2/releases)
[![Downloads](https://img.shields.io/github/downloads/steigerbalett/ha-drooff-fireplus-v2/total?label=downloads)](https://github.com/steigerbalett/ha-drooff-fireplus-v2/releases)
[![Downloads of the latest release](https://img.shields.io/github/downloads/steigerbalett/ha-drooff-fireplus-v2/latest/total?label=downloads%40latest)](https://github.com/steigerbalett/ha-drooff-fireplus-v2/releases/latest)
[![Validate](https://github.com/steigerbalett/ha-drooff-fireplus-v2/actions/workflows/validate.yml/badge.svg)](https://github.com/steigerbalett/ha-drooff-fireplus-v2/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/github/license/steigerbalett/ha-drooff-fireplus-v2)](LICENSE)

**English** | [Deutsch](README.de.md) | [Français](README.fr.md)

A custom integration for [Home Assistant](https://www.home-assistant.io/) for the [Drooff fire+](https://www.drooff-kaminofen.de/en/nature/electronic-combustion-control-fire/) combustion control system, with its own dashboard card, a wood reminder blueprint and statistics of every fire.

![Dashboard card](docs/images/overview.png)

<sub>Left and right with the supplied pictures of BRUNELLO 2 L Groove (StilBeton cream) and VARESE 3 (PremiumWhite), in the middle the drawn fire chamber. Pictures © DROOFF Kaminöfen GmbH & Co. KG, see [NOTICE.md](NOTICE.md).</sub>

## Thanks to Drooff

A big thank you to **DROOFF Kaminöfen GmbH & Co. KG** for kindly allowing this project to use the Drooff logo and the product pictures of the stoves. This makes the integration look right at home in Home Assistant and in the dashboard card.

## What is new in version 2

- **Dashboard card** with an animated fire, controls, picture of your stove (83 product pictures of Drooff to choose from), draught gauge, history graphics and an alarm area that only appears when something is wrong
- **Blueprint "Add wood"** with messages (Pushover, Telegram, mobile app, …), Echo announcements and any other actions, after the status has held for a set time, silent right after adding wood
- **Statistics** from the event log of the fire+: fires, reloads, estimated wood consumption, last reload
- **Control locks** like the web app (remote control, room controller, panel), Blue Angel stoves with Eco and Power only
- New sensors: door open too long, particle filter (Blue Angel), control, update status, web app settings
- Integration and dashboard card in German, English, French, Dutch, Italian, Polish, Czech and Danish, blueprint texts in German, English and French. [Adding a language](docs/translating.md) only takes two JSON files and one line in the card
- Discovery via DHCP, translated operation states, diagnostics download, tests for all functions

The full list of changes is in the [changelog](CHANGELOG.md).

## Installation

### Marketplace (Home Assistant 2026.11 and newer)

Since Home Assistant 2026.11, HACS is part of Home Assistant as the [Marketplace](https://www.home-assistant.io/integrations/marketplace/). Drooff fire+ V2 is in its community catalog (the former HACS default repositories), so no custom repository is needed.

1. Open *Settings*, *Marketplace* as an administrator.
2. Search for "Drooff fire+ V2" and select *Install*. The setup starts right away (see *Configuration*).

### HACS (Home Assistant 2026.3.1 to 2026.10)

1. Ensure that [HACS](https://hacs.xyz) is installed.
2. Search for "Drooff fire+ V2" in HACS and download it.
3. Restart Home Assistant.

The button opens the integration in the Marketplace or in HACS:

[![Open your Home Assistant instance and open this repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=steigerbalett&repository=ha-drooff-fireplus-v2&category=integration)

## Configuration

1. Go to *Settings* > *Devices & services* > *Add integration*.
2. Search for "Drooff fire+ V2" and select it.
3. Enter the hostname of your Drooff fire+ web application. In the default configuration, this is "fire".

[![Open your Home Assistant instance and start setting up Drooff fire+ V2.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=drooff_fireplus_v2)

If the fire+ keeps its default hostname "fire", Home Assistant usually discovers it automatically (DHCP) and offers to set it up under *Devices & services*. Upper and lower case do not matter, a fire+ that reports itself as "FIRE" is found as well. A fire+ that is already set up is not offered again. When the fire+ was set up with its IP address, a changed IP address is picked up automatically.

The host name of the fire+ often resolves to IPv6 addresses too. Over IPv6 the fire+ answers with its Wi-Fi setup portal instead of the web app, and browsers prefer IPv6, so `http://fire` or `http://fire.local` in a browser may show that portal. The integration therefore uses IPv4 by default (*Force IPv4*), and *Visit* on the device page links to the IPv4 address of the fire+. In the browser, open the web app with this IPv4 address.

Diagnostics (parsed values and the raw responses of the fire+, host and serial number removed) can be downloaded on the device page for bug reports. They also list the last 100 changes of the LED status with time, temperature, air slider, door and the raw panel values at that moment.

## Entities

### Controls

| Name             | Type   | Description                                              |
| ---------------- | ------ | -------------------------------------------------------- |
| `Burn rate`      | Number | Select burn rate in six stages between "Eco" and "Power" (only "Eco" and "Power" for stoves with the Blue Angel label) |
| `Ember burndown` | Switch | Toggle between "Ember preservation" and "Ember burndown" |
| `LED`            | Switch | Toggle LED (only Drooff fire+ v1)                        |

Like the fire+ web application, the integration refuses changes while the fire+ is not controlled via web: with a remote control all settings are locked, with a room controller or when the panel on the stove is selected the burn rate is locked. See `Control` below.

### Sensors

| Name                      | Type   | Description                                                   |
| ------------------------- | ------ | ------------------------------------------------------------- |
| `Air slider position`     | Sensor | Position of the air slider in percent                         |
| `Draught`                 | Sensor | Chimney draught in Pa                                         |
| `Heating progress`        | Sensor | Heating progress in percent (only available while `HEATING`)  |
| `Operation status`        | Sensor | Operation status of the fireplace, shown in the language of Home Assistant. The states (for automations) are:<br>- `standby`<br>- `regular`<br>- `heating`<br>- `wood_required`<br>- `wood_urgently_required`<br>- `ember_preservation`<br>- `ember_burndown`<br>- `error`<br>- `unknown`<br><br>Attribute `led_status`: the LED status as the fire+ reports it (`Gelb` = wood required, `Gelb blinkt` = urgent, …), to compare with the stove and its web app.<br><br>Attributes `status_since` (since when the status holds), `previous_status` (the status before) and `interrupted_at` (when the fire+ was last seen before the last restart, reload or lost connection), kept across restarts, so the blueprint goes on waiting after a restart.<br><br>Up to version 1.5 the states were upper-case (`REGULAR`, …). Automations and scripts that compare them have to be changed to the lower-case states. |
| `LED status` | Sensor | State of the LED as the fire+ reports it, for example `Gruen blinkt` or `Gelb`. Not translated. |
| `Temperature`             | Sensor | Temperature inside the combustion chamber in °C, or in °F with the US customary unit system or when °F is chosen in the settings of the entity (also the attribute `max_temperature`) |
| `Target temperature`      | Sensor | Target Temperature inside the combustion chamber in °C        |
| `Recommended wood load`   | Sensor | Recommended amount of wood to add in kg (only recent devices) |
| `Door`                    | Sensor | Door contact switch indicator                                 |
| `Door open too long`      | Binary Sensor | Problem when the door is open for more than 5 minutes while the temperature is above 40 °C, like the warning of the web app (only recent devices). Attribute `open_since`: time the door was opened |
| `Filter status`           | Sensor | Status of the OekoSolve particle filter: `driver_error`, `not_found`, `present`, `inactive`, `active`, `cleaning_required` or `error` (only stoves with the Blue Angel label) |
| `Filter problem`          | Binary Sensor | Problem when the web app shows the filter status in red: driver error, filter not found, cleaning required or another error (only stoves with the Blue Angel label) |

### Statistics

The integration reads the event log of the fire+ (door openings and phases, `php/easevents.php`) once a minute and keeps the counters across restarts. They are `total_increasing`, so the statistics graph card or a utility meter shows them per day, week or month.

| Name                           | Type   | Description |
| ------------------------------ | ------ | ----------- |
| `Fires`                        | Sensor | Fires: heating up followed by regular operation (heating up that ends in standby is not counted) |
| `Reloads`                      | Sensor | Door openings during regular operation; openings within 10 minutes count once |
| `Wood consumption (estimated)` | Sensor | Recommended wood load at every fire and reload, in kg. An estimate, the fire+ does not weigh the wood; while it recommends no load (for example in standby), the last known one is used (only recent devices) |
| `Last reload`                  | Sensor | Time of the last reload |

On the first start the counters include the events still stored on the fire+ (usually the last days). If the fire+ recommends no wood load at that time, the wood of these events is added as soon as it does. Older firmware without event log leaves these sensors unavailable.

### Configuration

| Name         | Type   | Description                                                     |
| ------------ | ------ | --------------------------------------------------------------- |
| `Brightness` | Number | Brightness of the LED strip in percent                          |
| `Volume`     | Number | Volume of the acoustic signal in percent (only Drooff fire+ v2) |
| `Shut down`  | Button | Shuts down the fire+ like *fire+ ausschalten* in its web app, only in standby. Afterwards wait 2 minutes, then the fire+ may be disconnected from the power supply; it only starts again when its power supply is switched off and on. Disabled by default |

### Diagnostic

Entities that are rarely needed or that write many values to the database are disabled by default. Enable them on the device page under *Diagnostic*.

| Name                   | Type          | Description                                                       |
| ---------------------- | ------------- | ----------------------------------------------------------------- |
| `Error`                | Binary Sensor | Active when an error has been detected                            |
| `Error message`        | Sensor        | Description of the detected error. Possible values are:<br>- "No error"<br>- "Temperature sensor defective"<br>- "Pressure measurement defective"<br>- "Air slider defective"<br>- "Service mode enabled"<br>- "Chimney draught too low"<br>- "Air slider stuck"<br>- "No chimney draught"<br>- "Wrong motor direction"<br>- "Unknown error"<br><br>**Always consult the official fire+ web application in the event of an error!** |
| `Operating time`       | Sensor        | Total operating time of the fireplace in s (only Drooff fire+ v2). Disabled by default |
| `Wifi signal strength` | Sensor        | Strength of the Wifi signal (only Drooff fire+ v2). Disabled by default |
| `Ethernet link`        | Binary Sensor | Network is connected via Ethernet (only Drooff fire+ v2). Disabled by default |
| `Control`              | Sensor        | Who controls the fire+: `web`, `panel`, `remote_control`, `remote_control_automatic` or `room_controller` (only Drooff fire+ v2) |
| `Online support`       | Binary Sensor | Remote access for Drooff support is enabled (recent web applications). Disabled by default |
| `Automatic updates`    | Binary Sensor | The fire+ installs updates automatically (recent web applications). Disabled by default |
| `Draught warning`      | Binary Sensor | The draught warning of the fire+ is enabled (recent web applications) |
| `Web app version`      | Sensor        | Version of the fire+ web application (recent web applications). Disabled by default |
| `Last update`          | Sensor        | Result of the last software update: `no_updates`, `started`, `running`, `successful`, `failed`, `postponed` (until the stove is off), `not_started` or `unknown`. The message of the fire+ (German) is an attribute. Disabled by default, read once a minute while enabled (otherwise every 10 minutes for the notices) |
| `Update search`        | Sensor        | When the fire+ looks for updates every week, e.g. "Mittwoch, 03:43 Uhr". Disabled by default |

### Notices

The integration shows notices under *Settings*, *Repairs*:

- **New software installed:** the firmware or web app version of the fire+ has changed, also while Home Assistant was not running (old and new version). Confirm it to remove it.
- **Software update waiting:** the fire+ has found an update and installs it as soon as the stove is in standby. The fire+ can not be asked whether an update is available without installing it, so this is the only hint before an update.
- **Software update failed:** the last update failed, with the message of the fire+.
- **fire+ was shut down:** after *Shut down*, until the fire+ answers again.

The notices about updates disappear when the fire+ reports another result. The update result is read every 10 minutes for this.

## Dashboard card

The integration ships a Lovelace card with an animated fire that follows the current combustion state, next to the values and controls of the fire+. The card is registered automatically, no resource has to be added. Right after the setup, reload the page once (F5) so that the card shows up in the card picker. Edit a dashboard, choose *Add card* and pick **Drooff fire+ Card**, or use YAML:

```yaml
type: custom:drooff-fireplus-card
```

The card editor detects the fire+ device and its entities automatically. Every value can be hidden, a picture of your own stove can be used, and optional graphics (temperature history, timeline, wood usage, draught gauge) can be enabled. All options are described in the [card documentation](docs/dashboard-card.md) ([Deutsch](docs/dashboard-card.de.md)).

### LED status, light strip and window shape

- Without a stove picture, a tile shows the state of the LED in the language of the card; it can be unticked in the editor under "Show".
- With a stove picture, the light strip with its three LEDs is drawn on top of it in the colour of the LED; a blinking state fades. It is on by default for the LIVERA 2 L, 2 M, Panorama M and Panorama L (`led_strip`), can be placed freely (`led_strip_position`) and unticked in the editor under "Show". `led_strip_debug` shows it for alignment.
- `stove_window_shape` adapts the fire to panes that are not rectangles, e.g. of corner stoves.
- Light strip, window and pane shape are preset for LIVERA 2 L, LIVERA 2 M, Panorama M and Panorama L.
- Choosing another stove model or a picture restores the default shape of the pane, which can then be adjusted.

## Blueprint: wood reminder

The integration installs the automation blueprint **Drooff fire+: Holz nachlegen / Add wood** to `blueprints/automation/drooff_fireplus_v2/` once Home Assistant has started, and updates it with new versions of the integration as long as you have not changed the file. Go to *Settings*, *Automations & scenes*, *Blueprints* and create an automation from it.

It reminds you when the fire+ asks for wood. *Wood required* and *wood urgently required* get separate actions, the urgent ones are optional and have their own section. By default only *wood urgently required* notifies, *wood required* can be switched on. Each kind of reminder can be sent as a message (Pushover, Telegram, mobile app or any other notify action or entity), as an announcement on Amazon Echo devices (integration Alexa Devices) and as any other actions. Every channel is optional. A reminder can wait until the status has held for a set time, and nothing is sent once the wood has been added or shortly after adding it. It also warns when the door is open too long or the chimney has too little draught. With one fire+ the sensors can stay empty, the blueprint finds them itself. Details are in the [blueprint documentation](docs/blueprint.md) ([Deutsch](docs/blueprint.de.md)).

The blueprint is labelled in German, English and French fold out under each description. Its default texts follow the selected language (German, English or French). If you change the installed file, your changes are kept and the integration no longer updates it. Delete the file to get the current version again at the next start.

## Origin and thanks

The idea and the foundation of this integration come from **Thorsten Ehlers ([@tehlers](https://github.com/tehlers))** and his [ha-drooff-fireplus](https://github.com/tehlers/ha-drooff-fireplus). He worked out how the fire+ web application talks to the stove, built the integration and maintained it with the help of its contributors. Without all this preparatory work, this fork and version 2 would not exist. Thank you very much!

Drooff fire+ V2 continues this work as an independent project, because the extensions became too large for the original repository. Please report problems with V2 [here](https://github.com/steigerbalett/ha-drooff-fireplus-v2/issues), not to the original project.

## Manual installation

1. Download `drooff_fireplus_v2.zip` from the [latest release](https://github.com/steigerbalett/ha-drooff-fireplus-v2/releases/latest).
2. Unpack it into `custom_components/drooff_fireplus_v2` in the `config` directory of your Home Assistant.
3. Restart Home Assistant.

## Upgrading from V1

V1 is the integration *Drooff fire+* (`drooff_fireplus`) from [tehlers/ha-drooff-fireplus](https://github.com/tehlers/ha-drooff-fireplus). V2 has its own domain `drooff_fireplus_v2`. It can be installed next to V1, but both would then poll the same fire+. To switch:

1. Under *Settings*, *Devices & services*, delete the V1 integration *Drooff fire+*. Do this **first**, so the new entities get the same entity IDs as before.
2. Uninstall V1 (*Drooff fire+*) in the Marketplace or in HACS.
3. Install V2 as described under [Installation](#installation) and set it up (see *Configuration*). With HACS, restart Home Assistant before the setup.

What carries over: Home Assistant keeps history and long-term statistics by entity ID, so with the same entity IDs your graphs continue. Dashboards and automations that use these entity IDs keep working. Check the entity IDs after the setup; an ID ending in `_2` means that an old entity still existed.

What does not carry over: settings changed in the options of the integration (polling interval, IPv4), entities you enabled, disabled or renamed by hand, and the device ID used by device triggers. Statistics of the integration (fires, reloads, wood) start again from the events the fire+ still has stored.

**Breaking change:** the operation status now has lower-case states (`wood_required` instead of `WOOD_REQUIRED`, …). Adapt your own automations, scripts and templates. Automations created from the V1 blueprint should be created again from the V2 blueprint *Drooff fire+: Holz nachlegen / Add wood*.

## Credits

- [Thorsten Ehlers (@tehlers)](https://github.com/tehlers): original integration [ha-drooff-fireplus](https://github.com/tehlers/ha-drooff-fireplus), on which this version is built
- All contributors of the original project
- Based on the [integration blueprint](https://github.com/ludeeus/integration_blueprint) by @ludeeus
- [DROOFF Kaminöfen GmbH & Co. KG](https://www.drooff-kaminofen.de/): logo and product pictures, used with kind permission

## Logo and pictures

The Drooff logo (`custom_components/drooff_fireplus_v2/brand/`) and the product pictures of the stoves are the property of

DROOFF Kaminöfen GmbH & Co. KG\
Keffelker Str. 40\
D-59929 Brilon\
Web: [www.drooff-kaminofen.de](https://www.drooff-kaminofen.de)\
Contact: [contact form](https://www.drooff-kaminofen.de/de/service/kontakt/)

They are used with the kind permission of Drooff. They are **not** covered by the MIT license of this project. The product pictures are in `pictures/stoves/`, small previews of them in `custom_components/drooff_fireplus_v2/frontend/stoves/`. They may only be used in this integration; the card loads a picture from this repository when it is chosen and may cut it out for display. Otherwise they must not be changed or used in any other way. Details are in [NOTICE.md](NOTICE.md) and the [license of the pictures](pictures/stoves/LICENSE.md).

## Disclaimer

> [!IMPORTANT]
> This integration is neither supported nor affiliated with Drooff. It is intended as a supplement to the official fire+ webapp and not a full replacement.
