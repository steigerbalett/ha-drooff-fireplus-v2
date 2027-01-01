# Changelog

## 2027.1.1-beta.2

- The integration is now also available in **Dutch, Italian, Polish, Czech and Danish**: setup, entity names, states and messages. With one of these languages in Home Assistant, the entities get translated names. Existing entity ids and names you set yourself stay.
- Dashboard card 1.0.27: the **editor of the card is complete** in these five languages, before it was partly English.
- **Adding a language is easier:** the texts of the card are now in one JSON file per language instead of in the JavaScript, like those of the integration. How it works is described in [Translating](https://github.com/steigerbalett/ha-drooff-fireplus-v2/blob/main/docs/translating.md). The card only loads the language it shows, and it is English if the file can not be loaded.
- The five languages were not checked by native speakers. Corrections are welcome.
- Examples for own translations: `on` and `off` are now in quotes, dashboards in YAML mode need this. The examples now contain all texts.
- Unchanged copies of the blueprint are updated automatically, existing automations keep their settings.

## 2027.1.1-beta.1

- Dashboard card 1.0.26: a **window shape** adjusted by hand no longer stays when another picture of the same stove model or your own photo is chosen. Before, the fire did not fit the pane of the new picture, for example after changing from the handle on the left to the handle on the right. Every picture now starts with its own shape, like the window already did.
- Does a card still show a shape that does not fit? Choose the picture again in the editor, this restores its window and shape. An adjusted shape stays as long as no picture or other model is chosen.
- Unchanged copies of the blueprint are updated automatically, existing automations keep their settings.

## 2027.1.0

### 🎆 Happy New Year 2027! 🎆

**Thank you, @t3kliteon!** The LED status, the light strip and the window shape of this release are a contribution from [#19](https://github.com/steigerbalett/ha-drooff-fireplus-v2/pull/19).

**Danke, @t3kliteon!** LED-Status, Lightstripe und Scheibenform in dieser Version sind ein Beitrag aus [#19](https://github.com/steigerbalett/ha-drooff-fireplus-v2/pull/19).

This release brings together the betas 2026.12.3-beta.1 and beta.2. Coming from 2026.12.2:

- New in this version, dashboard card 1.0.25: the **LED tile is translated**. It shows the state of the LED in the language of the card (German, English, French, Dutch, Italian, Polish, Czech, Danish), for example `Yellow, blinking` instead of `Gelb blinkt`. Own texts are possible with `led_status` and `led_states` under `translations`. The tile is shown on cards without a stove picture.
- New sensor **LED status**: the state of the LED as the fire+ reports it, for example `Gelb blinkt`. It is not translated, so automations work in every language.
- **Light strip** on the stove picture: its three LEDs light up in the colour of the LED, a blinking state fades. It is on by default for *LIVERA 2 M*, *2 L*, *Panorama M* and *Panorama L*. For every other stove with a picture it can be ticked in the editor under “Show”. It lies under the stove and can be moved, turned and resized.
- **Window shape** for corner stoves: the fire follows the pane instead of a rectangle. Preset for the four *LIVERA* models, adjustable for all others.
- Cards that already show a picture of one of these *LIVERA* models take the new window by themselves. A window you adjusted stays as it is.
- Unchanged copies of the blueprint are updated automatically, existing automations keep their settings.

## 2026.12.3-beta.2

- Dashboard card 1.0.24: the **light strip** now lies **under the stove** by default, at the lower edge of the stove picture. Before, it was drawn across the front of many stoves (*BRUNELLO*, *GARDA*, *FORANO*, *IMOLA*, …). This applies to all stoves whose place was not measured and to your own photos. The measured places of *LIVERA 2 M*, *2 L*, *Panorama M* and *Panorama L* stay, and so does a strip you moved yourself.
- Unchanged copies of the blueprint are updated automatically, existing automations keep their settings.

## 2026.12.3-beta.1

**Thank you, @t3kliteon!** The LED status, the light strip and the window shape are a contribution from [#19](https://github.com/steigerbalett/ha-drooff-fireplus-v2/pull/19).

- New sensor **LED status**: the state of the LED as the fire+ reports it, for example `Gelb blinkt`. It is not translated. The attribute `led_status` of the operation status stays.
- Dashboard card 1.0.23: the **light strip** with its three LEDs lights up on the stove picture in the colour of the LED, a blinking state fades. It is on by default for *LIVERA 2 M*, *2 L*, *Panorama M* and *Panorama L*. For every other stove with a picture it can be ticked in the editor under “Show”, and it can be moved, turned and resized.
- Card without a stove picture: a new tile shows the state of the LED. Untick *LED status (tile)* under “Show” to hide it.
- **Window shape** for corner stoves: the fire follows the pane instead of a rectangle. Preset for the four *LIVERA* models, adjustable for all others.
- Cards that already show a picture of one of these *LIVERA* models take the new window by themselves. A window you adjusted stays as it is.
- Unchanged copies of the blueprint are updated automatically, existing automations keep their settings.

## 2026.12.2

This release ends the beta phase of 2026.12.2. Coming from 2026.12.1:

- Blueprint: **a reminder survives a restart of Home Assistant.** After the start it only waits for the rest of the time (*Melden, wenn … seit*) and then checks the door, the temperature and the last reload as usual. The same applies when the integration is reloaded or the connection to the fire+ was lost for a while.
- Operation status: new attributes **`status_since`**, **`previous_status`** and **`interrupted_at`**, stored across restarts.
- Unchanged copies of the blueprint are updated automatically, existing automations keep their settings.

**Security:** the integration has no Python requirements of its own and needs no security update. But please update Home Assistant itself to **2026.12.2 or newer**: older versions contain [critical vulnerabilities in the orjson library](https://www.home-assistant.io/blog/2026/12/11/critical-security-update-in-home-assistant-2026-12-2/).

## 2026.12.2-beta.1

- Blueprint: **a reminder survives a restart of Home Assistant.** Before, a restart ended a waiting reminder, and a stove that asked for wood during the restart was not reported at all. Now the blueprint goes on after the start: it only waits for the rest of the time (*Melden, wenn … seit*) and then checks the door, the temperature and the last reload as usual. A reminder that was already due before the restart was sent then and does not come again, unless it was still waiting for the temperature to drop. The same applies when the integration is reloaded or the connection to the fire+ was lost for a while.
- For this the operation status has the new attributes **`status_since`** (since when the status holds), **`previous_status`** and **`interrupted_at`** (when the fire+ was last seen before the restart), stored across restarts.
- After a restart, a reminder that waited from before takes the door opening from the event log (*Last reload*) instead of holding back for the door, whose sensor the restart changed.
- Unchanged copies of the blueprint are updated automatically, existing automations keep their settings.

## 2026.12.1

**Thank you, DROOFF!** Many thanks to DROOFF Kaminöfen GmbH & Co. KG for the official product pictures of their stoves and the permission to use them in this integration. The dashboard card now shows all stoves in the official pictures, with many more variants and colours.

**Danke, DROOFF!** Vielen Dank an die DROOFF Kaminöfen GmbH & Co. KG für die offiziellen Produktbilder ihrer Öfen und die Erlaubnis, sie in dieser Integration zu verwenden. Die Dashboard-Karte zeigt jetzt alle Öfen in den offiziellen Bildern, mit vielen weiteren Varianten und Farben.

This release brings together the betas 2026.12.1-beta.1 to beta.7. Coming from 2026.12.0:

- Dashboard card 1.0.22: **official DROOFF pictures** in a higher resolution for all stoves, a sharper icon, and **125 more pictures** to choose from (wood compartment doors, birch handles, MagicBlack glass, benches and shelves of *Livera*, …). New pictures for *Imola 40*, *Imola SP 60* and *Varese 3 W*, new stove model **VARESE 2 W**. See beta.5 and beta.6 below.
- The window of every picture is the **clear glass** of the fire door, and the fire burns **behind the printed border** of the glass. A picture with MagicBlack glass shows a dark window when the stove is off.
- **Pictures update by themselves:** a card with a Drooff picture of an older version shows the new picture right away. Open the card in the editor and save to store it in the card. Own photos stay as they are.
- Blueprint: the notification *Holz nachlegen* / *Dringend* **disappears when the door is opened**, *Holz nachlegen* **waits 3 minutes** by default, and you can wait until the temperature is a set number of degrees **below the target temperature**. Echo announcements go through **Alexa Devices** only (choose your Echos again if you used Alexa Media Player).
- Operation status: new attribute `led_status`, and the diagnostics list the last 100 LED changes.
- Unchanged copies of the blueprint are updated automatically, existing automations keep their settings.

## 2026.12.1-beta.7

- Card: the window of every Drooff picture is measured again and is now the **clear glass** of the fire door, without its printed border (e.g. *Brunello 2 L*: the fire no longer reaches into the black print below the glass).
- The fire now lies **behind the printed border of the glass**: the card draws the picture once more over the fire, with a hole for the clear glass. The fire reaches a little under the print and fades out there.
- **New pictures after an update:** a card with a Drooff picture of an older version shows the new picture and window right away (loaded once per browser from GitHub). Open the card in the editor and save, then the new picture is stored in the card. New option `stove_picture_rev` (set by the editor).
- Own photos keep working as before.

## 2026.12.1-beta.6

- Card editor: **125 more pictures** from the official DROOFF pictures to choose from, shown as further colours of the variant:
  - *Aprica 2* (also Trend, Stahl, Trend Stahl), *Arola* and *Arola Edition*: with wood compartment door.
  - *Aprica 2 Plus* / *Plus Trend*: with wood compartment door, with top compartment door, or both. *Aprica 2 Edition Trend*: wood compartment door with glass.
  - *Brunello 2*, *Catania*, *Forano*: with birch handle. *Brunello 2 L* / *Groove*: with MagicBlack glass.
  - *Livera 2 M / L* and *Livera Panorama M / L*: with oak bench, wood shelves (with doors, open, both) and kjub shelves, left or right; *Livera 2 M* also with stainless steel controls.
- New pictures: *Imola 40* PremiumGrey and *Imola SP 60* PremiumWhite (each also with wood compartment door), *Varese 3 W* in PremiumWhite, SandStone, Speckstein and StilBeton.
- New stove model **VARESE 2 W** (7.5 / 10.5 kW, 12 Pa) with 6 colours.
- *Forano NatStone*: the window of the picture fits the glass again.
- The card shows its own fire in the window of every picture, so a picture with MagicBlack glass shows a dark window when the stove is off and the flames when it burns.

## 2026.12.1-beta.5

- Card: all product pictures of the stoves are replaced by the **official cut-out pictures of DROOFF** in a higher resolution (up to 640 px high instead of 480 px with an empty border). The window of each picture (fire area) is adjusted to the new pictures.
- The pictures are stored more efficiently: `pictures/stoves/` shrinks from about 6.5 MB to about 1.5 MB, the previews in the integration stay at about 130 KB. *Aprica 2 Speckstein*, *Aprica 2 Trend SP NatStone handpoliert* and *Imola Stahl schwarz* keep their picture, there is no new one for them yet.
- New icon from the official DROOFF logo (sharper).
- A picture chosen before stays in the card. To get the new picture, choose the stove again in the card editor.

## 2026.12.1-beta.4

- Blueprint: Echo announcements only go through the integration **Alexa Devices** (notify entities such as `notify.echo_dot_wohnzimmer_1_sprechen`, sent with `notify.send_message`), for *Holz nachlegen* and *Dringend*. The fields for *Alexa Media Player* (`media_player` devices and the type announce/TTS) are gone.
- **If you used Alexa Media Player:** your automation keeps running, but no longer announces on the Echos. Choose the Echos again in *Echo: Geräte (Alexa Devices)*.

## 2026.12.1-beta.3

- Blueprint: **"Holz nachlegen" waits 3 minutes** by default (*Melden, wenn "Holz nachlegen" seit*, before 0), so a short yellow phase, e.g. while reheating after adding wood, stays silent. "Dringend" still notifies right away. Automations that set their own time keep it.
- Blueprint: new section *Erst melden, wenn die Temperatur gefallen ist* / *Notify only once the temperature has dropped*: optionally wait until the temperature is a set number of degrees **below the target temperature** of the fire+ (sensors *Temperature* and *Target temperature*, firmware 2.4 or newer). Applies to "Holz nachlegen" and "Dringend", 0 = off (default). If the status changes first, nothing is sent.

## 2026.12.1-beta.2

- To check when the fire+ asks for wood: the operation status has the new attribute **`led_status`**, the LED status exactly as the fire+ reports it (`Gelb` = wood required, `Gelb blinkt` = urgent, …). The history of Home Assistant shows it next to the stove and its web app.
- The **diagnostics** list the last 100 changes of the LED status with time, temperature, max. and target temperature, air slider, door, wood load and the raw panel values at that moment.
- An LED status the integration does not know is logged once as a warning, the operation status shows *unknown*. Spaces around the LED status are ignored.

## 2026.12.1-beta.1

- Blueprint: the notification **"Holz nachlegen" / "Dringend Holz nachlegen" disappears when the door is opened**, not only after the set time. New setting *Benachrichtigung beim Öffnen der Tür entfernen* / *Remove the notification when the door is opened* at the top of the blueprint (on by default). It reacts to the sensor *Door open* (firmware 2.4 or newer) and to a reload in the event log of the fire+ (sensor *Last reload*), so a door opened and closed between two polls counts too. It also works when the time is set to 0. The warnings *door open too long* and *too little draught* still disappear only after the set time.
- Like the time, this applies to the preset action *notify.persistent_notification* with its `notification_id`. Existing automations get the setting switched on; an unchanged copy of the blueprint is updated automatically.

## 2026.12.0

- **New version numbers** like Home Assistant: year.month.number (2026.12.0, 2026.12.1, …, 2027.1.0). Home Assistant and HACS see 2026.12.0 as newer than every 2.0.x version, the update is offered as usual. Betas are named like `2026.12.1-beta.1`. The integration stays *Drooff fire+ V2*.
- Blueprint: the **notification in Home Assistant disappears after one hour** instead of staying until it is dismissed. New setting *Benachrichtigung in Home Assistant entfernen nach* / *Remove the Home Assistant notification after* at the top of the blueprint (default 1 hour, 0 = stays as before). Each notification has its own id and its own hour, a newer one does not remove an older one early.
- This applies to the preset action *notify.persistent_notification*, which unchanged automations use. If you changed the actions of an automation, add `data: { notification_id: "{{ notification_id }}" }` under `data` of your *notify.persistent_notification* action, otherwise that notification stays as before. Pushover, the mobile app and Echo are not affected.
- The notification is removed by the running automation. If automations are reloaded (for example after saving one) within that hour, it stays until it is dismissed; a restart of Home Assistant removes notifications anyway.
- Setup dialog easier to follow: German texts use *du* throughout, the host field explains that `fire` usually works and where to find the IP address otherwise (the misleading `.local` hint is gone), and the polling interval explains what it does.
- When the fire+ cannot be reached, the setup dialog shows a short checklist (same network, web app opens with its IP address, IP address instead of the name, keep *Force IPv4* on). French texts use *vous* like Home Assistant.

## 2.0.11

- Installations with the beta **2.0.10b3** now see the update. Home Assistant cannot compare `2.0.10b3` with `2.0.10` and showed no update; 2.0.11 is recognised as newer. Apart from that, 2.0.11 is the same as 2.0.10; coming from 2.0.9 or older, see the changes of 2.0.10 below (taller flames, door holds the reminder back, landscape phones).
- Betas are now numbered `2.0.12-beta.1` instead of `2.0.12b1`, so Home Assistant and HACS show the update from a beta to the next beta and to the release.

## 2.0.10

- Dashboard card 1.0.19: **taller, slimmer flames** (#11). The flames rise faster and higher and stay a bit closer to the middle of the logs.
- Dashboard card: the flame animation needs **less computing power**. It is only decoration: it runs at 20 instead of 30 frames per second and uses at most 1.5x resolution on HiDPI screens. It still stops when the card is not visible.
- Dashboard card: browsers **keep the card file** (about 190 KB) instead of asking for it again at every start of the frontend. Its address carries the version and a hash of the file, so an update is still loaded at once.
- Dashboard card: **phones in landscape** show the whole stove. The stove picture and the fire are never taller than the screen below the header of Home Assistant; before, a tall stove picture could be cut off at the bottom of the screen.
- Dashboard card: with **Side by side** on a narrow card, the chimney draught gauge no longer cuts off its value on the right. If there is no room next to the gauge, the value is shown below it.
- Dashboard card: the **burn rate** keeps a number and its unit together (*4 / 6* and *≈ 4.8 kW*). If the line is too narrow, the whole value moves below the label instead of breaking between number and unit.
- Blueprint: **the door holds the reminder back.** If the door of the fire+ is open or was opened shortly before, *wood required* and *urgent* wait until the door has been closed for 10 minutes (new setting *Nach dem Öffnen der Tür zurückhalten für* / *Hold back after the door was opened for* in *After adding wood*, 0 = off). If the fire+ shows another status by then, because the new wood burns, nothing is sent. Before, an open door dropped the reminder, a door closed shortly before did not count.
- Blueprint: *No reminder after adding wood for* (sensor *Last reload*) is 15 instead of 30 minutes by default. Automations that set their own time keep it.
- Blueprint: the automation runs in parallel mode, so a reminder that waits for the door does not delay the warnings.
- Existing automations keep their settings, an unchanged copy of the blueprint is updated automatically.

## 2.0.9

- Dashboard card 1.0.15: the chimney draught gauge is switched on like the temperature ring, as **Chimney draught as gauge** (`draught_gauge`) in the list of additional graphics (#15). The separate setting *Draught display* (`draught_display`) is gone. Cards with `draught_display: gauge` keep their gauge, the editor stores it as `draught_gauge` at the next change.
- Dashboard card: the additional graphic *Air slider as flap* (`air_flap`) is removed (#15). The air slider is shown as a bar with its value, as without the graphic. Cards that had it switched on simply no longer show the flap.
- Temperatures in °F (#13): the sensors *Temperature* and *Target temperature* already follow the unit system of Home Assistant or the unit chosen in the settings of the entity. The attribute `max_temperature` of *Temperature* now follows that unit too, instead of always being °C.
- Dashboard card: new setting **Temperature unit** (`temperature_unit`): *As in Home Assistant* (default, the unit of the temperature sensor), °C or °F. Temperature, target and maximum, the temperature ring and the temperature history use it. The editor also shows the flame thresholds (*Temperature without flame*, *Temperature for full flame*) in this unit; in YAML they stay in °C, so existing cards keep their values.
- Feedback (#6): the card editor has the links **Report a problem** and **Suggest an idea** next to its version. They open the forms on GitHub, a problem report already lists the versions of the integration, the card, the fire+ software and Home Assistant (no serial number, no address). Nothing is sent automatically. The bug form has a new field *Versions* for this.
- Dashboard card: with a stove model chosen, the burn rate also shows an **estimated output in kW** (for example *3 / 6 ≈ 4.2 kW* on a 3–6 kW stove). The fire+ reports no kW, so the card spreads the output range of the model evenly over the stages, the value is only a guide. Hide it with `burn_rate_kw` (*Estimated output (kW)* under *Show*).
- The notice about a failed software update links to a new bug report with *Learn more*.
- Blueprint: **wait until the status has held** instead of a delay per channel. *Notify when "wood required" has been shown for* and *Notify when "urgent" has been shown for* (one time per section, default 0 = right away) run all channels of the section once the fire+ has shown the status that long without a break.
- **Changed behaviour:** the delays of each channel (*Message: delay*, *Echo: delay*, *Other actions: delay*) are gone. Existing automations keep working but send right away until the time of the section is set.
- Blueprint: **no reminder right after adding wood**. After adding wood the fire+ may still show *wood required* or even change to *urgently required* until the new wood burns. New collapsed section *After adding wood*: if the sensor *Last reload* (from the event log of the fire+) shows wood added within 30 minutes (adjustable, 0 = off) before the status began, or the door is open, neither reminder is sent. The sensor is found automatically.
- Blueprint tidied up: English and French texts fold out under each German description (*English · Français*), the wood load settings moved into their own collapsed section *Wood load in the message*, shorter descriptions. The automation now runs in queued mode.
- Dashboard card: a click on a value opens the dialog of its entity (history, settings), a click on the fire the operation status. On LED and ember burndown only the label opens it, the tile itself still switches. `more_info: false` (*Clicking a value opens its entity* in the editor) turns it off.
- The link *Visit* on the device page uses the IPv4 address the integration reaches the fire+ at, instead of its host name. Over IPv6, which browsers prefer for `fire` or `fire.local`, the fire+ shows its Wi-Fi setup portal instead of the web app.

## 2.0.8

- Notices under *Settings*, *Repairs* about the software of the fire+ (#7): new software installed (old and new version, also when it was installed while Home Assistant was not running), update waiting until the stove is in standby, update failed. The fire+ can not be asked whether an update is available without installing it; a waiting update is the only hint before an update. For these notices the update result is read every 10 minutes, also when its sensor is disabled.
- New button *Shut down* (configuration, disabled by default): shuts down the fire+ like *fire+ ausschalten* in its web app, only in standby. Afterwards the fire+ may be disconnected from the power supply after 2 minutes, it only starts again when its power supply is switched off and on. A notice shows this until the fire+ answers again.
- The device page shows the new firmware version right after an update, without a reload.
- Blueprint *Holz nachlegen / Add wood*: new collapsed section *Weitere Warnungen / Other warnings* with two warnings (#10): the door is open too long (sensor *Door open too long*) and the chimney has too little or no draught (sensor *Error message*, states *Chimney draught too low* and *No chimney draught*). Each has its own switch **Bei zu lange offener Tür warnen** (*Warn when the door is open too long*) and **Bei zu wenig Kaminzug warnen** (*Warn when the chimney draught is too low*) and its own message, default texts in German, English and French. They run the actions of *wood urgently required* (default) or *wood required*, right away and without wood load.
- Blueprint: with exactly one fire+ the sensors can stay empty (#9). **Betriebsstatus** (*Operation status*) is no longer required: left empty, the blueprint uses the only sensor of the integration with the state *wood urgently required*. With two or more fire+ it guesses nothing and stays silent until the sensor is selected. Empty fields for the wood load, the door and the error message use the sensors of the same fire+ as the operation status, also when that one was selected. A selected sensor always wins.
- **Changed behaviour:** both warnings are on by default, also in existing automations. Their sensors are found at the fire+ of the operation status sensor, so existing automations warn after the update when the door is open too long or the chimney has too little draught. Switch them off in the section **Weitere Warnungen** (*Other warnings*) if you do not want this.
- **Changed behaviour:** the wood load is now added to the message also in automations whose field **Empfohlene Holzauflage** (*Recommended wood load*) was empty. To leave it out, choose the new option **Nicht angeben** (*Do not show*) under **Holzauflage angeben als** (*Show wood load as*).
- Binary sensor *Door open too long*: new attribute `open_since` with the time the door was opened (empty while it is closed). The blueprint finds the sensor by it.
- Existing automations keep their settings, an unchanged copy of the blueprint is updated automatically.
- README (English, German, French): origin, manual installation and upgrading from V1 moved to the end, before the credits. The thanks to Drooff stay at the top.

## 2.0.7

- French: the integration (setup, entities, states, error messages) is translated into French.
- Blueprint *Holz nachlegen / Add wood*: **Sprache** (*Language*) offers French, e.g. "Veuillez recharger du bois. (2 bûches)".
- Blueprint: the labels are German as before, English and French follow below each label in smaller print, so they take less space and stand apart. Names of inputs and options are plain text in Home Assistant and can not be made smaller, so the input names are German only and the options name all three languages (e.g. "Holzscheite / Logs / Bûches"). Existing automations keep their settings, an unchanged copy of the blueprint is updated automatically.
- Dashboard card 1.0.13: the French texts are complete, also in the card editor (stove pictures, draught, graphics).
- README in French (`README.fr.md`) with a picture of the card in French. The READMEs show the card in their own language.
- Test: every translation of the integration has the same texts and placeholders as `strings.json`.

## 2.0.6

- Drooff fire+ V2 is in the community catalog of the Marketplace (Home Assistant 2026.11 and newer) and in the HACS default repositories. The README describes the installation from there, without a custom repository, and calls the original integration V1. The Marketplace and HACS show the README of the latest release, so it needs this release.
- Dashboard card: Home Assistant loads the card when the page loads. After setting up the integration without a restart (e.g. from the Marketplace), the card was missing in the card picker until the page was reloaded. The message at the end of the setup and the documentation now say to reload the page once.
- DHCP discovery: README notes that the host name is matched without regard to case, so a fire+ reporting "FIRE" is found too (Home Assistant compares host names in lower case, the matcher `fire` stays).
- Blueprint: only `source_url` points to the new release, nothing else changed.

## 2.0.5

- Blueprint *Holz nachlegen / Add wood*: the message gives the recommended wood load as the number of logs by default, e.g. "Bitte Holz nachlegen. (2 Holzscheite)". The number follows from the amount in kg and the new input *Gewicht je Holzscheit / Weight per log* (default 0.7 kg). *Holzauflage angeben als / Show wood load as* switches back to kg or shows both. An unchanged copy of the blueprint is updated automatically.
- Blueprint: `source_url` points to the release of the installed version instead of `main`. Tools such as *Blueprints Updater* and *Re-import blueprint* in Home Assistant then fetch exactly the version the integration installed, and no longer offer the state of `main` as an update.
- Blueprint: by default only *Dringend Holz nachlegen / wood urgently required* notifies. The first reminder at *Holz nachlegen / wood required* is off by default and is switched on with the new input *Bei "Holz nachlegen" melden / Notify when wood is required*. **Existing automations from the blueprint no longer remind at *wood required* until this is switched on.**
- Blueprint: no "Bitte Holz nachlegen." after wood was added during *wood urgently required*. The fire+ passes through *wood required* on its way back to *regular*, this change no longer counts as a new request for wood and drops pending urgent reminders.
- Blueprint: the section *Aktion bei Dringend Holz nachlegen / Action when wood is urgently required* is expanded and *Aktion bei Holz nachlegen / Action when wood is required* is collapsed, since only the urgent reminder is on by default.
- Blueprint: a single log is written as a word, "Bitte Holz nachlegen. (Ein Holzscheit)" or "Please add wood. (one log)".
- HACS: minimum Home Assistant version 2026.3.1 (was 2026.3.2), the tests pass on it.
- README: the overview shows the current card with two supplied Drooff pictures and the drawn fire chamber.

## 2.0.4

- Product pictures of Drooff for every fire+ stove (83 variants), with the kind permission of DROOFF Kaminöfen GmbH & Co. KG. They are not covered by the MIT license, see `pictures/stoves/LICENSE.md` and NOTICE.md.
- Dashboard card 1.0.12: after the stove model, the editor asks step by step for version (e.g. APRICA 2 Trend, BRUNELLO 2 L Groove), variant (steel, steel with cladding, cladding, StilBeton, ArtBeton) and colour. The colours are small previews with their name. Clicking one loads the picture from the GitHub repository of the integration (`pictures/stoves/`), cuts it out and uses the window measured for it. Only the previews (about 130 KB) are part of the integration, so the download stays small. Choosing a picture needs internet access once, afterwards it is stored in the card.
- Fire chamber of the card (wall *Fire-clay plates*): three plates like in the Drooff stoves, one on the back wall and one on each side wall, instead of seven smaller ones.
- The address of Drooff is shown on separate lines in the card editor, README, NOTICE.md and the license of the pictures, together with the homepage and the contact form.
- New `AGENTS.md` with notes for AI agents: keep the MIT notice and refer to this repository when reusing code, do not reuse the Drooff logo and pictures, how to test.
- New card option `stove_window_soft` lets the window fade into the glass of the picture. Pictures that are already transparent keep white parts of the stove.
- Draft release action: a version like `2.0.4b1` or `2.0.4rc1` becomes a pre-release, and the final version counts as higher than its betas.

## 2.0.3

- The official Drooff logo is the icon of the integration, and the product pictures may be used, with the kind permission of DROOFF Kaminöfen GmbH & Co. KG. Thanks to Drooff! Logo and pictures are not covered by the MIT license, see NOTICE.md.
- Blueprint: a copy you changed in `blueprints/automation/drooff_fireplus_v2/` is no longer overwritten. The integration stores the hash of the version it installed and only updates a file that still matches it (or one of the versions shipped before). Deleting the file installs the current version again.
- Dashboard card 1.0.9: texts from the `translations` option are escaped before they go into the card and the editor, so markup in them is shown as text.

## 2.0.2

- Blueprint *Holz nachlegen / Add wood*: Pushover is prepared in the message actions (switched off, priority and sound under data, siren for urgent). A single channel is enough, e.g. Echo only or Pushover only. Inputs the automation editor stores as empty values no longer stop the reminder.

## 2.0.1

- Dashboard card 1.0.8: larger flame animation. The flames are taller and wider, and the stove takes more room in the card (side by side up to 300 px wide instead of 250 px, stacked 300 px high instead of 240 px).

## 2.0.0

First version of **Drooff fire+ V2**, an independent continuation of [ha-drooff-fireplus](https://github.com/tehlers/ha-drooff-fireplus) by Thorsten Ehlers (@tehlers), version 1.5.0.

### Breaking changes

- New domain `drooff_fireplus_v2`, so V2 is a separate integration that has to be set up again. See *Switching from the original integration* in the README for how to keep entity IDs and history.
- The operation status reports lower-case, translated states (`regular`, `wood_required`, …) instead of `REGULAR`, `WOOD_REQUIRED`, …. Automations, scripts and templates that compare the state have to be adapted.
- Rarely needed diagnostic entities are disabled by default on new installations: operating time, Wifi signal strength, Ethernet link, web app version, automatic updates, online support.

### New

- Own icon, shown in Home Assistant and HACS (`brand/icon.png` in the integration).
- Dashboard card `custom:drooff-fireplus-card` (registered automatically): animated fire that follows the combustion state, values and controls, optional picture of your own stove, stove model list with the draught values of Drooff, draught gauge, temperature history, burn timeline, wood usage, alarm area (errors, draught warning, door open too long, filter problems), eight languages.
- Blueprint *Drooff fire+: Holz nachlegen / Add wood*, installed and updated with the integration: separate actions for wood required and wood urgently required, messages via any notify action, Echo announcements, other actions, each with its own delay, German and English.
- Statistics from the event log of the fire+: fires, reloads, estimated wood consumption, last reload; stored across restarts.
- Discovery via DHCP (default hostname `fire`), a changed IP address is picked up automatically.
- Sensors: control (web, panel, remote control, room controller), door open too long, particle filter status and problem (Blue Angel stoves), last update and update search, web app version, online support, automatic updates, draught warning.
- Diagnostics download without host and serial number.
- Tests for all platforms, the card and the blueprint; lint, test and release workflows.

### Fixed

- Settings are refused like in the web app while a remote control, room controller or the panel controls the fire+.
- Stoves with the Blue Angel label only offer Eco and Power.
- Burn rate with "Betrieb 1" is read like in the web app.
- Settings written at the same time no longer undo each other.
- Availability, cached configuration, failed writes are reported, a reconfiguration reloads the entry only once.
- Dashboard card on iOS Safari no longer scrolls back to the fire.
