# Drooff fire+ Card

[← Zurück zur Integration](../README.md)

Eine Dashboard-Card für die Home-Assistant-Integration [Drooff fire+ V2](https://github.com/steigerbalett/ha-drooff-fireplus-v2). Sie zeigt ein animiertes Feuer, dessen Größe dem aktuellen Abbrandzustand folgt, neben den Werten und Bedienelementen der fire+ Abbrandsteuerung.

**[English documentation](dashboard-card.md)**

![Übersicht](images/overview-de.png)

## Funktionen

- **Realistische Flammenanimation** (Partikelsystem auf Canvas mit Flammenzungen und Funkenflug, sparsam: 20 Bilder pro Sekunde, pausiert, solange die Karte nicht sichtbar ist) in einem Brennraum aus **drei weißen Schamotteplatten** wie bei Drooff (Rückwand und zwei Seitenwände), mit Seitenwänden in Perspektive, Rußspuren und flackerndem Feuerschein. Alternativ wählbar: helle oder dunkle Mauer.
- **Spaltholz**: 25 cm lange Buchenscheite mit Rinde, Fasern, Ästen und Jahresringen. Sie verkohlen und glühen beim Abbrand. Das Feuer folgt der Brennraumtemperatur und dem Betriebsstatus:
  - *Aus*: kalte Scheite, bei Restwärme leichte Restglut
  - *Anheizen*: Flamme wächst mit dem Anheizfortschritt
  - *Regelbetrieb*: Flammengröße nach Temperatur
  - *Holz nachlegen / dringend*: kleinere Flamme, verkohlte Scheite
  - *Gluterhaltung*: dunkelrot, langsam atmendes Glutbett ohne Flammen
  - *Glutabbrand*: hell glühendes Glutbett mit kleinen Flämmchen und Funken
- Tür offen: gestrichelter, pulsierender Rahmen um die Scheibe
- Betriebsstatus als farbiges Badge
- Alarmanzeige, nur sichtbar, wenn etwas nicht stimmt: Fehler des fire+ (die Zugwarner-Fehler „Kaminzug zu niedrig“ und „Kein Kaminzug“ als **Zugwarnung** gekennzeichnet), Tür zu lange offen, Problem mit dem Feinstaubfilter
- Temperatur mit Ziel- und Maximaltemperatur, Anheizfortschritt, Luftschieber, Kaminzug
- **Empfohlene Holzauflage als Holzscheite** (Stapel gespaltener Scheite, ein halbes Scheit wird kleiner gezeigt)
- **Optional: Bild deines Ofens**, das Feuer erscheint dann in seinem Sichtfenster (Standard ist die Feuerstelle)
- **LED des fire+**: Ohne Ofenbild zeigt eine Kachel den Zustand in der Sprache der Karte (`Gelb blinkt`, …). Auf einem Ofenbild leuchtet der **Lightstripe** mit seinen drei LEDs in dieser Farbe, blinkende Zustände werden gefadet
- **Ofenmodell-Auswahl** für alle Drooff-Öfen mit fire+: übernimmt den optimalen Zugbereich und bietet die Produktbilder von Drooff an, die mit der Integration geliefert werden
- Brennleistung (1–6 bzw. 1–7, bei Öfen mit Blauem Engel nur Eco und Power) und Glutabbrand direkt in der Card bedienbar (`controls: false` schaltet das ab). Wie in der fire+ Webapp sind die Bedienelemente gesperrt, solange Fernbedienung, Raumregler oder Panel den fire+ steuern
- **Klick für Details**: ein Klick auf einen Wert öffnet den Dialog seiner Entität mit Verlauf und Einstellungen, wie bei einer Entitäten-Karte (`more_info: false` schaltet das ab)
- **Geschätzte Leistung in kW** neben der Brennleistung, nur wenn ein Ofenmodell gewählt ist: die fire+ meldet keine kW, die Card verteilt daher den Leistungsbereich des Modells (zum Beispiel 3–6 kW) gleichmäßig auf die Stufen. Öfen mit zwei Werten (Eco / Power) zeigen bei den unteren Stufen den kleineren, bei den oberen den größeren Wert. Ausblenden mit `burn_rate_kw`
- Einstellungen und Diagnosewerte des fire+: LED an/aus, LED-Helligkeit und Lautstärke (mit Schieberegler), WLAN-Signal, LAN-Verbindung, Betriebszeit
- **Automatische Erkennung**: Der Card-Editor findet das fire+ Gerät und alle Entitäten und hakt unter „Anzeigen“ alles vor, was dein Gerät liefert. Abwählen blendet den Wert aus. Unter „Entitäten“ steht die erkannte Zuordnung, die sich ändern lässt.
- **Kaminzug als Zeigerinstrument** (optional, `draught_gauge` bei den zusätzlichen Grafiken, wie der Temperatur-Ring): Skala von +10 Pa (links) bis −30 Pa (rechts). Die fire+ meldet den Zug als Unterdruck, negative Werte sind also gut. Bereiche: +10 bis 0 rot (Überdruck), 0 bis −12 grau (schwacher Zug), −12 bis −20 dunkelgrün (optimal), −20 bis −30 hellgrün (OK, starker Zug). Alles einstellbar unter „Erweitert: Kaminzug“
- **Zusätzliche Grafiken** (einzeln wählbar, standardmäßig aus):
  - `temp_history` Temperaturverlauf der letzten Stunden mit Ziellinie (aus der HA-Historie)
  - `timeline` Abbrand-Zeitleiste als farbiges Band mit Legende
  - `wood_usage` geschätzter Holzverbrauch pro Tag (jedes Anheizen/Nachlegen zählt als Ladung mit der damals empfohlenen Holzauflage, sonst `wood_per_load`)
  - `heating_ring` leuchtender Fortschrittsring um die Scheibe beim Anheizen
  - `temp_ring` Temperatur als Ring mit Ziel- und Max-Markierung
  - `draught_gauge` Kaminzug als Zeigerinstrument statt als Kachel (siehe oben)
- **Feuer simulieren**: Button im Card-Editor, spielt in der Vorschau einmal alle Phasen durch, ohne den Ofen zu verändern
- **°C oder °F**: Standardmäßig zeigt die Card Temperaturen in der Einheit des Temperatursensors. Sie folgt dem Einheitensystem von Home Assistant oder der Einheit, die in den Einstellungen der Entität gewählt ist. **Temperatureinheit** (`temperature_unit`) legt °C oder °F nur für die Card fest
- **Sprachen**: Deutsch, Englisch, Niederländisch, Französisch, Italienisch, Polnisch, Tschechisch, Dänisch – automatisch nach Benutzersprache oder fest eingestellt (`language`). Weitere Sprachen über einen eigenen Sprachcode und `translations`.
- Die Card-Version steht unten im Card-Editor, daneben die Links **Problem melden** und **Idee vorschlagen**. Sie öffnen die Formulare des Repositorys auf GitHub; bei einer Problemmeldung sind die Versionen von Integration, Card, fire+ Software und Home Assistant schon eingetragen. Es wird nichts automatisch gesendet, Seriennummer und Adresse der fire+ sind nicht enthalten
- Die Animation pausiert, wenn die Card nicht sichtbar ist

## Installation

Die Karte gehört zur Integration Drooff fire+ und wird automatisch geladen, sobald die Integration eingerichtet ist. Der Browser lädt sie beim Laden der Seite. Nach dem Einrichten der Integration (z. B. aus dem Marketplace ohne Neustart) die Seite deshalb einmal neu laden (F5), in der Companion-App die App schließen und wieder öffnen. Es muss keine Ressource eingetragen und kein eigener HACS-Eintrag angelegt werden.

Danach Dashboard bearbeiten → *Karte hinzufügen* → **Drooff fire+ Card**, oder per YAML:

```yaml
type: custom:drooff-fireplus-card
```

Alles Weitere wird automatisch erkannt.

## Optionen

| Option | Standard | Beschreibung |
| --- | --- | --- |
| `title` | Gerätename | Überschrift |
| `language` | `auto` | `auto` (Benutzersprache), `de`, `en`, `nl`, `fr`, `it`, `pl`, `cs`, `da` oder ein eigener Code (z. B. `es`) |
| `translations` | – | Eigene Texte, überschreiben die eingebauten; fehlende Texte fallen auf Englisch zurück (siehe [Vorlage](examples/translations-template.yaml)) |
| `device` | erstes fire+ Gerät | Geräte-ID, nur bei mehreren Öfen nötig |
| `temperature_unit` | `auto` | Einheit der Temperaturen in der Card: `auto` (wie der Temperatursensor), `celsius` oder `fahrenheit` |
| `min_temperature` | `80` | Brennraumtemperatur, unter der keine Flamme gezeigt wird. Im YAML immer °C, der Editor zeigt und nimmt sie in der Einheit der Card (°C oder °F) |
| `max_temperature` | `600` | Temperatur für die volle Flamme, im YAML immer °C wie `min_temperature` |
| `log_weight` | `0.9` | Gewicht eines Holzscheits in kg (Umrechnung der Holzauflage in Scheite) |
| `wall` | `chamotte` | Brennraum-Hintergrund: `chamotte` (drei Schamotteplatten wie bei Drooff), `bricks_light` (Mauer hell), `bricks_dark` (Mauer dunkel) |
| `stove_image` | – | Bild des Ofens (Dateiauswahl im Editor oder URL wie `/local/ofen.png`). Ohne Bild wird die Feuerstelle gezeigt |
| `stove_model` | – | Drooff-Modell, setzt im Editor den optimalen Zugbereich: `andalo3s`, `andalo3m`, `andalo3l`, `aprica2`, `arola`, `brunello2s`, `brunello2m`, `brunello2l`, `catania`, `forano`, `garda`, `imola`, `livera2m`, `livera2l`, `liverapm`, `liverapl`, `varese2w`, `varese3`, `varese3w` |
| `stove_window` | `{left: 20, top: 20, width: 60, height: 40}` | Lage des Sichtfensters im Bild in Prozent der Breite/Höhe |
| `stove_window_radius` | `4` | Eckenradius des Sichtfensters in px |
| `stove_window_soft` | `false` | Gesetzt bei den im Editor gewählten Bildern von Drooff: Das Sichtfenster ist die klare Scheibe, das Feuer liegt hinter dem Scheibendruck |
| `stove_picture` | – | Im Editor gewähltes Bild von Drooff |
| `stove_picture_rev` | – | Version dieses Bildes. Bringt die Integration ein neueres, zeigt die Karte es sofort (einmal pro Browser geladen), der Editor übernimmt es in die Karte, speichern genügt |
| `stove_window_shape` | gesetzt bei LIVERA 2 M, 2 L, Panorama M und Panorama L, sonst ein Rechteck | Form der Scheibe, für Eckmodelle. Wie weit die Kanten eingezogen sind, in Prozent der Fensterhöhe: `shape_top_left`, `shape_top_mid`, `shape_top_right`, `shape_bottom_left`, `shape_bottom_mid`, `shape_bottom_right`; `shape_corner` ist die Lage der Ecke in Prozent der Fensterbreite. Ein anderes Ofenmodell oder ein neu gewähltes Bild beginnt mit seinem eigenen Standard |
| `stove_window_debug` | `false` | Zeigt das Sichtfenster als roten Rahmen zum Ausrichten, bei einer Scheibenform zusätzlich gestrichelt das Rechteck, aus dem sie geschnitten ist |
| `led_strip` | `true` bei LIVERA 2 M, 2 L, Panorama M und Panorama L, sonst `false` | Lightstripe im Ofenbild. Im Editor unter „Anzeigen“ |
| `led_strip_position` | bei den *LIVERA*-Bildern vermessen, sonst am unteren Rand des Bildes unter der Mitte des Sichtfensters | Lage des Lightstripes: `led_x` und `led_y` (seine Mitte, Prozent des Bildes), `led_length` (Prozent der Bildbreite), `led_angle` (Grad im Uhrzeigersinn, 0 = waagerecht, 90 = von oben nach unten), `led_size` (Größe der LEDs in px). Ein anderes Bild oder Ofenmodell beginnt mit seinem eigenen Standard |
| `led_strip_debug` | `false` | Zeigt den Lightstripe zum Ausrichten dauerhaft in Türkis, auch wenn die LED aus ist |
| `draught_min` / `draught_max` | `-30` / `10` | Skala des Gauges in Pa (starker Zug rechts, Überdruck links) |
| `draught_optimal_from` / `draught_optimal_to` | `-12` / `-20` | Optimaler Bereich in Pa (dunkelgrün). Zwischen 0 und `draught_optimal_from` grau, jenseits von `draught_optimal_to` hellgrün, über 0 rot |
| `draught_show_optimal` | `false` | Zeigt den optimalen Bereich als kleinen, dezenten Text unter dem aktuellen Zug (nur beim Zeigerinstrument) |
| `draught_partial_load` | `false` | **Experimentell.** Bei Teillast (Brennstufe 1–3, bei Firmware 1.x 1–4) beginnt der optimale Bereich bei `draught_optimal_from_partial` |
| `draught_optimal_from_partial` | – | Beginn des optimalen Bereichs bei Teillast, nur mit `draught_partial_load: true`. Wird bei Auswahl eines Ofenmodells mit Teillastwert gesetzt |
| `graphics` | `[]` | Zusatzgrafiken: `temp_history`, `timeline`, `wood_usage`, `heating_ring`, `temp_ring`, `draught_gauge`. Bis Karte 1.0.13 hieß das Zeigerinstrument `draught_display: gauge`, solche Konfigurationen funktionieren weiter |
| `history_hours` | `6` | Zeitraum für Temperaturverlauf und Zeitleiste in Stunden |
| `wood_days` | `7` | Anzahl Tage beim Holzverbrauch |
| `wood_per_load` | `2` | kg pro Ladung, falls kein Holzauflage-Sensor vorhanden ist |
| `controls` | `true` | Brennleistung, Glutabbrand, LED, Helligkeit und Lautstärke in der Card bedienbar |
| `more_info` | `true` | Ein Klick auf einen Wert öffnet den Dialog seiner Entität mit Verlauf und Einstellungen. Bei LED und Glutabbrand öffnet ihn nur die Beschriftung, die Kachel selbst schaltet. Ein Klick auf das Feuer öffnet den Betriebsstatus |
| `layout` | `auto` | `auto` (schmal = untereinander), `horizontal`, `vertical` |
| `hide` | `[brightness, volume, wifi, ethernet]` | Ausgeblendete Elemente, siehe unten |
| `entities` | automatisch | Entitäten manuell zuordnen, z. B. `temperature: sensor.kamin_temperatur` |
| `flame_intensity` | – | Flammengröße fest vorgeben (0–1), z. B. zum Testen |

Ohne `hide` sind LED-Helligkeit, Lautstärke, WLAN und LAN ausgeblendet, alles andere ist sichtbar; `hide: []` zeigt alles. Werte für `hide`: `flame`, `led_strip` (Lightstripe im Ofenbild), `led_status` (Kachel mit dem Zustand der LED, nur ohne Ofenbild), `name`, `status`, `temperature`, `target_temperature`, `max_temperature`, `heating_progress`, `burn_rate`, `burn_rate_kw` (nur die geschätzten kW), `air_slider`, `draught`, `wood_load`, `wood_logs` (nur die Scheite-Grafik), `door`, `ember_burndown`, `error`, `operating_time`, `led`, `brightness`, `volume`, `wifi`, `ethernet`.

Schlüssel für `entities`: `operation_status`, `temperature`, `target_temperature`, `heating_progress`, `air_slider_position`, `draught`, `weight`, `error_message`, `operating_time`, `burn_rate`, `ember_burndown`, `error`, `door_open`, `led`, `brightness`, `volume`, `wifi_signal_strength`, `ethernet_link`, `control_mode`, `door_open_too_long`, `filter_problem`, `filter_status`.

Werte, die der Ofen nicht liefert (z. B. Holzauflage bei älteren Geräten, Anheizfortschritt außerhalb des Anheizens), werden automatisch ausgeblendet.

Ein komplettes Dashboard-Beispiel steht in [examples/dashboard.de.yaml](examples/dashboard.de.yaml).

## Bild des eigenen Ofens

![Ofenbild](images/stove-picture.png)

1. Card bearbeiten, im Abschnitt **Ofenbild** auf **Bild auswählen …** klicken und ein Frontalfoto deines Ofens wählen (am besten mit weißem Hintergrund, z. B. das Produktbild des Herstellers).
2. Die Card verkleinert das Bild, macht den weißen Hintergrund transparent, schneidet es auf den Ofen zu und **erkennt das Sichtfenster automatisch**. Die rote Markierung zeigt, wo das Feuer erscheint.
3. Falls nötig unter **Sichtfenster** (Links/Oben/Breite/Höhe in Prozent, Eckenradius) nachjustieren, bei einer nicht rechteckigen Scheibe auch unter **Sichtfenster: Form der Scheibe**.
4. **Entfernen** schaltet zurück auf die Feuerstelle.

Das Bild wird in der Card-Konfiguration gespeichert (typisch 10–60 KB), es muss nichts nach `/config/www` kopiert werden. Eine URL geht ebenfalls:

```yaml
stove_image: /local/ofen.png
stove_window: { left: 12, top: 37, width: 70, height: 27 }
stove_window_radius: 6
```

Bitte nur Bilder verwenden, die du nutzen darfst; Produktfotos sind in der Regel urheberrechtlich geschützt.

## Ofenmodell

Unter **Ofenbild → Ofenmodell (Drooff)** wählst du dein Drooff-Modell aus (alle Holz-Kaminöfen, die fire+ unterstützen). Die Karte übernimmt dann den optimalen Zugbereich des Modells: vom Mindestförderdruck (laut den Technischen Informationen von Drooff 12 Pa, bei AROLA 2 und GARDA 2 13 Pa) bis −20 Pa, ab dem Drooff einen Zugbegrenzer vorschreibt. Für BRUNELLO 2, CATANIA, GARDA 2 und AROLA 2 nennt Drooff bei Teillast nur 6 Pa; mit der experimentellen Option „Teillast berücksichtigen“ (Erweitert, standardmäßig aus) beginnt der optimale Bereich bei diesen Modellen bei Brennstufe 1–3 deshalb schon bei −6 Pa. Dass die Brennstufen 1–3 der Teillast aus den Drooff-Unterlagen entsprechen, ist eine Annahme. Drooff verlangt trotzdem, dass der Schornstein 12 bis 20 Pa Zug liefert. Unter „Erweitert: Kaminzug“ lassen sich die Werte weiter anpassen.

Danach grenzt du deinen Ofen Schritt für Schritt ein (83 Produktbilder von Drooff, für jedes Modell): **Variante** (z. B. APRICA 2, Trend, Plus oder BRUNELLO 2 L Groove), **Ausführung** (z. B. Stahl, Stahl mit Verkleidung, Verkleidung, StilBeton) und **Farbe**. Variante und Ausführung erscheinen nur, wenn es beim Modell mehrere gibt. Die Farben zeigt der Editor als kleine Vorschaubilder mit Namen. Ein Klick lädt das Bild aus dem GitHub-Repository der Integration (`pictures/stoves/`); mit der Integration ausgeliefert werden nur die Vorschaubilder. Die Karte stellt das Bild frei, speichert es in der Kartenkonfiguration und nimmt das dafür vermessene Sichtfenster, mit weichem Rand, damit das animierte Feuer in die Scheibe übergeht. Für die Auswahl braucht es einmal Internet, danach lädt die Karte nichts mehr aus dem Internet. Mit **Bild auswählen …** nimmst du stattdessen ein eigenes Foto.

Für ein Modell ohne mitgeliefertes Bild verlinkt die Karte die Produktseite bei Drooff und erklärt, wie das Bild in die Karte kommt:

1. Produktseite öffnen und die gewünschte Ausführung wählen.
2. Das freigestellte Produktbild (Ofen ohne Hintergrund) mit Rechtsklick → „Bild speichern unter …“ auf deinem Gerät speichern.
3. Im Karten-Editor **Bild auswählen …** klicken und die Datei wählen. Der Hintergrund wird entfernt und die Scheibe automatisch erkannt.

Die Produktbilder gehören der

DROOFF Kaminöfen GmbH & Co. KG\
Keffelker Str. 40\
D-59929 Brilon\
Web: [www.drooff-kaminofen.de](https://www.drooff-kaminofen.de)\
Kontakt: [Kontaktformular](https://www.drooff-kaminofen.de/de/service/kontakt/)

Sie werden mit freundlicher Genehmigung von Drooff verwendet und dürfen nur in dieser Integration verwendet werden. Außer durch das Freistellen in der Karte und die Vorschaubilder dürfen sie nicht verändert oder anderweitig genutzt werden (siehe [NOTICE.md](../NOTICE.md) und [pictures/stoves/LICENSE.md](../pictures/stoves/LICENSE.md)). Modellliste und Zugwerte stammen aus Katalog und technischen Informationen von Drooff und können veraltet sein; maßgeblich ist immer die technische Dokumentation deines Ofens.

```yaml
stove_model: brunello2l
```

## Kaminzug als Zeigerinstrument

![Kaminzug](images/draught-gauge.png)

## Zusätzliche Grafiken

![Grafiken](images/graphics.png)

`temp_history`, `timeline` und `wood_usage` lesen die Home-Assistant-Historie (Recorder) und werden alle 5 Minuten aktualisiert. Der Holzverbrauch ist eine Schätzung.

## Eigene Sprache

Im Card-Editor unter **Sprache** einen eigenen Code eintippen (z. B. `es`) und die Texte unter **Erweitert: Sprache / eigene Übersetzung** eintragen. Per YAML:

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

[examples/translations-template.yaml](examples/translations-template.yaml) enthält alle Schlüssel mit den englischen Texten, [examples/translations-example-de.yaml](examples/translations-example-de.yaml) zeigt eine komplette Übersetzung am Beispiel Deutsch. `translations` funktioniert auch mit eingebauten Sprachen, um einzelne Texte anzupassen. Pull Requests mit neuen Sprachen sind willkommen, siehe [Übersetzen](translating.de.md).

## Hinweis

Diese Card wird von Drooff weder unterstützt noch steht sie mit Drooff in Verbindung. Drooff und fire+ sind Marken ihres jeweiligen Inhabers.

## Lizenz

Siehe [LICENSE](../LICENSE).
