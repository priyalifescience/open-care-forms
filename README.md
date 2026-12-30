# Open Care Forms

*Working name. Draft project, version 0.4, December 2026. 144 draft forms, two editions.*

Free, open care forms for care homes in every EU country. A home adds its own name and logo, then fills in a form on the page, prints it to write on, types into a PDF, or changes it in Word. No login, and nothing is sent anywhere.

A **Priya Life Science open project**, by Sreepriya Prasannan and Priya Life Science.

**Website: https://priyalifescience.com/care-forms/index.html**

![The home page of Open Care Forms](site/guide/home.png)

> **Every form here is a draft. No nurse has reviewed them yet. Do not use them with residents.**
> These are not official forms of any authority, and no inspectorate or government has approved them.

## Two editions, one set of forms

| Edition | For | What is different |
|---|---|---|
| **EU core** (`EU`) | Any EU country | Neutral wording. Each form has a box at the top for **your own national rule** and one for **how long to keep it** |
| **Ireland** (`IE`) | Irish nursing homes | The Irish regulations (S.I. 415/2013 as amended), time limits, keeping periods, HIQA notifications and inspection findings in every form |

Both editions have the same 144 forms, in the same order, with the same field keys, so software and training work across borders. A country gets its own edition when someone writes its profile and a registered nurse from that country reviews the forms. See [countries/README.md](countries/README.md).

[countries/registry.json](countries/registry.json) lists, for all 27 EU countries, who inspects care homes, the main law, and where to check a nurse's registration, with official sources. It was checked with AI research tools on 30 December 2026 and still needs a person to check it.

## What you get

| In `dist/` after a build | What it is |
|---|---|
| `index.html` | The home page: every edition, and every EU country with its inspectorate |
| `guide.html` | How to use it: an 81-second video and seven steps with pictures |
| `about.html` | About the project |
| `<edition>/document-control.xlsx` | An Excel workbook to manage every form and your own policies: numbers, issues, review dates with warnings, changes, paper copies, staff who have read a document, and reviews. Formulas only, no macros |
| `EU/index.html`, `IE/index.html` | The website for each edition: search, add a logo, print, PDF to type in, Word, invented examples, review a form |
| `<edition>/pdf/` | Each form as a PDF to type in, a pack with the first 12 and a pack with all of them |
| `<edition>/word/` | Each form in Word |
| `<edition>/handbook/` | **The handbook**: one long PDF and one Word file with every chapter, every form with its guide page, rule and invented example, and every field |
| `<edition>/field-list.csv` | Every field in every form, so care software can import them |

## Four ways to use every form

| Way | What you get |
|---|---|
| Fill in on the website | Type, tick, then print, save as PDF, or save to a file and open it again later |
| Write by hand | Print it on A4. The boxes stretch to fill the page, with a margin for a ring folder |
| Type into a PDF | A PDF with the home's name and logo |
| Change the form | A Word copy to add, remove or rename parts |

**Your name, logo and colour.** Each home sets its own name, logo and colour once, or takes the colour from the logo. They appear on every page, PDF and Word copy, and can be saved to a settings file for the home's other computers.

**Document control is automatic.** Set a document number, the approver, the date of issue and the review period once. Every copy then carries its number, issue, dates and approver, and the website keeps a document register you can download for Excel.

**A demo** (`#/demo`) shows an invented care home with three filled-in forms. It saves nothing, and does not touch what a home has already set up.

**Nothing is sent.** What people type stays in the page and is gone when it closes, unless they save it to a file. The page's security policy makes the browser block every connection, and a test checks it.

## The first 12 forms

These come first because they match record problems inspectors often find, or staff use them every day. The review starts here.

| Need | Forms |
|---|---|
| Going to hospital and back | R37 Resident summary, R16 Transfer and return |
| Care plans | R03 Care plan, R04 Care plan review |
| Daily care | R05 Daily nursing record, R23 Daily personal care record, S11 Shift handover, R21 Food and fluid chart |
| Skin | R12 Pressure ulcer record |
| Problems found at inspections | N01 Notification log, Q03 Complaint record, S01 Staff file checklist |

**Each of the 12 has a day-to-day sheet for healthcare assistants** (H01 to H12), for example H03 "My part of the care plan" beside the care plan R03. With 16 more daily sheets they form a set of their own on the website, and one PDF to print.

The other forms cover moving in and out, health, skin, risks, medicines, rights and choices, staff, fire, the building and kitchen, infection, complaints, data protection, running the centre and audits. The full list is in the handbook and on the website.

## Data protection

Thirteen forms cover the duties of the GDPR: the privacy notice, rights requests, impact assessment, breach report, supplier contracts, consent, sharing, keeping and destroying records, staff duties, security, cameras, the processing record and a yearly audit. [DATA-PROTECTION.md](DATA-PROTECTION.md) shows which form helps with which article, and compares them with HIPAA for readers in the United States. It is not legal advice.

## How it works

```
forms/<ID>.json                 the country-neutral core of each form: one file each
countries/<CODE>/profile.json   a country's edition: its inspectorate, law line, nurse register and wording
countries/<CODE>/forms/<ID>.json  only what differs in that country (whole top-level keys of the form)
countries/registry.json         all 27 EU countries, with official sources
build/                          makes the websites, PDFs, Word files, handbooks and field lists
```

One command builds every edition, so the website, the PDFs, the Word files and the handbook always match:

```
pip install -r requirements.txt
python build/build.py            # everything, about 5 minutes
python build/build.py --fast     # without the handbooks
python build/build.py --check    # checks only
```

To take the pictures of the guide again after a change to the website (needs Chrome): `node tools/record_guide.mjs`, then build again.

Tests:

```
python tests/test_rules.py
npm install
EDITION=EU node tests/site_check.mjs an-empty-folder
EDITION=EU python tests/pdf_check.py the-same-folder
EDITION=EU node tests/fill_check.mjs another-empty-folder
EDITION=EU node tests/print_check.mjs a-third-empty-folder
node tests/home_check.mjs
```

(Use `EDITION=IE` for the Ireland edition. On Windows PowerShell: `$env:EDITION="IE"`.)

## No nurse, no release

The build stops if someone marks a form as released without a registered nurse's review of that exact version, a check of the nurse's name on the public register in their country, and a future review date. Some forms also need a specialist, for example a pharmacist for medicine forms. A review is for one country edition; the EU core is never released by itself. See [GOVERNANCE.md](GOVERNANCE.md).

## Help us

Nurses, healthcare assistants, managers, residents and families are all welcome. You do not need to know any code. You can review a form, add your country, or translate. See [CONTRIBUTING.md](CONTRIBUTING.md).

**Never send us anything about a real resident, colleague or care home.**

## Licences

- Forms and text: [Creative Commons Attribution 4.0](LICENSE-FORMS.txt). Use and change them, and name the source.
- Code: [Apache 2.0](LICENSE).
- Not included: the Priya Life Science name and logo, and the drawings of Airmid, Sprout and the campus in the video. They belong to Priya Life Science.
- How to cite: [CITATION.cff](CITATION.cff).

## Who leads it

Sreepriya Prasannan, Founder & Editor, Priya Life Science, leads the project. Priya Life Science publishes it.
Contact: sreepriya@priyalifescience.com
