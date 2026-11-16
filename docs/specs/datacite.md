# DataCite mapping

| | |
|---|---|
| Status | Draft |
| Version | 0.1 |
| Owner | Johan Olander |
| Implemented by | MEOW (new DOIs), the DOI back-fill (corrections of registered DOIs) |
| Builds on | [Paper metadata record](paper-record.md), [Conference metadata record](conference-record.md) |
| DataCite | [Metadata Schema 4](https://schema.datacite.org/) (4.4 or later, for `relatedItems` and the Withdrawn date), REST API JSON |
| Reference implementation | `tools/datacite.py` in this repository |
| Accepted | not yet |

## Summary

JACoW registers a DOI with DataCite for every published paper (`10.18429/JACoW-IPAC2025-MOPB001`)
and, since late 2019, for every proceedings volume (`10.18429/JACoW-IPAC2025`). This specification
says how the DataCite metadata of both is generated from the paper and conference records:
attribute by attribute, for new DOIs and for corrections of the 26,000 DOIs registered since 2016.

The DOIs registered so far were written by four generators (JPSP in the SPMS era, then three
generations of MEOW), each with its own defects. Since November 2024, MEOW publishes slugs of
authors' email addresses as name identifiers, and for a year and a half it sent no affiliations
at all (see [What the registered DOIs show](#what-the-registered-dois-show)). Generating all
DataCite metadata from the records, by one mapping, is what lets the back-fill correct them.

## Scope

This specification covers:

- the DataCite metadata of paper DOIs and conference DOIs, as sent to the DataCite REST API;
- when a DOI is registered, made findable and updated;
- how registered DOIs are corrected.

It doesn't cover the records themselves (the [paper](paper-record.md) and
[conference](conference-record.md) record specifications), the landing pages and their metadata
tags ([Landing page metadata](landing-metadata.md)), or who approves corrections of published
metadata (the planned policy [Changes to published DOI metadata](../policy/index.md)).

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14) (RFC 2119, RFC 8174) when, and only when, they
appear in capitals.

### General rules

1. **Everything comes from the records.** Every attribute is generated from the paper record and
   the conference record of its conference, and from nothing else: not from the time the
   generator runs, not from a generator's defaults, not from settings outside the records. Two
   generators given the same records MUST send the same metadata.
2. **Every attribute is sent.** An update sends every attribute this mapping covers, with an
   empty list where the records have no value (`"contributors": []`), so that it replaces what an
   earlier generator wrote instead of leaving it next to the new values.
3. **No personal data beyond the published name.** No email address, and no identifier derived
   from an email address, a name or an affiliation, is sent (see the paper record's
   [Identifiers](paper-record.md#identifiers)).
4. Text is sent as in the record, in Unicode, without HTML or LaTeX markup. Titles and
   descriptions carry the record's `language` as `lang` (`en`, not `en-us`).
5. `schemaVersion` is `http://datacite.org/schema/kernel-4`. The derived types (`types.ris`,
   `bibtex`, `citeproc`, `schemaOrg`) are left to DataCite, which sets them from
   `resourceTypeGeneral`.

### DOIs, landing pages and state

1. A paper DOI is `10.18429/JACoW-<conference ID>-<code>` and a conference DOI
   `10.18429/JACoW-<conference ID>`, as in the records (`publication.doi`, `proceedings.doi`). DOIs
   are case-insensitive; they are written with `JACoW` and the conference ID as in the records.
2. `url` is the landing page of the record (`publication.landing_page`,
   `proceedings.landing_page`), with `https`.
3. A DOI MAY be created as a draft at any time. It is made findable (`event: publish`) only from a
   record whose status is `published` (the paper's `publication.status`, the proceedings'
   `status`), once its landing page is online. This is today's practice; whether paper DOIs
   become findable at pre-press instead is for the JACoW board to decide (see [Open
   questions](#open-questions)).
4. **A findable DOI stays findable.** It is never deleted or hidden. If a paper is withdrawn after
   publication, its DOI keeps resolving to a landing page that says so, and its metadata is
   updated from the withdrawn record: the same metadata as before, with a Withdrawn date whose
   `dateInformation` is the reason (see [Dates](#dates)).
5. The metadata of a findable DOI is updated whenever its record gets a new version, and from that
   version only.

### Paper DOIs

| Attribute | Value | Rule |
|---|---|---|
| `doi`, `url` | `publication.doi`, `publication.landing_page` | |
| `types` | `resourceTypeGeneral` ConferencePaper, `resourceType` "Conference paper" | Not the other way round, as JPSP and MEOW until 2024 wrote it |
| `creators` | Every author, in the record's order | See [People and institutions](#people-and-institutions) |
| `titles` | `title`, with `lang` | |
| `publisher` | `{"name": "JACoW Publishing"}`: the first of the proceedings' `publishers`, with JACoW's ROR ID as `publisherIdentifier` once it has one | The name only: no place, unlike JPSP's "JACoW Publishing, Geneva, Switzerland" |
| `publicationYear` | The year of `publication.dates.issued` | Never the year the DOI was registered |
| `subjects` | "Accelerator Physics", then `keywords`, then `classification.track` and `subtrack` | |
| `contributors` | None: `[]` | The proceedings' editors are contributors of the volume, so they are in `relatedItems` |
| `dates` | See [Dates](#dates) | |
| `language` | `language` | |
| `identifiers` | None: `[]` | The DOI is not repeated as an alternate identifier |
| `relatedIdentifiers` | IsPartOf the conference DOI (where there is one), the ISBN and the ISSN; Cites every DOI in `cites` | |
| `relatedItems` | One item, IsPublishedIn, type ConferenceProceeding: the proceedings' title, DOI (or ISBN where there is no conference DOI), publication year, first publisher, first and last page, and the editors as contributors of type Editor | |
| `sizes` | "N pages", the number of pages | Not the page range ("69-71 pages") |
| `formats` | The media types of the `paper` files: `application/pdf` | Not "PDF" |
| `rightsList` | `publication.license`, see [Licenses](#licenses) | |
| `descriptions` | `abstract` as Abstract; the conference as SeriesInformation: "<conference title> (<acronym>), <venue as printed>, <dates>" | SeriesInformation names the conference, as in every JACoW DOI so far; the proceedings themselves are the related item |
| `geoLocations` | `geoLocationPlace`: the conference's `venue.as_printed` | |
| `fundingReferences` | One per entry in `funders`: `funderName`, `funderIdentifier` with `funderIdentifierType` ROR or Crossref Funder ID, `awardNumber`, `awardTitle` | Not from the free-text `funding` |

### Conference DOIs

| Attribute | Value | Rule |
|---|---|---|
| `doi`, `url` | `proceedings.doi`, `proceedings.landing_page` | |
| `types` | `resourceTypeGeneral` ConferenceProceeding, `resourceType` "Conference proceedings" | |
| `creators` | The editors, in the printed order | As in every conference DOI so far |
| `titles` | `proceedings.title` ("Proceedings of the 16th International Particle Accelerator Conference") | Not the conference title, nor the `booktitle_long` with the acronym |
| `publisher` | `{"name": "JACoW Publishing"}` | |
| `publicationYear` | The year of `proceedings.dates.issued` | |
| `subjects` | "Accelerator Physics" | |
| `contributors` | The editors again, as Editor; the hosts as HostingInstitution, with ROR IDs | |
| `dates` | See [Dates](#dates) | |
| `identifiers` | The ISBN, type ISBN | The ISBN identifies the volume itself, so it is an alternate identifier, not IsPartOf |
| `relatedIdentifiers` | IsPartOf the ISSN; HasPart every published paper's DOI | |
| `sizes` | "N pages", from `proceedings.pages` | |
| `formats` | The media types of the `volume` files | |
| `rightsList` | `proceedings.license` | |
| `descriptions` | SeriesInformation, as for the papers | |
| `geoLocations` | As for the papers | |

### People and institutions

1. Each author (paper DOIs) or editor (conference DOIs) is sent with `nameType` Personal,
   `givenName` and `familyName` from the record, and `name` as "Family, Given", with a space after
   the comma. The given names are the record's `given_name`, in full where the record has them;
   the editors' names carry no "(Ed.)".
2. `nameIdentifiers` holds the person's ORCID iD (scheme ORCID, `https://orcid.org`) and, for
   records from SPMS, the SPMS ID as it is sent today: scheme `JACoW-ID`,
   `http://jacow.org/JACoW-<SPMS ID in 8 digits>`. `JACoW-ID` MUST NOT be used for anything else.
   What else is sent for authors from Indico is open (see the paper record's open questions);
   until it is settled, nothing is.
3. `affiliation` lists the person's affiliations in the record's order, each with its `name` and,
   where the record has one, its ROR ID (`affiliationIdentifier`, scheme ROR). Every author of a
   published paper and every editor has at least one in the record, so every creator has one.
4. The hosts of the conference are contributors of type HostingInstitution, with `nameType`
   Organizational and their ROR ID as name identifier.

### Dates

| Record | `dateType` | Paper DOI | Conference DOI |
|---|---|---|---|
| `publication.dates.issued` / `proceedings.dates.issued` | Issued | ✓ | ✓ |
| `publication.dates.received` | Submitted | ✓ | |
| `publication.dates.accepted` | Accepted | ✓ | |
| `publication.dates.revised` | Updated | ✓ | |
| `publication.withdrawal` | Withdrawn, `dateInformation` the reason | ✓ (withdrawn papers) | |
| `conference.dates` | Other, `dateInformation` "Conference dates", as an interval (`2027-05-03/2027-05-05`) | ✓ | ✓ |

1. Every date is ISO 8601: a full date, or only the year and month or the year for records from
   SPMS. No time, no month names ("27 May 2025").
2. `publicationYear` is the year of the Issued date.
3. The revision date is Updated, not Valid (Valid is the period in which a resource is valid).
4. No Created date: DataCite records when the DOI was created itself.

### Licenses

`rightsList` holds one entry for the record's license: `rights` the license's name, `rightsUri`
its URL as in the record, `rightsIdentifier` the SPDX identifier in lower case (`cc-by-4.0`),
`rightsIdentifierScheme` SPDX and `schemeUri` `https://spdx.org/licenses/`. It is the record's
license, never a value fixed in the generator: the SPMS-era proceedings checked (IPAC'19, IBIC'19)
are CC BY 3.0, not CC BY 4.0.

The name comes from this table, by the SPDX identifier; a license not in it is added here before
it is used, and the generator refuses one it doesn't know:

| SPDX identifier | `rights` |
|---|---|
| `CC-BY-3.0` | Creative Commons Attribution 3.0 Unported |
| `CC-BY-4.0` | Creative Commons Attribution 4.0 International |

### Corrections

1. A registered DOI is corrected by sending its metadata generated from the current records, in
   full (general rule 2), with a PUT to `/dois/<doi>`. Nothing is edited by hand in DataCite
   Fabrica.
2. A correction never changes a DOI, its state (rule 4 above) or its landing page's location
   beyond the scheme (`http` to `https`).
3. Before a correction is sent, the generated metadata is compared with what DataCite holds; the
   differences are what is reviewed and logged, by the policy on changes to published DOI
   metadata.
4. All registered DOIs are corrected by the back-fill, conference by conference, once the
   conference's records exist (converted from SPMS or rebuilt from Indico). The defects below are
   corrected together, without a separate priority.
5. The back-fill also registers a conference DOI for every conference with paper DOIs that has
   none (those before late 2019), from its conference record, and its paper DOIs then link to it
   (IsPartOf, and the related item identified by the DOI instead of the ISBN).

## What the registered DOIs show

Checked with `tools/datacite.py --lint` against the DOIs in DataCite in November 2026. The rules
are those above; "all" means every DOI checked from that generator.

| Defect | JPSP (2016–2022) | MEOW until November 2024 | MEOW November 2024 – April 2026 | MEOW since April 2026 |
|---|---|---|---|---|
| Type: Text with "ConferencePaper" as the free-text type | all | all | — (`resourceType` is "Text") | — (`resourceType` is "Text") |
| Publisher with the place | all | — | — | — |
| The proceedings' editors as contributors of every paper | all | all | all | all |
| Editors without given and family name | all | all | all | all |
| Authors without given and family name | a few | all | all | all |
| Names written "Family,Given" | — | all | all | — |
| `JACoW-ID` that isn't an SPMS ID | — | all (slugs of name and affiliation; editors numbered 0, 1, 2...) | all (slugs of the email address) | all (slugs of the email address) |
| **Authors without any affiliation** | — | — | all | — |
| Dates not ISO 8601 ("03 May 23", "27 May 2025") | — | all | all | — |
| Revision date as Valid | — | all | all | all |
| Page range in `sizes` ("69-71 pages") | — | all | all | all |
| "PDF" instead of a media type | all | all | all | all |
| No conference dates, no venue, no related item for the proceedings | all | all | all | all |
| License fixed in the code as CC BY 4.0 | — | all | all | all |
| License without SPDX identifier | some ("CC 3.0") | — | — | — |

The changes between MEOW's generations came with three MEOW commits:

- **a42f0d1 (21 November 2024)** added multiple affiliations from Indico. It made the author ID a
  slug of the email address, and turned each person's affiliations into a set, which MEOW sent
  as one list in a single `name` (`"affiliation": [{"name": [...]}]`). DataCite dropped it, so
  **every author of the DOIs registered from IBIC'24 (December 2024) to MEDSI'25 (2 April 2026)
  has no affiliation: 15,236 of the 15,290 authors in 2,201 DOIs** (IBIC'24, EBIST'22, HIAT'25,
  IPAC'25, ICALEPCS'25, IBIC'25, NAPAC'25, SAP'25, MEDSI'25).
- **2b7dd3a (28 April 2026)** sent the affiliations again, added `nameType`, the space after the
  comma, and ISO dates. COOL'25, SRF'25 and ERL'24, registered since, have them.
- None has changed the author ID: the DOIs registered from IBIC'24 to ERL'24 (October 2026) carry
  about 17,100 email-derived identifiers in about 2,400 DOIs, and **MEOW still sends them**,
  against general rule 3. Stopping them before the next proceedings, whatever replaces them,
  keeps the number from growing before the back-fill.

Besides: until 2b7dd3a MEOW set `publicationYear` from the day it ran, so ICALEPCS'23's 338 paper
DOIs say 2024 while their Issued date is in 2023; FEL'19's conference DOI has an ISSN of `""`; and
the conference DOIs have the defects listed in the conference record's
[What today's conference DOIs show](conference-record.md#what-todays-conference-dois-show),
among them IBIC'19's, which describes ICALEPCS'19.

## Examples

Generated by `tools/datacite.py` from the example records; in full:

- [10.18429/JACoW-TAC2027-MOXD01](../examples/datacite/JACoW-TAC2027-MOXD01.json), from the
  [paper record](../schema/paper/examples/TAC2027-MOXD01.json) and the
  [conference record](../schema/conference/examples/TAC2027.json) (Indico);
- [10.18429/JACoW-TAC2027](../examples/datacite/JACoW-TAC2027.json), the conference DOI;
- [10.18429/JACoW-IPAC2019-WEPGW034](../examples/datacite/JACoW-IPAC2019-WEPGW034.json), a
  paper from SPMS, with SPMS IDs and an issue date of only year and month; IPAC'19 has no
  conference DOI, so the related item is identified by the ISBN.

Part of the TAC'27 paper DOI:

```json
{
  "creators": [
    { "name": "Halvorsen, Ingrid", "nameType": "Personal", "givenName": "Ingrid", "familyName": "Halvorsen",
      "nameIdentifiers": [{ "nameIdentifier": "https://orcid.org/0000-0002-1825-0097",
                            "nameIdentifierScheme": "ORCID", "schemeUri": "https://orcid.org" }],
      "affiliation": [{ "name": "European Spallation Source", "affiliationIdentifier": "https://ror.org/01wv9cn34",
                        "affiliationIdentifierScheme": "ROR", "schemeUri": "https://ror.org" }] }
  ],
  "publisher": { "name": "JACoW Publishing" },
  "publicationYear": "2027",
  "contributors": [],
  "dates": [
    { "date": "2027-08-16", "dateType": "Issued" },
    { "date": "2027-04-19", "dateType": "Submitted" },
    { "date": "2027-05-06", "dateType": "Accepted" },
    { "date": "2027-05-04", "dateType": "Updated" },
    { "date": "2027-05-03/2027-05-05", "dateType": "Other", "dateInformation": "Conference dates" }
  ],
  "relatedIdentifiers": [
    { "relatedIdentifier": "10.18429/JACoW-TAC2027", "relatedIdentifierType": "DOI", "relationType": "IsPartOf" },
    { "relatedIdentifier": "978-3-95450-999-7", "relatedIdentifierType": "ISBN", "relationType": "IsPartOf" },
    { "relatedIdentifier": "10.1088/1402-4896/aa9bff", "relatedIdentifierType": "DOI", "relationType": "Cites" }
  ],
  "relatedItems": [
    { "relationType": "IsPublishedIn", "relatedItemType": "ConferenceProceeding",
      "relatedItemIdentifier": { "relatedItemIdentifier": "10.18429/JACoW-TAC2027", "relatedItemIdentifierType": "DOI" },
      "titles": [{ "title": "Proceedings of the 1st Test Accelerator Conference" }],
      "publicationYear": "2027", "publisher": "JACoW Publishing", "firstPage": "1", "lastPage": "5",
      "contributors": [
        { "name": "Halvorsen, Ingrid", "nameType": "Personal", "givenName": "Ingrid", "familyName": "Halvorsen",
          "contributorType": "Editor" },
        { "name": "Ashdown, Rachel", "nameType": "Personal", "givenName": "Rachel", "familyName": "Ashdown",
          "contributorType": "Editor" }
      ] }
  ],
  "sizes": ["5 pages"],
  "formats": ["application/pdf"],
  "descriptions": [
    { "description": "The European Spallation Source linac accelerates protons to 2 GeV ...",
      "descriptionType": "Abstract", "lang": "en" },
    { "description": "1st Test Accelerator Conference (TAC'27), Lund, Sweden, 3–5 May 2027",
      "descriptionType": "SeriesInformation", "lang": "en" }
  ],
  "geoLocations": [{ "geoLocationPlace": "Lund, Sweden" }]
}
```

## Validation

`tools/datacite.py` generates the metadata from records and checks it:

```sh
pip install -r tools/requirements.txt
# the DataCite payloads of a conference and its papers, one file per DOI
python tools/datacite.py --out datacite/ meta/*.json
# check DataCite records, generated or as returned by https://api.datacite.org/dois/<doi>
python tools/datacite.py --lint datacite/*.json
```

The records are validated first (`tools/validate.py`; files that aren't records and archived
versions in `meta/` are left out); DOIs are generated for published proceedings only, and for
their published and withdrawn papers. The generated metadata is checked by the same
rules as `--lint`, which checks on a DataCite record alone what this specification requires:

- the required attributes are there, with the types, publisher and `url` (`https`) as above;
- every person has `nameType` Personal, given and family name, and `name` as "Family, Given";
  every author has an affiliation; `JACoW-ID` holds only SPMS IDs, and ORCID only ORCID iD URLs;
- every date is ISO 8601; there is an Issued date, and `publicationYear` is its year; no Valid
  date; the conference dates and venue are there;
- `sizes` holds a number of pages, `formats` media types, `rightsList` SPDX identifiers;
- the DOI isn't repeated as an alternate identifier, and no related identifier is empty;
- a paper has its proceedings as related item and no editors as contributors; a conference DOI
  has its ISBN as alternate identifier, not as IsPartOf.

## Open questions

- **Author identifiers from Indico** (see the [paper record](paper-record.md#open-questions)):
  what replaces MEOW's email-derived `JACoW-ID`.
- **JACoW's ROR ID.** JACoW has none (the ROR registry was checked in November 2026); one is to be
  requested from ROR, and then sent as `publisherIdentifier` (scheme ROR).
- **DOIs in pre-press papers (board decision).** The pre-press papers print their DOIs, which
  don't resolve until the DOIs are made findable at Final Proceedings. Should they be made
  findable at pre-press, with the pre-press landing pages, and updated at Final Proceedings? A
  findable DOI can't be deleted, so a paper withdrawn after pre-press would keep its DOI with a
  landing page saying so. The question is in the JACoW reference and DOI metadata consistency
  plan for the board.
- **Subjects (board decision).** "Accelerator Physics" is sent as free text, as in every JACoW
  DOI so far. Should a classification with a scheme be added: the OECD Fields of Science
  ("Physical sciences", the scheme DataCite recommends) or INSPIRE's "Accelerators"? The question
  is in the JACoW reference and DOI metadata consistency plan for the board.

## Changes

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-11-16 | Review: withdrawn papers (Withdrawn date); the license table; four generators; `url` checked for `https`; header as the other specifications |
| 0.1 | 2026-11-15 | First draft, with the findings from the DOIs registered by JPSP and MEOW; conference DOIs for past conferences; funding references; JACoW's ROR ID |
