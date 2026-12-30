# Countries and editions

The forms in `forms/` are country-neutral. A country edition puts that country's rules into them without copying the forms: it holds only what differs.

```
countries/
  registry.json          every EU country: inspectorate, main law, nurse register, with official sources
  EU/profile.json        the EU core edition (no country rules; a box on each form for your own)
  IE/profile.json        Ireland
  IE/forms/R03.json      only the parts of form R03 that differ in Ireland
  IE/SOURCES.md          the Irish sources for every form
  _template/             copy this to start a new country
```

## How an overlay works

A file in `countries/<CODE>/forms/` replaces **whole top-level keys** of the core form, for example `reference`, `keep`, `when`, `rulebook` or `layout`. Anything it does not name comes from the core. Keep field `key`s the same as the core, so software and the field list match across editions.

## Add your country

1. Copy `_template/` to `countries/<CODE>/`, using the two-letter ISO code (for example `PT`).
2. Fill in `profile.json`: the inspectorate, the line that names your law, the public register where a nurse's registration can be checked, and the website wording.
3. Write `SOURCES.md`: every law, regulation and guidance document you used, with its official link and the date you read it.
4. For each form where your rules differ, add `forms/<ID>.json` with only the keys that change. Usually that is `reference`, `keep`, `when` and `rulebook`, and sometimes `layout` (for example a time limit in a label) and `example`.
5. Update your country's line in `registry.json`.
6. Run `python build/build.py`. Your edition appears in `dist/<CODE>/`, and the tests check it.
7. Open a pull request. A registered nurse from your country must review each form before it can be released there.

**Rules:** official sources only; no real residents, colleagues or homes; never write that an authority has approved a form; do not copy forms or policies that belong to your employer or a company.

## Countries with regions

In some countries each region or state has its own rules (for example Austria, Belgium, Germany, Italy, Poland and Spain). Make one profile per region, with a code such as `DE-BY` (Bavaria) or `ES-CT` (Catalonia).

## Translations

A translation is an overlay in another language: set `language` in the profile and translate the text keys (`title`, `purpose`, `how_to_use`, `rulebook`, labels in `layout`, and the example). Keep the field keys in English. A translated form needs a reviewer who reads both languages.
