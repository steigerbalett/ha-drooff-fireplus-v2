# Drooff fire+ Card

[← Back to the integration](../README.md)

A Lovelace dashboard card for the Home Assistant integration [Drooff fire+ V2](https://github.com/steigerbalett/ha-drooff-fireplus-v2). It shows an animated fire whose size follows the current combustion state, next to the values and controls of the fire+ combustion control.

**[Deutsche Anleitung](dashboard-card.de.md)**

![Overview](images/overview.png)

## Features

- **Realistic fire animation** (canvas particle system with flame tongues and sparks, kept light: 20 frames per second, paused while the card is not visible) in a combustion chamber lined with **three white fire-clay plates** like in Drooff stoves (back wall and two side walls), side walls in perspective, soot marks and flickering firelight. Light or dark brick walls can be selected instead.
- **Split firewood**: 25 cm beech logs with bark, fibres, knots and growth rings. They char and glow while burning. The fire follows the chamber temperature and the operation status:
  - *Off*: cold logs, faint embers while the stove is still warm
  - *Heating up*: the flame grows with the heating progress
  - *Regular*: flame size according to the temperature
  - *Add wood / add wood now*: smaller flame, charred logs
  - *Ember preservation*: dark red, slowly breathing ember bed without flames
  - *Ember burndown*: bright glowing embers with small flames and sparks
- Door open: dashed, pulsing frame around the window
- Operation status as coloured badge
- Alarm banner, only visible while something is wrong: errors of the fire+ (draught warning errors "chimney draught too low" and "no chimney draught" marked as such), door open too long, particle filter problem
- Temperature with target and maximum, heating progress, air slider, chimney draught
- **Recommended wood load shown as logs** (stack of split logs, half a log is drawn smaller)
- **Optional: a picture of your stove** – the fire is then shown inside its window (default is the open fireplace)
- **LED of the fire+**: without a stove picture a tile shows its state in the language of the card (`Yellow, blinking`, …). On a stove picture the **light strip** with its three LEDs lights up in that colour, a blinking state fades
- **Stove model selection** for all Drooff fire+ stoves: applies the optimal draught range and offers the product pictures of Drooff, which come with the integration
- Burn rate (1–6 or 1–7, only Eco and Power on stoves with the Blue Angel label) and ember burndown can be changed directly in the card (`controls: false` turns this off). Like the fire+ web app, controls are locked while a remote control, room controller or the panel controls the fire+
- **Click for details**: a click on a value opens the dialog of its entity with history and settings, like an entities card (`more_info: false` turns this off)
- **Estimated output in kW** next to the burn rate, only when a stove model is chosen: the fire+ reports no kW, so the card spreads the output range of the model (for example 3–6 kW) evenly over the stages. Stoves with two values (Eco / Power) show the lower value for the lower stages and the higher one for the upper stages. Hide it with `burn_rate_kw`
- Settings and diagnostics of the fire+: LED on/off, LED brightness and volume (with slider), Wi-Fi signal, Ethernet link, operating time
- **Automatic detection**: the card editor finds the fire+ device and all of its entities and preselects everything your device provides under “Show”. Unticking hides the value. The detected entities are listed under “Entities” and can be changed.
- **Chimney draught as gauge** (optional, `draught_gauge` under the additional graphics, like the temperature ring): scale from +10 Pa (left) to −30 Pa (right). The fire+ reports the draught as negative pressure, so negative values are good. Zones: +10 to 0 red (overpressure), 0 to −12 grey (weak draught), −12 to −20 dark green (optimal), −20 to −30 light green (OK, strong draught). Everything adjustable under “Advanced: draught”
- **Additional graphics** (each optional, off by default):
  - `temp_history` temperature history of the last hours with target line (from the HA recorder)
  - `timeline` burn timeline as coloured band with legend
  - `wood_usage` estimated wood usage per day (every heating up / adding wood counts as one load with the wood load recommended at that time, otherwise `wood_per_load`)
  - `heating_ring` glowing progress ring around the window while heating up
  - `temp_ring` temperature as ring with target and maximum markers
  - `draught_gauge` chimney draught as gauge instead of a tile (see above)
- **Simulate fire**: button in the card editor that plays all phases once in the preview without touching the stove
- **°C or °F**: by default the card shows temperatures in the unit of the temperature sensor, which follows the unit system of Home Assistant or the unit chosen in the settings of the entity. **Temperature unit** (`temperature_unit`) sets °C or °F for the card only
- **Languages**: German, English, Dutch, French, Italian, Polish, Czech, Danish – automatically from the user language or fixed (`language`). Any other language can be added with your own language code and `translations`.
- Card version is shown at the bottom of the card editor, next to the links **Report a problem** and **Suggest an idea**. They open the forms of the repository on GitHub; a problem report already lists the versions of the integration, the card, the fire+ software and Home Assistant. Nothing is sent automatically, and no serial number or address of the fire+ is included
- The animation pauses while the card is not visible

## Installation

The card is part of the Drooff fire+ integration and is loaded automatically once the integration is set up. The browser loads it when the page loads, so after setting up the integration (for example from the Marketplace without a restart) reload the page once (F5); in the Companion app close and open the app. No resource has to be added and HACS does not need a separate entry.

Then edit a dashboard → *Add card* → **Drooff fire+ Card**, or in YAML:

```yaml
type: custom:drooff-fireplus-card
```

Everything else is detected automatically.

## Options

| Option | Default | Description |
| --- | --- | --- |
| `title` | device name | Heading |
| `language` | `auto` | `auto` (user language), `de`, `en`, `nl`, `fr`, `it`, `pl`, `cs`, `da` or any own code (e.g. `es`) |
| `translations` | – | Own texts that override the built-in ones; missing texts fall back to English (see [template](examples/translations-template.yaml)) |
| `device` | first fire+ device | Device id, only needed with several stoves |
| `temperature_unit` | `auto` | Unit of the temperatures in the card: `auto` (like the temperature sensor), `celsius` or `fahrenheit` |
| `min_temperature` | `80` | Chamber temperature below which no flame is shown. In YAML always °C; the editor shows and takes it in the unit of the card (°C or °F) |
| `max_temperature` | `600` | Temperature for the full flame, in YAML always °C like `min_temperature` |
| `log_weight` | `0.9` | Weight of one log in kg (converts the wood load into logs) |
| `wall` | `chamotte` | Chamber background: `chamotte` (three fire-clay plates like in Drooff stoves), `bricks_light`, `bricks_dark` |
| `stove_image` | – | Picture of the stove (file picker in the editor, or a URL like `/local/stove.png`). Without it the open fireplace is shown |
| `stove_model` | – | Drooff model, sets the optimal draught range in the editor: `andalo3s`, `andalo3m`, `andalo3l`, `aprica2`, `arola`, `brunello2s`, `brunello2m`, `brunello2l`, `catania`, `forano`, `garda`, `imola`, `livera2m`, `livera2l`, `liverapm`, `liverapl`, `varese2w`, `varese3`, `varese3w` |
| `stove_window` | `{left: 20, top: 20, width: 60, height: 40}` | Position of the window in the picture, in percent of width/height |
| `stove_window_radius` | `4` | Corner radius of the window in px |
| `stove_window_soft` | `false` | Set for the pictures of Drooff chosen in the editor: the window is the clear glass, the fire lies under the printed border of the glass |
| `stove_picture` | – | Picture of Drooff chosen in the editor |
| `stove_picture_rev` | – | Version of that picture. If the integration brings a newer one, the card shows it at once (loaded once per browser), the editor puts it into the card, save to keep it |
| `stove_window_shape` | set for LIVERA 2 M, 2 L, Panorama M and Panorama L, else a rectangle | Shape of the pane, for corner stoves. How far the edges move in, in percent of the window height: `shape_top_left`, `shape_top_mid`, `shape_top_right`, `shape_bottom_left`, `shape_bottom_mid`, `shape_bottom_right`; `shape_corner` is the place of the corner in percent of the window width. Another stove model or a newly chosen picture starts with its own default |
| `stove_window_debug` | `false` | Shows the window as red frame for alignment, with a shape also the dashed rectangle it is cut from |
| `led_strip` | `true` for LIVERA 2 M, 2 L, Panorama M and Panorama L, else `false` | Light strip on the stove picture. In the editor under “Show” |
| `led_strip_position` | measured for the *LIVERA* pictures, else at the lower edge of the picture below the middle of the window | Place of the light strip: `led_x` and `led_y` (its middle, percent of the picture), `led_length` (percent of the picture width), `led_angle` (degrees clockwise, 0 = horizontal, 90 = top to bottom), `led_size` (size of the LEDs in px). Another picture or stove model starts with its own default |
| `led_strip_debug` | `false` | Shows the light strip steadily in turquoise for alignment, also while the LED is off |
| `draught_min` / `draught_max` | `-30` / `10` | Gauge scale in Pa (strong draught on the right, overpressure on the left) |
| `draught_optimal_from` / `draught_optimal_to` | `-12` / `-20` | Optimal range in Pa (dark green). Between 0 and `draught_optimal_from` is grey, beyond `draught_optimal_to` light green, above 0 red |
| `draught_show_optimal` | `false` | Shows the optimal range as a small, muted text below the current draught (gauge only) |
| `draught_partial_load` | `false` | **Experimental.** At partial load (burn rate 1–3, 1–4 with firmware 1.x) the optimal range starts at `draught_optimal_from_partial` |
| `draught_optimal_from_partial` | – | Start of the optimal range at partial load, only with `draught_partial_load: true`. Set when you choose a stove model with a partial-load value |
| `graphics` | `[]` | Additional graphics: `temp_history`, `timeline`, `wood_usage`, `heating_ring`, `temp_ring`, `draught_gauge`. Until card 1.0.13 the gauge was `draught_display: gauge`, such configurations keep working |
| `history_hours` | `6` | Time span of temperature history and timeline in hours |
| `wood_days` | `7` | Number of days for the wood usage |
| `wood_per_load` | `2` | kg per load if there is no wood load sensor |
| `controls` | `true` | Burn rate, ember burndown, LED, brightness and volume can be changed in the card |
| `more_info` | `true` | A click on a value opens the dialog of its entity with history and settings. On LED and ember burndown only the label opens it, the tile itself switches. A click on the fire opens the operation status |
| `layout` | `auto` | `auto` (narrow = stacked), `horizontal`, `vertical` |
| `hide` | `[brightness, volume, wifi, ethernet]` | Hidden elements, see below |
| `entities` | automatic | Assign entities manually, e.g. `temperature: sensor.stove_temperature` |
| `flame_intensity` | – | Fixed flame size (0–1), e.g. for testing |

Without `hide`, LED brightness, volume, Wi-Fi and Ethernet are hidden and everything else is shown; `hide: []` shows everything. Values for `hide`: `flame`, `led_strip` (light strip on the stove picture), `led_status` (tile with the state of the LED, only without a stove picture), `name`, `status`, `temperature`, `target_temperature`, `max_temperature`, `heating_progress`, `burn_rate`, `burn_rate_kw` (only the estimated kW), `air_slider`, `draught`, `wood_load`, `wood_logs` (only the log graphic), `door`, `ember_burndown`, `error`, `operating_time`, `led`, `brightness`, `volume`, `wifi`, `ethernet`.

Keys for `entities`: `operation_status`, `temperature`, `target_temperature`, `heating_progress`, `air_slider_position`, `draught`, `weight`, `error_message`, `operating_time`, `burn_rate`, `ember_burndown`, `error`, `door_open`, `led`, `brightness`, `volume`, `wifi_signal_strength`, `ethernet_link`, `control_mode`, `door_open_too_long`, `filter_problem`, `filter_status`.

Values your stove does not provide (e.g. wood load on older devices, heating progress outside of heating up) are hidden automatically.

A complete dashboard example is in [examples/dashboard.yaml](examples/dashboard.yaml).

## Picture of your stove

![Stove picture](images/stove-picture.png)

1. Edit the card, click **Choose picture …** in the section **Stove picture** and select a front photo of your stove (white background works best, e.g. the product picture of the manufacturer).
2. The card scales the picture down, makes a white background transparent, crops it to the stove and **detects the window automatically**. The red marker in the preview shows where the fire will appear.
3. Fine-tune under **Window** (left/top/width/height in percent, corner radius) if necessary, and under **Window: shape of the pane** if the pane is not a rectangle.
4. **Remove** switches back to the open fireplace.

The picture is stored in the card configuration (typically 10–60 KB), nothing has to be copied to `/config/www`. A URL works as well:

```yaml
stove_image: /local/stove.png
stove_window: { left: 12, top: 37, width: 70, height: 27 }
stove_window_radius: 6
```

Please only use pictures you are allowed to use; product photos are usually copyrighted by the manufacturer.

## Stove model

Under **Stove picture → Stove model (Drooff)** you can choose your Drooff model (all wood stoves that support fire+). The card then applies the optimal draught range of that model: from its minimum draught (12 Pa according to Drooff’s technical information, 13 Pa for AROLA 2 and GARDA 2) to −20 Pa, above which Drooff requires a draught limiter. For BRUNELLO 2, CATANIA, GARDA 2 and AROLA 2 Drooff specifies only 6 Pa at partial load, so with the experimental option “Consider partial load” (Advanced, off by default) the optimal range for these models starts at −6 Pa at burn rate 1–3. That burn rates 1–3 match Drooff’s partial load is an assumption. Drooff still requires the chimney to provide 12 to 20 Pa. You can still change the values under “Advanced: draught”.

Then narrow down your stove step by step (83 product pictures of Drooff, for every model): **Version** (e.g. APRICA 2, Trend, Plus or BRUNELLO 2 L Groove), **Variant** (e.g. steel, steel with cladding, cladding, StilBeton) and **Colour**. Version and variant only appear when the model has more than one. The colours are shown as small previews with their name. A click loads the picture from the GitHub repository of the integration (`pictures/stoves/`); only the previews are part of the integration. The card cuts the picture out, stores it in the card configuration and uses the window measured for it, with a soft edge so the animated fire blends into the glass. Choosing a picture needs internet access once, the card itself does not load anything from the internet afterwards. **Choose picture …** uses your own photo instead.

For a model without a supplied picture the card links to the product page at Drooff and explains how to get the picture into the card:

1. Open the product page and choose the variant you have.
2. Right-click the cut-out product picture (stove without background), choose “Save image as …” and save it on your device.
3. Click **Choose picture …** in the card editor and select the file. The background is removed and the window is detected automatically.

The product pictures are the property of

DROOFF Kaminöfen GmbH & Co. KG\
Keffelker Str. 40\
D-59929 Brilon\
Web: [www.drooff-kaminofen.de](https://www.drooff-kaminofen.de)\
Contact: [contact form](https://www.drooff-kaminofen.de/de/service/kontakt/)

They are used with the kind permission of Drooff and may only be used in this integration. Apart from the cut-out by the card and the previews they must not be changed or used in any other way (see [NOTICE.md](../NOTICE.md) and [pictures/stoves/LICENSE.md](../pictures/stoves/LICENSE.md)). The model list and draught values come from Drooff’s catalogue and technical information and may be outdated; the technical documentation of your stove always takes precedence.

```yaml
stove_model: brunello2l
```

## Chimney draught gauge

![Draught gauge](images/draught-gauge.png)

## Additional graphics

![Graphics](images/graphics.png)

`temp_history`, `timeline` and `wood_usage` read the Home Assistant history (recorder) and are refreshed every 5 minutes. The wood usage is an estimate.

## Own language

Type your own language code under **Language** in the card editor (e.g. `es`) and enter the texts under **Advanced: language / custom translation**. In YAML:

```yaml
type: custom:drooff-fireplus-card
language: es
translations:
  temperature: Cámara de combustión
  burn_rate: Potencia
  status:
    REGULAR: Funcionamiento normal
    WOOD_REQUIRED: Añadir leña
```

[examples/translations-template.yaml](examples/translations-template.yaml) lists all keys with the English texts, [examples/translations-example-de.yaml](examples/translations-example-de.yaml) shows a complete translation using German as example. `translations` also works with built-in languages to change single texts. Pull requests with new languages are welcome, see [Translating](translating.md).

## Disclaimer

This card is neither supported by nor affiliated with Drooff. Drooff and fire+ are trademarks of their respective owner.

## License

See [LICENSE](../LICENSE).
