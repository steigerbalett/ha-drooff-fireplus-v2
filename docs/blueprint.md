# Blueprint "Drooff fire+: Holz nachlegen / Add wood"

Once Home Assistant has started, the integration installs the blueprint to `config/blueprints/automation/drooff_fireplus_v2/wood_required_notification.yaml` and updates it with new versions as long as you have not changed the file. After an update, automations are reloaded so they use the new version.

## Setup

1. Open *Settings*, *Automations & scenes*, *Blueprints*.
2. Choose **Drooff fire+: Holz nachlegen / Add wood**.
3. Choose German, English or French as **Sprache** (*Language*). It selects the default texts (title, "Please add wood.", "Add wood now!"); own texts replace them.
4. Leave **Betriebsstatus** (*Operation status*) empty if you have one fire+, the blueprint finds the sensor itself (see [Sensors found automatically](#sensors-found-automatically)). With several fire+, select the *operation status* sensor of the fire+ this automation is for.
5. Open the collapsed section **Holz nachlegen** (*Wood required*), fill in the channels and save.

By default only **wood urgently required** notifies, with the channels of **Holz nachlegen** (*Wood required*). To be reminded at *wood required* already, switch on **Bei "Holz nachlegen" melden** (*Notify when wood is required*) in that section. The message says how much wood to add, by default as the number of logs, e.g. "Bitte Holz nachlegen. (2 Holzscheite)" (see [Wood load](#wood-load)).

The sections from top to bottom: **Holz nachlegen** (*Wood required*), **Dringend Holz nachlegen** (*Wood urgently required*, expanded), **Nach dem Nachlegen** (*After adding wood*), **Holzauflage in der Nachricht** (*Wood load in the message*) and **Weitere Warnungen** (*Other warnings*).

## Sensors found automatically

The sensor fields can stay empty:

- **Betriebsstatus** (*Operation status*): the blueprint uses the only sensor of the integration that knows the state *wood urgently required*. It does so only when there is exactly one. With two or more fire+ nothing is sent until you select the sensor.
- **Empfohlene Holzauflage** (*Recommended wood load*), **Zuletzt nachgelegt** (*Last reload*), **Tür zu lange offen** (*Door open too long*) and **Fehlermeldung** (*Error message*): the sensors of the same fire+ as the operation status, also when you selected that one. The same goes for the door sensor used in [After adding wood](#after-adding-wood).

A selected sensor is always used instead. Disabled entities are not found.

## Wood load

The fire+ recommends the wood load in kg. In the section **Holzauflage in der Nachricht** (*Wood load in the message*), **Holzauflage angeben als** (*Show wood load as*) the message shows it as

| Setting | Example |
|---|---|
| Logs (*Holzscheite*, default) | Please add wood. (2 logs) |
| kg | Please add wood. (1.4 kg) |
| Logs and kg | Please add wood. (2 logs, 1.4 kg) |
| Do not show (*Nicht angeben*) | Please add wood. |

The number of logs is the amount in kg divided by **Gewicht je Holzscheit** (*Weight per log*), rounded, at least 1. A single log reads "one log". The default of 0.7 kg follows Drooff's technical information (e.g. 1.4 kg in 2 logs at nominal heat output). Weigh a few of your own logs for a better value.

## Language

Home Assistant can not translate blueprints, and its blueprint form has no tabs. So every label is German, and each description shows the German text with a folded line **English · Français** below it: a click opens the English and French text (an HTML `<details>` element, which the markdown of Home Assistant shows). Options name all three languages, e.g. "Holzscheite / Logs / Bûches". **Sprache** (*Language*) switches the default texts of the messages (German, English, French). In French the message reads e.g. "Veuillez recharger du bois. (2 bûches)". For other languages, enter your own **Titel** (*Title*) and **Nachricht** (*Message*).

## Channels

Every channel is optional, a single one is enough (e.g. Echo only or Pushover only).

## When a reminder is sent

**Melden, wenn "Holz nachlegen" seit** (*Notify when "wood required" has been shown for*) and **Melden, wenn "Dringend" seit** (*Notify when "urgent" has been shown for*) set how long the fire+ must show the status without a break before the actions run, e.g. 10 minutes. All channels of the section then run together. If wood is added before, or the status changes in between, nothing is sent and the time starts again with the next request. *Wood required* waits 3 minutes by default, so a short yellow phase (e.g. while reheating after adding wood) stays silent; the fire+ switches to *urgent* after about 5 minutes, so longer times only notify *urgent*. *Urgent* notifies right away by default. 0 = right away.

**Erst melden, wenn die Temperatur so weit unter der Zieltemperatur liegt** (*Notify only when the temperature is this far below the target temperature*, section *Erst melden, wenn die Temperatur gefallen ist*) also waits until the sensor *Temperature* is this many degrees below the sensor *Target temperature* (firmware 2.4 or newer). It applies to *wood required* and *urgent*; if the fire+ shows another status first, nothing is sent. Without a target temperature it does not wait. A large value can hold *urgent* back until the stove goes out. 0 (default) = off.

### After a restart of Home Assistant

A restart of Home Assistant ends every running automation. The blueprint goes on afterwards: the operation status of the integration remembers since when its status holds (attribute `status_since`) and when the fire+ was last seen before the restart (`interrupted_at`), also across the restart. If the fire+ shows *wood required* or *urgent* after the start, the blueprint only waits for the rest of the time and then checks the door, the temperature and the last reload as usual. If the reminder was already due before the restart, it was sent then and is not sent again, unless it was still waiting for the temperature to drop. If the status went from *urgent* to *wood required* meanwhile, wood was added and nothing is sent. The same applies when the integration is reloaded or loses the connection to the fire+ for a while.

The time the fire+ was last seen is written when Home Assistant stops and at least every 10 minutes. After a power cut the reminder may therefore come once more. A notification in Home Assistant is removed by the restart anyway; reloading the automations still ends a waiting reminder. A status sensor that is not the one of the integration (without `status_since`) stays silent after a restart, as before.

Until 2.0.8 each channel had its own delay. Those settings are no longer used: existing automations keep working, but send right away until you set the time of the section.

| Channel | Inputs | Action |
|---|---|---|
| Message (*Nachricht*) | actions, preset with a Home Assistant notification (`notify.persistent_notification`, on) and Pushover (`notify.pushover`, off) | as entered |
| Echo | notify entities of the integration *Alexa Devices* (e.g. `notify.echo_dot_wohnzimmer_1_sprechen`); own announcement text | `notify.send_message` |
| Other actions (*Weitere Aktionen*) | any actions, the variables `title` and `text` hold title and message | as entered |

### Notification in Home Assistant disappears after one hour

The preset Home Assistant notification removes itself after **Benachrichtigung in Home Assistant entfernen nach** (*Remove the Home Assistant notification after*, at the top of the blueprint, default 1 hour). 0 keeps it until you dismiss it. Every notification has its own id and its own hour.

The running automation removes it. If automations are reloaded within that hour (for example by saving an automation), the notification stays until it is dismissed. A restart of Home Assistant removes all notifications anyway.

**Benachrichtigung beim Öffnen der Tür entfernen** (*Remove the notification when the door is opened*, on by default) also removes *wood required* and *wood urgently required* as soon as the door of the fire+ is opened (sensor *Door open*, firmware 2.4 or newer) or the fire+ reports a reload (sensor *Last reload*, from its event log, also when the door was opened and closed between two polls). This also applies with the time set to 0. A door that is already open when the reminder is sent counts once it is opened again. The warnings *door open too long* and *too little draught* are not affected.

If you changed the actions of an automation before 2026.12.0, your *notify.persistent_notification* action has no id yet and stays. Add it in YAML mode of the action:

```yaml
action: notify.persistent_notification
data:
  title: "{{ title }}"
  message: "{{ text }}"
  data:
    notification_id: "{{ notification_id }}"
```

### Message via Pushover (or mobile app, Telegram, …)

Pushover is already prepared in **Nachricht: Aktionen** (*Message: actions*), but switched off. Choose **Enable** in the three-dot menu of the *Pushover* action. Priority and sound are under data, preset with `priority: 0` and `sound: pushover` (urgent: `priority: 1`, `sound: siren`). Switch off or delete the Home Assistant notification if you do not want it. For the mobile app or Telegram add an action such as *notify.mobile_app_…* with message `{{ text }}` and title `{{ title }}`.

**Echo only:** switch off or delete both preset message actions and choose the Echos under *Echo: Geräte (Alexa Devices)* (*Echo: devices*).

The preset Pushover action for *wood urgently required* in YAML, switched on:
```yaml
- action: notify.pushover
  data:
    title: "{{ title }}"
    message: "{{ text }}"
    data:
      priority: 1
      sound: siren
```
Several recipients are several actions. An empty channel sends nothing.

## Wood urgently required

The section **Aktion bei Dringend Holz nachlegen** (*Action when wood is urgently required*) is expanded. It has the same channels and texts and is only used once **Eigene Aktionen bei "Dringend" verwenden** (*Use own actions when urgent*) is switched on. Until then, *wood urgently required* runs the actions for *wood required* with the urgent default text. Its time (**Melden, wenn "Dringend" seit**) is in this section and always applies.

After wood was added, the fire+ often goes from *urgently required* to *wood required* for a moment and then to *regular*. This way back sends no reminder.

## After adding wood

After adding wood the fire+ often keeps showing *wood required* for a while, or even changes to *urgently required*, until the new wood burns. So the collapsed section **Nach dem Nachlegen** (*After adding wood*) keeps both reminders silent when wood was added shortly before:

- **Keine Erinnerung nach dem Nachlegen für** (*No reminder after adding wood for*), default 15 minutes: if the sensor **Zuletzt nachgelegt** (*Last reload*) shows a time within this span before the status began, nothing is sent. 0 = off.
- **Nach dem Öffnen der Tür zurückhalten für** (*Hold back after the door was opened for*), default 10 minutes: if the door of the fire+ is open or was opened shortly before, the reminder waits until the door has been closed this long. If the fire+ then no longer shows the same status (the new wood burns, the temperature rises), nothing is sent; otherwise the reminder comes now. 0 = off. The warnings are not held back. After a restart of Home Assistant a reminder that waited from before the restart takes the door opening from the event log (*Last reload*). A request that begins in the first minutes after a restart may come up to this time later, because the door counts as just changed.
- **Zuletzt nachgelegt** (*Last reload*): empty = the sensor of the fire+. It comes from the event log of the fire+ (every door opening during regular operation, read every minute), so it is right also after a restart of Home Assistant. Devices without an event log (firmware 1.x) have no value, then only the door counts.

## Other warnings

The collapsed section **Weitere Warnungen** (*Other warnings*) adds two warnings. Both are on by default, each can be switched off with its own switch. Their sensors can stay empty:

- **Bei zu lange offener Tür warnen** (*Warn when the door is open too long*), sensor **Tür zu lange offen** (*Door open too long*): the binary sensor of the same name. The fire+ door is open for more than 5 minutes while the stove is hotter than 40 °C, like the warning of the web app (only recent devices). Default text "The stove door has been open too long!".
- **Bei zu wenig Kaminzug warnen** (*Warn when the chimney draught is too low*), sensor **Fehlermeldung** (*Error message*): the *error message* sensor. It warns at *Chimney draught too low* ("The chimney has too little draught!") and *No chimney draught* ("The chimney has no draught!"), other errors do not warn.

Both have their own message (empty = default text of the selected language). **Aktionen der Warnungen** (*Actions of the warnings*) selects whether they run the actions of *wood urgently required* (default; only when **Eigene Aktionen bei "Dringend" verwenden** is on, otherwise those of *wood required*) or of *wood required*. A warning is sent right away, the times of the wood reminders do not apply, and the message has no wood load.

## Customising

You can change the installed file. The integration remembers which version it installed and does not touch a file that differs from it, neither at a restart nor with an update. To get the current version again, delete the file and restart Home Assistant. If you would rather keep receiving updates, save your copy under another name in the same folder.

The `source_url` of the blueprint points to the release of the installed version (e.g. `…/blob/v2.0.5/…`), not to `main`. *Re-import blueprint* in Home Assistant and tools like *Blueprints Updater* therefore fetch exactly the installed version and do not offer a newer state of the repository that belongs to another version of the integration. New versions of the blueprint come with updates of the integration.
