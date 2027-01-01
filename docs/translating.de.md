# Übersetzen

[English](translating.md)

Die Texte der Integration und der Dashboard-Karte liegen in JSON-Dateien, eine je Sprache. Um einen Text zu verbessern oder eine Sprache hinzuzufügen, muss man nicht programmieren. Der Dateiname ist der [Sprachcode](https://de.wikipedia.org/wiki/Liste_der_ISO-639-Sprachcodes) mit zwei Buchstaben, z. B. `es` für Spanisch.

| Was | Ordner | Vorlage |
| --- | --- | --- |
| Dashboard-Karte und ihr Editor | `custom_components/drooff_fireplus_v2/frontend/i18n/` | `en.json` |
| Einrichtung, Entitäten, Meldungen | `custom_components/drooff_fireplus_v2/translations/` | `en.json` |

## Einen Text verbessern

Den Text in der Datei der Sprache ändern und einen Pull Request öffnen.

## Eine Sprache hinzufügen

1. In beiden Ordnern `en.json` unter dem eigenen Sprachcode kopieren, z. B. `es.json`, und die Texte rechts vom Doppelpunkt übersetzen. Die Namen links, Platzhalter wie `{host}` und Wörter in Backticks bleiben, wie sie sind.
2. Die Sprache in `custom_components/drooff_fireplus_v2/frontend/drooff-fireplus-card.js` bei `LANG_NAMES` eintragen, z. B. `es: "Español",`.
3. `python3 -m pytest tests/test_translations.py` ausführen. Der Test nennt fehlende und unbekannte Texte und falsche Platzhalter. Er läuft auch im Pull Request.

Nach Änderungen in `translations/` Home Assistant neu starten. Für die Karte reicht es, die Seite neu zu laden.

## Gut zu wissen

- Die Karte lädt nur die Sprache, die sie anzeigt. Lässt sich die Datei nicht laden, ist die Karte englisch.
- Einzelne Texte lassen sich auch ohne Änderung der Dateien anpassen, mit `translations` in der Konfiguration der Karte, siehe [Eigene Sprache](dashboard-card.de.md#eigene-sprache).
- Der Blueprint gehört nicht dazu: Home Assistant kann Blueprints nicht übersetzen, siehe [Sprache](blueprint.de.md#sprache).
