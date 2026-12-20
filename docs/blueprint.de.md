# Blueprint „Drooff fire+: Holz nachlegen / Add wood“

Die Integration installiert den Blueprint nach dem Start von Home Assistant nach `config/blueprints/automation/drooff_fireplus_v2/wood_required_notification.yaml` und aktualisiert ihn mit neuen Versionen, solange du die Datei nicht geändert hast. Ist eine Automation mit einer älteren Version des Blueprints aktiv, lädt die Integration die Automationen danach neu.

## Einrichten

1. *Einstellungen*, *Automationen & Szenen*, *Blueprints* öffnen.
2. **Drooff fire+: Holz nachlegen / Add wood** wählen.
3. Bei **Sprache** Deutsch, Englisch oder Französisch wählen. Die Sprache bestimmt die Standardtexte (Titel, „Bitte Holz nachlegen.“, „Dringend Holz nachlegen!“). Eigene Texte ersetzen sie.
4. **Betriebsstatus** bei einem fire+ leer lassen, der Blueprint findet den Sensor selbst (siehe [Automatisch gefundene Sensoren](#automatisch-gefundene-sensoren)). Bei mehreren fire+ den Sensor „Betriebsstatus“ des fire+ eintragen, für den die Automation gedacht ist.
5. Den zugeklappten Bereich **Holz nachlegen** öffnen, die gewünschten Kanäle ausfüllen und speichern.

Standardmäßig meldet sich nur **Dringend Holz nachlegen**, mit den Kanälen aus **Holz nachlegen**. Wer schon bei „Holz nachlegen“ erinnert werden möchte, schaltet dort **Bei „Holz nachlegen“ melden** ein. In der Nachricht steht, wie viel Holz nachgelegt werden soll, standardmäßig als Anzahl der Holzscheite, zum Beispiel „Bitte Holz nachlegen. (2 Holzscheite)“ (siehe [Holzauflage](#holzauflage)).

Die Bereiche von oben nach unten: **Holz nachlegen**, **Dringend Holz nachlegen** (aufgeklappt), **Nach dem Nachlegen**, **Holzauflage in der Nachricht** und **Weitere Warnungen**.

## Automatisch gefundene Sensoren

Die Sensorfelder dürfen leer bleiben:

- **Betriebsstatus**: Der Blueprint nimmt den einzigen Sensor der Integration, der den Zustand „Dringend Holz nachlegen“ kennt, aber nur, wenn es genau einen gibt. Bei zwei oder mehr fire+ wird nichts gesendet, bis der Sensor eingetragen ist.
- **Empfohlene Holzauflage**, **Zuletzt nachgelegt**, **Tür zu lange offen** und **Fehlermeldung**: die Sensoren desselben fire+ wie der Betriebsstatus, auch wenn dieser eingetragen ist. Ebenso der Türsensor für [Nach dem Nachlegen](#nach-dem-nachlegen).

Ein eingetragener Sensor hat immer Vorrang. Deaktivierte Entitäten werden nicht gefunden.

## Holzauflage

Der fire+ empfiehlt die Holzauflage in kg. Im Bereich **Holzauflage in der Nachricht** legt **Holzauflage angeben als** fest, wie zeigt die Nachricht sie als

| Einstellung | Beispiel |
|---|---|
| Holzscheite (Standard) | Bitte Holz nachlegen. (2 Holzscheite) |
| kg | Bitte Holz nachlegen. (1.4 kg) |
| Holzscheite und kg | Bitte Holz nachlegen. (2 Holzscheite, 1.4 kg) |
| Nicht angeben | Bitte Holz nachlegen. |

Die Anzahl der Holzscheite ist die Menge in kg geteilt durch das **Gewicht je Holzscheit**, gerundet und mindestens 1. Bei einem Scheit heißt es „Ein Holzscheit“. Der Standardwert 0,7 kg folgt den technischen Informationen von Drooff (z. B. 1,4 kg in 2 Holzscheiten bei Nennwärmeleistung). Genauer wird es, wenn du ein paar eigene Scheite wiegst.

## Sprache

Home Assistant kann Blueprints nicht übersetzen, und das Formular kennt keine Reiter. Deshalb ist jede Beschriftung deutsch, und unter jeder Beschreibung steht eine eingeklappte Zeile **English · Français**. Ein Klick darauf zeigt den englischen und französischen Text (ein HTML-Element `<details>`, das Home Assistant in Beschreibungen darstellt). Auswahlfelder nennen alle drei Sprachen, z. B. „Holzscheite / Logs / Bûches“. Die Auswahl **Sprache** schaltet die Standardtexte der Nachrichten um (Deutsch, Englisch, Französisch). Für Französisch heißt die Nachricht z. B. „Veuillez recharger du bois. (2 bûches)“. Weitere Sprachen gehen über eigene Texte bei **Titel** und **Nachricht**.

## Kanäle

Jeder Kanal ist optional, ein einziger reicht, z. B. nur Echo oder nur Pushover. Leere Kanäle tun nichts.

## Wann erinnert wird

**Melden, wenn „Holz nachlegen“ seit** und **Melden, wenn „Dringend“ seit** legen fest, wie lange der fire+ den Status ununterbrochen anzeigen muss, bevor die Aktionen laufen, z. B. 10 Minuten. Dann laufen alle Kanäle des Bereichs zusammen. Wird vorher nachgelegt oder wechselt der Status zwischendurch, kommt nichts, und die Zeit beginnt bei der nächsten Anforderung neu. „Holz nachlegen“ wartet standardmäßig 3 Minuten, so bleibt ein kurzes Gelb (z. B. beim Nachheizen nach dem Nachlegen) stumm; nach etwa 5 Minuten wechselt der fire+ zu „Dringend“, längere Zeiten melden daher nur noch „Dringend“. „Dringend“ meldet standardmäßig sofort. 0 = sofort.

**Erst melden, wenn die Temperatur so weit unter der Zieltemperatur liegt** (Bereich *Erst melden, wenn die Temperatur gefallen ist*) wartet zusätzlich, bis der Sensor *Temperatur* so viele Grad unter dem Sensor *Zieltemperatur* liegt (ab Firmware 2.4). Das gilt für „Holz nachlegen“ und „Dringend“; zeigt der fire+ vorher einen anderen Status, kommt nichts. Ohne Zieltemperatur wird nicht gewartet. Ein großer Wert kann „Dringend“ zurückhalten, bis der Ofen ausgeht. 0 (Standard) = aus.

### Nach einem Neustart von Home Assistant

Ein Neustart von Home Assistant beendet alle laufenden Automationen. Das Blueprint macht danach weiter: Der Betriebsstatus der Integration merkt sich über den Neustart hinweg, seit wann sein Status gilt (Attribut `status_since`) und wann der fire+ vor dem Neustart zuletzt erreichbar war (`interrupted_at`). Zeigt der fire+ nach dem Start „Holz nachlegen“ oder „Dringend“, wartet das Blueprint nur noch die restliche Zeit ab und prüft dann wie gewohnt Tür, Temperatur und letztes Nachlegen. War die Erinnerung schon vor dem Neustart fällig, ging sie damals raus und kommt nicht noch einmal, es sei denn, sie wartete noch darauf, dass die Temperatur fällt. Ist der Status in der Zwischenzeit von „Dringend“ auf „Holz nachlegen“ gewechselt, wurde nachgelegt, dann kommt nichts. Genauso geht es weiter, wenn die Integration neu geladen wird oder die Verbindung zum fire+ eine Weile weg ist.

Wann der fire+ zuletzt erreichbar war, wird beim Beenden von Home Assistant und mindestens alle 10 Minuten gespeichert. Nach einem Stromausfall kann die Erinnerung deshalb ein zweites Mal kommen. Eine Benachrichtigung in Home Assistant entfernt der Neustart ohnehin; ein Neuladen der Automationen beendet eine wartende Erinnerung weiterhin. Ein Statussensor, der nicht der Sensor der Integration ist (ohne `status_since`), bleibt nach einem Neustart wie bisher stumm.

Bis 2.0.8 hatte jeder Kanal eine eigene Verzögerung. Diese Einstellungen werden nicht mehr verwendet: bestehende Automationen laufen weiter, melden aber sofort, bis die Zeit des Bereichs eingestellt ist.

| Kanal | Eingaben | Aufruf |
|---|---|---|
| Nachricht | Aktionen, vorbelegt mit einer Benachrichtigung in Home Assistant (`notify.persistent_notification`, eingeschaltet) und Pushover (`notify.pushover`, ausgeschaltet) | wie eingetragen |
| Echo | Notify-Entitäten der Integration *Alexa Devices* (z. B. `notify.echo_dot_wohnzimmer_1_sprechen`); eigener Ansagetext | `notify.send_message` |
| Weitere Aktionen | Beliebige Aktionen, die Variablen `title` und `text` enthalten Titel und Nachricht | wie eingetragen |

### Benachrichtigung in Home Assistant verschwindet nach einer Stunde

Die vorbelegte Benachrichtigung in Home Assistant entfernt sich nach **Benachrichtigung in Home Assistant entfernen nach** (oben im Blueprint, Standard 1 Stunde) von selbst. 0 = sie bleibt, bis du sie schließt. Jede Benachrichtigung hat eine eigene ID und ihre eigene Stunde.

Entfernt wird sie von der laufenden Automation. Werden die Automationen in dieser Stunde neu geladen (zum Beispiel beim Speichern einer Automation), bleibt die Benachrichtigung, bis du sie schließt. Ein Neustart von Home Assistant entfernt ohnehin alle Benachrichtigungen.

**Benachrichtigung beim Öffnen der Tür entfernen** (standardmäßig an) entfernt *Holz nachlegen* und *Dringend Holz nachlegen* außerdem, sobald die Tür des fire+ geöffnet wird (Sensor *Tür offen*, ab Firmware 2.4) oder der fire+ ein Nachlegen meldet (Sensor *Zuletzt nachgelegt*, aus seinem Ereignisprotokoll, auch wenn die Tür zwischen zwei Abfragen geöffnet und wieder geschlossen wurde). Das gilt auch, wenn die Zeit auf 0 steht. Ist die Tür beim Senden schon offen, zählt erst das nächste Öffnen. Die Warnungen *Tür zu lange offen* und *zu wenig Kaminzug* sind davon nicht betroffen.

Hast du die Aktionen einer Automation vor 2026.12.0 geändert, fehlt deiner Aktion *notify.persistent_notification* noch die ID, und die Benachrichtigung bleibt. Im YAML-Modus der Aktion ergänzen:

```yaml
action: notify.persistent_notification
data:
  title: "{{ title }}"
  message: "{{ text }}"
  data:
    notification_id: "{{ notification_id }}"
```

### Nachricht per Pushover (oder Handy-App, Telegram, …)

Pushover ist unter **Nachricht: Aktionen** schon vorbereitet, aber ausgeschaltet:

1. Bei der Aktion *Pushover* über das Drei-Punkte-Menü **Aktivieren** wählen.
2. Unter **Daten** stehen Priorität und Ton, vorbelegt mit `priority: 0` und `sound: pushover`, bei „Dringend“ mit `priority: 1` und `sound: siren`. Weitere Pushover-Felder wie `url` oder `ttl` lassen sich dort ergänzen.
3. Soll keine Benachrichtigung in Home Assistant erscheinen, diese Aktion ausschalten oder löschen.

Für die Handy-App oder Telegram eine Aktion hinzufügen, z. B. *notify.mobile_app_…*, mit **Nachricht** `{{ text }}` und **Titel** `{{ title }}`.

**Nur Echo:** beide vorbelegten Nachrichten-Aktionen ausschalten oder löschen und unter *Echo: Geräte (Alexa Devices)* die Echos wählen.

Die vorbereitete Pushover-Aktion für „Dringend“ sieht eingeschaltet in YAML so aus:
```yaml
- action: notify.pushover
  data:
    title: "{{ title }}"
    message: "{{ text }}"
    data:
      priority: 1
      sound: siren
```
Mehrere Empfänger sind einfach mehrere Aktionen. Ein leerer Kanal (alle Aktionen gelöscht) sendet nichts.

## Dringend Holz nachlegen

Der Bereich **Dringend Holz nachlegen** ist aufgeklappt. Er hat dieselben Kanäle und Texte wie „Holz nachlegen“ und gilt erst, wenn dort **Eigene Aktionen bei „Dringend“ verwenden** eingeschaltet ist. Solange der Schalter aus ist, löst auch „Dringend Holz nachlegen“ die Aktionen für „Holz nachlegen“ aus, mit dem Standardtext für „Dringend“. Die Zeit (**Melden, wenn „Dringend“ seit**) steht in diesem Bereich und gilt immer.

Nach dem Nachlegen geht der fire+ von „Dringend“ oft erst kurz auf „Holz nachlegen“ und dann auf „Regelbetrieb“. Dieser Rückweg löst keine Erinnerung aus.

## Nach dem Nachlegen

Nach dem Nachlegen zeigt der fire+ oft noch eine Weile „Holz nachlegen“ oder wechselt sogar auf „Dringend Holz nachlegen“, bis das neue Holz brennt. Der zugeklappte Bereich **Nach dem Nachlegen** hält deshalb beide Erinnerungen zurück, wenn kurz vorher nachgelegt wurde:

- **Keine Erinnerung nach dem Nachlegen für**, Standard 15 Minuten: Zeigt der Sensor **Zuletzt nachgelegt** eine Zeit in dieser Spanne vor Beginn des Status, kommt nichts. 0 = aus.
- **Nach dem Öffnen der Tür zurückhalten für**, Standard 10 Minuten: Ist die Tür des fire+ offen oder wurde sie vor Kurzem geöffnet, wartet die Erinnerung, bis die Tür so lange zu ist. Zeigt der fire+ dann nicht mehr denselben Status (das neue Holz brennt, die Temperatur steigt), kommt nichts, sonst kommt die Erinnerung jetzt. 0 = aus. Die Warnungen werden nicht zurückgehalten. Nach einem Neustart von Home Assistant nimmt eine Erinnerung, die schon vor dem Neustart wartete, das Öffnen der Tür aus dem Ereignisprotokoll (*Zuletzt nachgelegt*). Beginnt eine Anforderung in den ersten Minuten nach einem Neustart, kann sie bis zu dieser Zeit später kommen, weil die Tür als gerade geändert gilt.
- **Zuletzt nachgelegt**: leer = der Sensor des fire+. Er stammt aus dem Ereignisprotokoll des fire+ (jedes Öffnen der Tür im Regelbetrieb, jede Minute gelesen) und stimmt deshalb auch nach einem Neustart von Home Assistant. Geräte ohne Ereignisprotokoll (Firmware 1.x) haben keinen Wert, dann zählt nur die Tür.

## Weitere Warnungen

Der zugeklappte Bereich **Weitere Warnungen** enthält zwei Warnungen. Beide sind standardmäßig eingeschaltet, jede lässt sich mit ihrem eigenen Schalter ausschalten. Ihre Sensoren dürfen leer bleiben:

- **Bei zu lange offener Tür warnen**, Sensor **Tür zu lange offen**: der gleichnamige Binärsensor. Die Tür der fire+ ist länger als 5 Minuten offen, während der Ofen über 40 °C heiß ist, wie die Warnung der Webapp (nur neuere Geräte). Standardtext „Die Ofentür ist zu lange offen!“.
- **Bei zu wenig Kaminzug warnen**, Sensor **Fehlermeldung**: der Sensor „Fehlermeldung“. Er warnt bei „Kaminzug zu gering“ („Der Schornstein hat zu wenig Zug!“) und „Kein Kaminzug“ („Der Schornstein hat keinen Zug!“), andere Fehler lösen keine Warnung aus.

Beide haben eine eigene Nachricht (leer = Standardtext der gewählten Sprache). **Aktionen der Warnungen** legt fest, ob sie die Aktionen von „Dringend Holz nachlegen“ (Standard; nur wenn **Eigene Aktionen bei „Dringend“ verwenden** an ist, sonst die von „Holz nachlegen“) oder von „Holz nachlegen“ auslösen. Eine Warnung geht sofort raus, die Zeiten der Holz-Erinnerungen gelten nicht, und die Nachricht enthält keine Holzauflage.

## Anpassen

Die installierte Datei darf geändert werden. Die Integration merkt sich, welche Version sie installiert hat, und lässt eine davon abweichende Datei in Ruhe, beim Neustart wie beim Update. Um wieder die aktuelle Version zu bekommen, die Datei löschen und Home Assistant neu starten. Wer weiter Updates bekommen möchte, speichert seine Anpassung im selben Ordner unter einem anderen Namen.

Die `source_url` des Blueprints zeigt auf das Release der installierten Version (z. B. `…/blob/v2.0.5/…`), nicht auf `main`. „Blueprint erneut importieren“ in Home Assistant und Werkzeuge wie *Blueprints Updater* holen deshalb genau die installierte Version und bieten keinen neueren Stand des Repositorys an, der zu einer anderen Version der Integration gehört. Neue Versionen des Blueprints kommen mit den Updates der Integration.
