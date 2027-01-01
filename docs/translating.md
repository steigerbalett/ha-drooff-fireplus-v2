# Translating

[Deutsch](translating.de.md)

The texts of the integration and of the dashboard card are in JSON files, one per language. No programming is needed to correct a text or to add a language. Use the [language code](https://en.wikipedia.org/wiki/List_of_ISO_639_language_codes) with two letters as file name, e.g. `es` for Spanish.

| What | Folder | Reference |
| --- | --- | --- |
| Dashboard card and its editor | `custom_components/drooff_fireplus_v2/frontend/i18n/` | `en.json` |
| Setup, entities, messages | `custom_components/drooff_fireplus_v2/translations/` | `en.json` |

## Correcting a text

Change the text in the file of your language and open a pull request.

## Adding a language

1. Copy `en.json` in both folders to your language code, e.g. `es.json`, and translate the texts on the right of the colon. Leave the names on the left, placeholders like `{host}` and words in backticks as they are.
2. Add the language to `LANG_NAMES` in `custom_components/drooff_fireplus_v2/frontend/drooff-fireplus-card.js`, e.g. `es: "Español",`.
3. Run `python3 -m pytest tests/test_translations.py`. It lists missing and unknown texts and wrong placeholders. The tests also run in the pull request.

In Home Assistant, restart after changing a file in `translations/`. For the card, reloading the page is enough.

## Good to know

- The card only loads the language it shows. If its file can not be loaded, the card is English.
- Single texts can also be changed without touching the files, with `translations` in the configuration of the card, see [Own language](dashboard-card.md#own-language).
- The blueprint is not part of this: Home Assistant can not translate blueprints, see [Language](blueprint.md#language).
