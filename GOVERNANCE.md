# How decisions are made

## Who decides

| Role | Who | Decides |
|---|---|---|
| Project lead | Sreepriya Prasannan (Priya Life Science) | Plan, priorities and publishing |
| Publisher | Priya Life Science | Hosting, releases and the project's name |
| Country maintainers | One per country edition. **Ireland: the project lead.** Others not appointed yet | The country profile, its sources and its overlays |
| Clinical reviewer | For each country edition, a registered nurse from that country with care home experience. **Not appointed yet** | Whether a resident form may be released in that edition |
| Specialist reviewers | For example a pharmacist or a solicitor. **Not appointed yet** | Their own subject |
| Review forum | Nurses, a person in charge, healthcare assistants, and a resident, family member or advocate. **Not open yet** | Comments on every form |

## The life of a form

| Status in the file | What it means |
|---|---|
| `draft` | Written by the project. Not for use |
| `comment` | Open for comment for four weeks. Tried with an invented resident |
| `reviewed` | Comments answered. A registered nurse has signed the review sheet |
| `released` | Free to use, version 1.0 or higher, with a next review date |
| `withdrawn` | Taken down the same day because of a safety problem. The reason is in the history |

## Releasing a form

1. Answer every comment. Write down which ones were refused, and why.
2. The nurse signs a printed review sheet for that exact version. The project lead keeps the sheet. It is never put in this folder.
3. With the nurse's agreement, check the name on the public nurse register of that country (for Ireland, the NMBI register). `countries/registry.json` lists the register for each EU country. Where a country has no public register, the nurse shows proof of registration to the project lead, and the review sheet says how it was checked.
4. Fill in `review` in that country's overlay for the form (`countries/<CODE>/forms/<ID>.json`):

```json
"review": {
 "name": "Name as agreed",
 "publish_name": true,
 "registered_nurse": true,
 "register_checked": true,
 "version": "1.0",
 "date": "2027-02-01",
 "next_review": "2028-02-01",
 "sheet": "Signed sheet kept by the project lead"
}
```

5. Set `version` and `status`, add a line to `history`, and build. The build refuses the form if anything is missing.

Some forms also need a specialist. Add each one to `review`, for example `"specialists": {"pharmacist": "Name as agreed"}`.

| Form | Also reviewed by |
|---|---|
| R53 Food, drink and swallowing needs | speech and language therapist or dietitian |
| R45 Blood glucose record | prescriber |
| R46 Seizure record | prescriber |
| R49 Moving and handling plan | physiotherapist or moving and handling adviser |
| R27 As-needed (PRN) medicine record | pharmacist, prescriber |
| R28 Self-administration of medicines assessment | pharmacist |
| M01 Medicines received, returned and disposed of | pharmacist |
| M02 Controlled medicines count | pharmacist |
| M03 Medicine fridge and room temperature | pharmacist |
| M04 Cream and ointment record | pharmacist |
| L06 Decision support and capacity record | adviser on the 2015 decision-making law |
| R18 End of life wishes | palliative care nurse |
| S12 Absence and return to work | employment adviser |
| F11 Escape route, exit and fire door checks | fire safety specialist |
| F16 Water temperature and flushing record | water safety specialist |
| F17 Kitchen temperature record | food safety adviser |
| F12 Outbreak preparedness and management plan | infection control specialist |
| F21 Hand hygiene observation | infection control specialist |
| L03 Data protection file: processing record and breach log | data protection adviser |
| D01 Privacy notice for residents and families | data protection adviser |
| D02 Data rights request record | data protection adviser |
| D03 Data protection impact assessment | data protection adviser |
| D04 Personal data breach report | data protection adviser |
| D05 Supplier data agreement checklist | data protection adviser |
| D06 Photo, video and media consent | data protection adviser |
| D07 Log of records shared | data protection adviser |
| D08 Records kept and destroyed | data protection adviser |
| D09 Staff confidentiality and data duties | data protection adviser |
| D10 Security check of paper and computers | data protection adviser |
| D11 CCTV and monitoring check | data protection adviser |
| D12 Yearly data protection audit | data protection adviser |
| Q09 Audit: medicines | pharmacist |
| H20 Comfort care in the last days | palliative care nurse |

If the nurse does not want to be named, the name must not be in this public folder at all. Write "Name kept by the project lead", and set `publish_name` to `false`.

If two reviewers disagree about safety, the form waits.

## Inspectorates and governments

We may ask an inspectorate to point out errors. We never say that an inspectorate, ministry, government or EU body has checked or approved a form, and we do not use their logos. The build refuses any form whose text claims such approval.

## One country at a time

A review is for one country edition, against that country's rules. The EU core is never released by itself. A country edition may be released while others stay drafts.

## Each home decides

The person in charge checks that a form suits the home and its policies. A form does not make a home compliant.
