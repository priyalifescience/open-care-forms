# Changes

## 0.4, 30 December 2026

- New name (working): **Open Care Forms**, by Sreepriya Prasannan and Priya Life Science.
- The forms now work in every EU country. `forms/` holds a country-neutral core; `countries/IE/` holds the Irish wording, which is unchanged word for word (checked form by form).
- New EU core edition: on every form, a box for your own national rule and one for how long to keep the record.
- New `countries/registry.json`: the inspectorate, main law and nurse register for all 27 EU countries, with official sources. Needs a person's check.
- New handbook for each edition: one long PDF and one Word file with every chapter, every form with its guide page and invented example, and every field.
- New front page listing every edition and country.
- Fill in any form on the website: type, tick, print, save as PDF, save to a file and open it again.
- Each home's own colour, as well as its name and logo, on every page, PDF and Word copy. It can be taken from the logo, and a pale colour is darkened so that it still prints.
- A settings file, so a home can give all its computers the same name, logo, colour and document control.
- Ctrl+P now prints the form on the screen. Long text runs on to more pages, and each page then says which form it is, whose it is, and its page number. New test: `tests/print_check.mjs`.
- Automatic document control on every copy (document number, issue, issue date, review date, approver), and a document register to download.
- A home can store its own national rule and keeping period for each form, and they print on it.
- The website now makes the browser block every connection, because people type private details into it. New test: `tests/fill_check.mjs`.
- The release rule now names the nurse register of the edition's country. The EU core is never released by itself.
- Ten field keys that named Irish bodies were renamed, for example `hiqa_ref` is now `inspectorate_ref`.
- Ready for GitHub: citation file, code of conduct, safety policy, issue and pull request templates, and workflows that build, test, publish the website and attach the handbooks to each release.
- 43 new draft forms, so there are now 123: 12 for data protection, and 31 for pain, vital signs, wounds, turning, catheters, blood glucose, seizures, night care, moving and handling, bed rails, missing residents, food and swallowing, medicine stock and storage, staff, water, kitchen, equipment, call bells, belongings and hand hygiene. No copyrighted scoring scale is used, and no form prints a clinical limit: the nurse or prescriber writes it.
- New document control workbook for Excel in each edition, with a register of every form, review warnings, and sheets for changes, paper copies, read and signed, and reviews.
- New home page, guide with a video, About page, and a demo with an invented care home.
- 21 new day-to-day sheets for healthcare assistants (H01 to H21), so there are now 144 forms. Each of the first 12 forms has its own daily sheet, and the two link to each other. The website shows the daily sheets right under the first 12, and they print as one pack.
- New DATA-PROTECTION.md: each GDPR duty and the form that helps with it, the European Health Data Space dates, and a comparison with HIPAA.
- Still no nurse has reviewed any form.

## 25 December 2026

- Added 68 more draft forms, so there are now 80. Each has its rule, three steps, an invented example and a one-page print.
- The website opens with the first 12 and lets you choose the others by need.
- Eight forms cannot be released without a specialist as well as a nurse.
- The duty roster now has a name on both the planned and the worked line.
- Printed forms have bigger boxes for handwriting, faint lines in large boxes, and a wider left margin for a ring folder. The questions did not change.
- The website now makes a PDF to type in, with the home's name, line and logo, for one form or many.
- New test for the PDFs: `tests/pdf_check.py`.

## 0.3, 24 December 2026

- First version of the open project, with 12 draft forms, each from one source file.
- Website with logo, printing, Word files, invented examples, status board, version check and review sheet.
- Rule in the build: no nurse, no release.
- No form has been reviewed by a nurse.
