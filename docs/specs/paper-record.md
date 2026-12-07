# Paper metadata record

| | |
|---|---|
| Status | Draft |
| Version | 0.1 |
| Owner | Johan Olander |
| Implemented by | MEOW (from Indico, through PURR); the SPMS converter (past conferences) |
| Schema | [`https://specs-docs.jacow.org/schema/paper/0.1.json`](../schema/paper/0.1.json) |
| Accepted | not yet |

## Summary

One persistent JSON record per contribution in a JACoW conference's proceedings. Together with the
conference record, it holds everything needed to generate every output for the contribution: the
proceedings site with its reference exports, the DataCite DOI record, the landing page metadata
(Highwire Press and Dublin Core) and the INSPIRE record. It is stored with the proceedings, so a
site can be rebuilt and a DOI corrected from the stored records, without going back to Indico or
SPMS.

Today each output is built separately, and each describes the paper differently (see the JACoW
reference and DOI metadata consistency plan). With one record, a field fixed once is fixed in every
output. The same record is written for new conferences, from Indico, and for past ones, from SPMS,
so the DOI back-fill and new proceedings share one mapping.

## Scope

In scope: the contribution's own data — title, abstract, authors and their affiliations, how
authors' names are shown, the identifiers of people and institutions, presentation and publication
status, pages, dates, DOI, files, cited references and the record's history.

Not in scope:

- **Conference-level data** (proceedings title, venue, conference dates, ISBN, ISSN, editors,
  publisher). It is in the [conference metadata record](conference-record.md); the paper record
  only names the conference.
- **How Indico or SPMS store the data.** [Where the data comes from](#where-the-data-comes-from)
  lists the sources, but the record doesn't depend on their data models.
- **The JACoW style** of the generated references, which the JACoW style rule set specifies.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14) (RFC 2119, RFC 8174) when, and only when, they
appear in capitals.

### The record

1. A record MUST validate against the JSON Schema named in its `$schema`, and pass the [checks
   that a schema can't express](#validation).
2. A record is created for every contribution listed in the proceedings, published or not, when
   the pre-press proceedings or Final Proceedings first run, whichever comes first, or when the
   SPMS converter first reads a past conference. The pre-press site's reference exports are
   generated from it, with `publication.status` `in_preparation`. It MUST
   NOT be deleted afterwards: a contribution removed from the proceedings gets the publication
   status `withdrawn`. A paper presented twice, under two programme codes (for example also in a
   student poster session), has one record, under its primary code; the other presentations are
   listed in `also_presented_as` and get no record or DOI of their own.
3. `record.id` is the conference ID and the programme code, as in the DOI suffix:
   `IPAC2025-THPM024`. It never changes.
4. `record.version` is 1 for the first record and increases by one with every change.
   Every version after the first MUST have an entry in `changes` that says what changed and why,
   with JSON Pointers to the changed fields. Earlier versions are kept (see [Storage](#storage)).
5. `record.source` names the system the data came from (`indico` or `spms`) and the
   contribution there.
6. The record MUST NOT contain email addresses or other contact details: it is published.
7. Data outside this specification MAY be kept under `extensions`, under a key naming who added it
   (for example `meow`). Generators MUST NOT depend on it for any output defined by this
   specification.

### Text

1. Text is Unicode in NFC normalization. Abstracts separate paragraphs with an empty line.
2. **Titles and abstracts are plain text, without markup**, written as the authors write them:
   `Nb3Sn`, `e+e-`, `R&D`. Unicode subscript and superscript characters (Nb₃Sn) SHOULD NOT be used
   for formulas: they don't match searches for the plain form.

This follows what JACoW has always stored (SPMS and Indico titles are plain text) and what the
outputs need:

| Where the title goes | Markup |
|---|---|
| SPMS, Indico | Plain text |
| DataCite | Free text |
| Highwire Press and Dublin Core tags | Plain text |
| Crossref (journals) | Optional face markup (`<i>`, `<b>`, `<sub>`, `<sup>`, small caps) and MathML |
| CSL-JSON (Zotero, Mendeley) | Optional `<i>`, `<b>`, `<sub>`, `<sup>`, small caps |

If formulas in titles turn out to need it, an optional `title_markup` with the subset Crossref and
CSL share (`<i>`, `<b>`, `<sub>`, `<sup>`) can be added in a minor version, without changing
`title`.

### Authors and their names

1. `authors` lists the authors in the order of the author list on the paper. At least one is a
   `primary` author; the others are `coauthor`. `presenter` marks who presented the contribution.
2. **`given_name` holds all given names in full**, as the author entered them, with diacritics and
   hyphens: `Jean-Pierre`, `Hans-Jürgen Karl`. In records from Indico it MUST NOT hold initials,
   whatever the author chose for display. Records from SPMS hold what SPMS has (see [Records from
   SPMS](#records-from-spms)). `family_name` holds the family name, including particles:
   `Posthuma de Boer`.
3. **`published_name` records how the name is shown on the paper and on the proceedings site**
   (author lists, session and author index pages, the landing page):
    - `given`: `initials` (I. Halvorsen) or `full` (Tomasz Wierzbicki) — the author's choice in
      their JACoW profile in Indico.
    - `initials`: with `given` = `initials`, how separate given names are joined: `spaced`
      (N. J. Olander, the default) or `hyphenated` (N.-J. Olander).
    - `custom_initials`: the initials the author set in their JACoW profile, for initials the rule
      can't derive from the given names (Yongbin → Y.B., Chih-Wei → C.W.), whatever the author
      chose for `given`.
    - `as_printed`: the name exactly as shown.

    The choice only affects how the name is shown. The full given name is always recorded, and
    outputs meant for machines get it. **The reference text for citing the paper always uses
    initials**, as the JACoW style guides say, whatever the author chose (see [Where the name
    choice applies](#where-the-name-choice-applies)).

4. **The rule for `as_printed`** in records from Indico, the same as the Indico JACoW plugin's:
    - `full`: the given names as entered, then the family name.
    - `initials`: every given name becomes its first letter and a period; a hyphenated given name
      keeps its hyphen (Jean-Pierre → J.-P.); separate given names are joined by a space, or by a
      hyphen if `hyphenated`; then the family name.
    - `initials` with `custom_initials`: those initials, then the family name.

    The reference text uses `custom_initials` whatever the author chose for `given`: an author
    who shows the full name (Yongbin Leng) is cited with their own initials (Y.B. Leng).

    | `given_name` | Choice | `as_printed` |
    |---|---|---|
    | Ingrid | initials | I. Halvorsen |
    | Jean-Pierre | initials | J.-P. Koutchouk |
    | Nils Johan | initials, spaced | N. J. Olander |
    | Nils Johan | initials, hyphenated | N.-J. Olander |
    | Nils Johan | full | Nils Johan Olander |
    | Hans-Jürgen Karl | initials | H.-J. K. Müller |
    | Yongbin | initials, custom initials Y.B. | Y.B. Leng |
    | Yongbin | full, custom initials Y.B. | Yongbin Leng (cited as Y.B. Leng) |

    In records from SPMS, `as_printed` is the name as SPMS printed it: its initials (`iname`) and
    the family name, unchanged.

5. `ids` holds the author's person IDs in SPMS and Indico, and `orcid` the ORCID iD as a URL (see
   [Identifiers](#identifiers)). The ORCID iD MUST be one the author verified by signing in at
   ORCID, never one typed by someone else.
6. `affiliations` on an author lists ids from the record's `affiliations`, in the order printed.
   **An author of a published or withdrawn paper MUST have at least one affiliation**; the
   generated outputs (DataCite, the landing page tags) depend on it. An author without an
   institution is given the one they enter in Indico for that case.

### Affiliations

1. The record's `affiliations` lists each institution once, with a local id (`a1`, `a2`, ...).
   Every affiliation MUST be used by at least one author, and every id an author uses MUST exist.
2. `name` is the institution's full name, `abbreviation` its usual abbreviation (KEK), `city` and
   `country` (ISO 3166-1 alpha-2) its location.
3. `ids` holds the institution's ID in Indico (SPMS exports have none), and `ror` its ROR ID as a URL. The ROR ID
   SHOULD be present for every affiliation in records from Indico; a missing one is reported by
   the pre-publication checks.

### Identifiers

People and institutions have been identified differently in three eras. A record keeps every
identifier its source has, so that a person or institution can be followed across eras:

| Era | People | Institutions |
|---|---|---|
| SPMS (proceedings built by JPSP, up to LINAC'22 in 2022) | SPMS person ID (`ids.spms`) | Name, abbreviation, town and country; no ID in the exports |
| Indico (proceedings built by CAT, from FEL'22 in 2022) | Indico user ID on indico.jacow.org (`ids.indico`), when the author is linked to an account | Indico affiliation (`ids.indico`) or free text |
| Indico with ORCID and ROR (JACoW plugin PR #32 onwards) | as Indico, plus the verified ORCID iD (`orcid`) | as Indico, plus the ROR ID (`ror`) |

1. SPMS person IDs are the same across conferences: of the people in two of the three exports
   compared (IBIC'15, IBIC'19, IPAC'19), every shared ID is the same person, sometimes with the
   family name written differently (Sirvent Blasco and Sirvent). An SPMS ID therefore identifies a
   person, and can later be linked to their Indico account or ORCID iD. The reverse doesn't hold:
   51 names have more than one ID, some of them different people (Lin Wang), some probably
   duplicate accounts.
2. IDs from different systems MUST be kept apart: an SPMS ID and an Indico ID with the same number
   are different people.
3. In DataCite, the ORCID iD is the main name identifier. The SPMS ID is sent as it is today
   (scheme `JACoW-ID`, `http://jacow.org/JACoW-<8 digits>`). What is sent for authors from Indico
   is open (see [Open questions](#open-questions)).
4. A name identifier MUST NOT be derived from an email address, a name or an affiliation: it is
   published, and it changes when the person moves.

Today's Indico-era paper DOIs break rule 4. MEOW sends an author ID of its own under the scheme
`JACoW-ID`, built in `event_person_factory`: until November 2024 a slug of the name and
affiliations (`raquel-muñoz-horta-alba-cells-synchrotron`, FEL'22 to LINAC'24), and since MEOW
commit a42f0d1 (21 November 2024) **a slug of the author's email address** where Indico has one
(`jacek-b-biernat-gmail-com`, from IBIC'24 in December 2024). About 2,400 paper DOIs, from IBIC'24
to ERL'24 (October 2026), carry about 17,100 of these identifiers, and MEOW still sends them (see
the [DataCite mapping](datacite.md#what-the-registered-dois-show)). They are corrected with the DOI
back-fill: the corrected records carry the ORCID iD and whatever identifier the open
question settles, and no identifier derived from personal data.

### Presentation and publication

The record keeps whether a contribution was **presented** apart from whether it is **published**,
because the two differ: a paper can be published without being presented, or presented without a
paper.

| `presentation.status` | Meaning |
|---|---|
| `scheduled` | In the programme; the conference hasn't happened yet |
| `presented` | Presented at the conference |
| `not_presented` | In the programme but not presented (no-show) |

| `publication.status` | Meaning |
|---|---|
| `in_preparation` | Before Final Proceedings, also while the paper is on the pre-press site |
| `published` | The paper is in the proceedings |
| `unpublished` | Listed in the proceedings without a paper |
| `withdrawn` | Removed from the proceedings after publication |

Attendance is recorded in Indico during the conference; posters are checked with JICT's poster
police. **JICT records attendance in a field of its own** (a contribution field such as
`CAT_presented`, to be added), from which `presentation.status` comes; `CAT_publish` then only
carries the editorial decision, so that a no-show and an editorial exclusion stay apart (see
[Where the data comes from](#where-the-data-comes-from)). Which combinations a
conference publishes is policy ([Programme codes and paper status](../policy/index.md), planned).

A `published` or `withdrawn` record MUST have the DOI, landing page, pages, issue date, license
and the paper's PDF in `files`, and every author an affiliation. A paper is `published` only in
proceedings that are `published`: on the pre-press site it is still `in_preparation`.

**A withdrawn paper keeps everything it had when it was published**, and adds `withdrawal`: the
date and the reason. Its DOI, landing page, reference exports and metadata stay; the DataCite
record gets a `Withdrawn` date with the reason ([DataCite mapping](datacite.md)), and the landing
page says that the paper was withdrawn, when and why, and keeps its tags
([Landing page metadata](landing-metadata.md)). The reference text is the published form.

### Funding

1. `funding` is the funding acknowledgement as printed in the footnote to the title, in plain text.
2. `funders` lists the funders, each chosen by the authors from a list in Indico (to be added to
   the Indico JACoW plugin) with its ROR ID, or its Crossref Funder ID where it has no ROR ID, and
   the award number where given. It is what DataCite's `fundingReferences` are generated from.
3. Records from SPMS have only `funding`: SPMS's `agency` note isn't turned into funders.

### Publication data

1. `doi` is `10.18429/JACoW-<conference ID>-<code>`.
2. `pages` holds the first and last page in the proceedings, as numbers.
3. `dates`: `received`, `revised` and `accepted` from the editing workflow; `issued` is the day the
   proceedings with this paper were published. The publication year sent to DataCite and in the
   landing page tags is the year of `issued` — never the year an output was generated. The month
   and year in the reference text are the conference's, as the JACoW style says (see the
   [conference record](conference-record.md#dates-and-venue)). Records from Indico MUST have
   full dates; records from SPMS MAY have only the year and month, or the year, where nothing more
   is known.
4. `license` is the license printed on the paper, as an SPDX identifier.
5. `files` lists the published files (paper, slides, poster) with their URL and, where known, size
   and SHA-256 checksum, so a rebuilt site can be checked against the published one.

### Cited references

`cites` lists the references in the paper, in order, as printed, with their DOI where known. The
Reference Search Tool and DataCite (`Cites` relations) are fed from it.

### Storage

1. Each proceedings site stores its records under `meta/`: `meta/<code>.json` for the current
   version of each paper, `meta/<code>.v<version>.json` for earlier versions, and
   `meta/conference.json` for the conference record.
2. The records, every earlier version and the published files are archived in object storage,
   apart from the proceedings sites, so that a site can be rebuilt and a correction traced from
   the archive alone.
3. **Completeness**: every output in [Mappings](#mappings) MUST be generated from the paper records
   and the conference record alone. If an output needs data the records don't have, the data is
   added to this specification, not read from elsewhere.

## Where the name choice applies

| Output | Name shown |
|---|---|
| The paper's author list (prefilled templates) | `as_printed` |
| The proceedings site: author lists, session and author index pages, the landing page | `as_printed` |
| The reference text for citing the paper (Word, LaTeX, BibTeX, RIS, EndNote exports) | Always initials, by the JACoW style: the initials of `as_printed`, `custom_initials`, or by the rule |
| DataCite | `givenName` and `familyName` in full, and `name` as "Family, Given" |
| Highwire Press and Dublin Core tags | `citation_author` and `DC.creator` as "Family, Given", in full |
| INSPIRE | `full_name` as "Family, Given", in full |
| CSL-JSON | `given` and `family` in full (the JACoW CSL style abbreviates them) |

## Where the data comes from

### Records from Indico

MEOW builds the record from what PURR sends:

| Field | Indico (with the JACoW plugin) |
|---|---|
| `code`, `title`, `abstract`, `keywords` | Contribution: code, title, description, keywords |
| `classification` | Contribution: track, session (code, title), contribution type |
| `authors` | Contribution person links: author type (primary or co-author), speaker, display order, first and last name |
| `authors[].ids.indico` | The linked Indico user |
| `authors[].orcid`, `published_name` | The linked user's JACoW profile: ORCID iD, initials format, full first name, and the author's own initials (a new profile field, to be added to the Indico JACoW plugin) |
| `affiliations` | The person link's JACoW affiliations (the plugin's ordered list), each an Indico affiliation with its ID, name, alternative names, city, country and ROR ID (affiliation metadata) |
| `also_presented_as` | Contributions whose field `CAT_duplicate_of` names this contribution's code (MEOW already links them and gives them this contribution's DOI) |
| `funding`, `funders` | Not in Indico yet: a funder list with ROR IDs and award numbers is to be added to the Indico JACoW plugin |
| `presentation` | Contribution: start time. No-shows: JICT's poster police result, which today only reaches Indico as the contribution field `CAT_publish` = No (MEOW leaves such contributions out); JICT is to write it to a field of its own |
| `publication.dates` | Editing: first submission (received), last revision (revised), acceptance (accepted); Final Proceedings (issued) |
| `publication.pages`, `doi`, `files` | MEOW, at Final Proceedings |

### Records from SPMS

The proceedings of conferences up to LINAC'22 (2022) were built by JPSP from SPMS; from FEL'22
(2022) on, CAT built them from Indico. The cut-over is per conference, not by year. The SPMS converter reads SPMS's XML export (produced by JPSP). Three exports were compared, taken at
different stages and with different JPSP versions:

| Export | Taken | Papers | Authors | Stage |
|---|---|---|---|---|
| IBIC'15 | August 2015 | 195 | 613 | Before the conference: no files, pages or editing data |
| IBIC'19 | October 2019 (JPSP 27.1) | 179 | 770 | Pre-release: no pages, every paper "not publishable" |
| IPAC'19 | 2021 (JPSP 32.4) | 1,576 | 5,214 | After the proceedings: pages, files, editing and QA data |

All three follow the same XML schema (`conference.xsd`); later exports only add elements once the
data exists. **A record can only be converted from an export taken after Final Proceedings**: an
earlier one has no pages, and its `publishable` reads "No" for every paper. Where only an early
export exists, the converter takes the pages and the status from the published proceedings and
DataCite records.

| Field | SPMS export | Note |
|---|---|---|
| `code`, `also_presented_as` | `program_codes/program_code/code`, with `primary="Y"` on the primary code | A paper can have several codes: 270 of the 1,576 IPAC'19 papers were also in a student poster session (`SUSPFO...`) |
| `given_name` | `fname` and `mname` | Full first names for 99.8% or more; initials only for 9 of 5,214 (IPAC'19), 2 of 770 (IBIC'19), none in IBIC'15 |
| `published_name.as_printed` | `iname` and `lname` | The initials SPMS printed, curated by editors (see below) |
| `authors[].ids.spms` | `author_id` | The same across conferences; sent to DataCite as JACoW-ID |
| `authors`, `role` | The `contributor` elements of type Primary Author (`primary`) and Co-Author (`coauthor`), in order | The export has one `contributor` element per person and role, so a person can appear several times |
| `presenter` | The person (`author_id`) of the contributor of type Speaker | The Speaker element repeats an author; it adds no author |
| — | Contributor of type Owner | The account that submitted the paper, not a role on the paper; left out |
| `affiliations` | The `institute` elements of the Primary Author and Co-Author contributors: `full_name` (with `abbrev`), `town`, `country_code` | Each contributor element carries its own copy of the person's institutions, marked with `ckey` (PRI, COA, PRE: the role it belongs to). The Owner's copy has no `ckey` and is the account's own list, often with departments; it differs from the paper's affiliations in more than half of IBIC'15's papers. No institute ID |
| `funding` | `agency` | Free text, in 29% of IPAC'19 papers |
| `presentation.start` | The session's `date` (`24-May-19`) and `btime` (`1000`) | Local time without a zone: the converter applies the conference record's `timezone` |
| `presentation`, `publication.status` | `publishable` | E.g. "No, Poster Police Failed" (not presented), "No, Editor Status Code is not Publishable" |
| `pages` | `toc` (first page) and `pages` (count) | Only in exports taken after the proceedings |

**Printed initials can't be derived from the names for about one author in five**: 1,112 of 5,214
in IPAC'19, 130 of 770 in IBIC'19, 120 of 613 in IBIC'15. The editors added middle initials SPMS
has no middle name for (Daniel → D.E.), dropped the hyphen (Chih-Wei → C.W., about 2% of authors),
split Chinese given names by syllable (Mengyu → M.Y.) or dropped a middle name (Gregory Scott →
G.). So `as_printed` is copied from SPMS, never generated.

The converter MUST:

- **detect the encoding per file**: every export declares ISO-8859-1. IBIC'15 is ISO-8859-1, but
  IBIC'19 and IPAC'19 hold UTF-8, so read naively 27 and 124 names come out as "StÃ©phane", and
  titles, abstracts and funding notes are affected too;
- remove control characters, which make 1 of the 14 IBIC'19 files and 3 of the 62 IPAC'19 files
  invalid XML;
- drop the email addresses every export contains;
- map SPMS's country codes to ISO 3166-1: SPMS mixes ISO codes (CH, SE, RU) with its own (D, J, F,
  I, E, UK, PRC, ROC, KOR, AUS, USA);
- take the issue date from the live DataCite record or the proceedings where SPMS has none;
- complete a given name that is only initials from the person's Indico profile, where their SPMS
  ID is linked to an Indico account, and log it in `changes`; otherwise keep what SPMS has.

## Mappings

How each field reaches the generated outputs. Fields marked *(conference)* come from the
[conference record](conference-record.md#mappings).

| Record | DataCite | Highwire Press / Dublin Core | CSL-JSON | BibTeX / RIS | INSPIRE |
|---|---|---|---|---|---|
| `title` | `titles[].title` | `citation_title`, `DC.title` | `title` | `title` / `TI` | `titles[].title` |
| `authors[].given_name`, `family_name` | `creators[]`: `givenName`, `familyName`, `name` = Family, Given, `nameType` Personal | `citation_author`, `DC.creator` = Family, Given | `author[]`: `given`, `family` | `author` / `AU`, with initials by the JACoW style | `authors[].full_name` = Family, Given |
| `authors[].published_name` | — | — | — | — | — |
| `authors[].orcid` | `creators[].nameIdentifiers[]`, scheme ORCID | `citation_author_orcid` | — | — | `authors[].ids[]`, schema ORCID |
| `authors[].ids` | `creators[].nameIdentifiers[]`: SPMS as JACoW-ID; Indico to be decided, never an identifier derived from an email address or name | — | — | — | — |
| `affiliations[]` (via the author) | `creators[].affiliation[]`: `name`, `affiliationIdentifier` (ROR), `affiliationIdentifierScheme` ROR | `citation_author_institution` | — | — | `authors[].raw_affiliations[]` |
| `abstract` | `descriptions[]`, type Abstract | `citation_abstract` | `abstract` | — / `AB` | `abstracts[]` |
| `keywords` | `subjects[]`, after "Accelerator Physics" | `citation_keywords`, `DC.subject` | `keyword` | — / `KW` | `keywords[]` |
| `classification.track`, `subtrack` | `subjects[]`, after the keywords | — | — | — | — |
| `language` | `language` | `citation_language`, `DC.language` | `language` | `language` / `LA` | — |
| `publication.doi` | `doi` | `citation_doi`, `DC.identifier` | `DOI` | `doi` / `DO` | `dois[]` |
| `publication.landing_page` | `url` | — | `URL` | `url` / `UR` | — |
| `publication.pages` | `relatedItems[].firstPage`, `lastPage`; `sizes` ("5 pages") | `citation_firstpage`, `citation_lastpage`, `DC.citation.spage`, `epage` | `page` | `pages` / `SP`, `EP` | `publication_info[].page_start`, `page_end` |
| `publication.dates.issued` | `dates[]` Issued; `publicationYear` and `relatedItems[].publicationYear` from its year | `citation_publication_date`, `DCTERMS.issued` | `issued` | — (they print the conference's month and year, as the reference text does) | `imprints[].date`, `publication_info[].year` |
| `publication.dates.received`, `revised`, `accepted` | `dates[]` Submitted, Updated, Accepted | — | — | — | — |
| `publication.withdrawal` | `dates[]` Withdrawn, with the reason as `dateInformation` | — | — | — | — |
| `publication.license` | `rightsList[]` | `DC.rights` | — | — | `license[]` |
| `publication.files[]` (paper) | `formats` | `citation_pdf_url` | — | — | `documents[]` |
| `cites[].doi` | `relatedIdentifiers[]`, relation Cites | — | — | — | `references[]` |
| `funding` | — | — | — | — | `funding_info[]` |
| `funders` | `fundingReferences[]`: `funderName`, `funderIdentifier` (ROR or Crossref Funder ID), `awardNumber`, `awardTitle` | — | — | — | — |
| `code` | — (it is in the DOI) | — | `number` | — | `publication_info[].artid` |
| *(conference)* proceedings title, ISBN | `relatedItems[]`, relation IsPublishedIn, type ConferenceProceeding, with title and ISBN; `relatedIdentifiers[]` ISBN, IsPartOf | `citation_conference_title`, `citation_isbn`, `DCTERMS.isPartOf` (ISBN) | `container-title`, `ISBN` | `isbn` / `T2`, `SN` | — |
| *(conference)* acronym | — | — | `event-title`, `container-title-short` (Proc. TAC’27) | `booktitle` (Proc. TAC'27) / `J2` | — |
| *(conference)* venue | `geoLocations[].geoLocationPlace` | — | `event-place` | `venue` / `CY` | — |
| *(conference)* conference dates | `dates[]`, type Other, `dateInformation` "Conference dates" | — | `event-date` | — | — |
| *(conference)* publishers | `publisher`; `relatedItems[].publisher`: JACoW Publishing | `citation_publisher`: JACoW Publishing; `DC.publisher`: each | `publisher`, `publisher-place`: JACoW Publishing, Geneva | `publisher` (each, joined by `and`), `address` (Geneva) / `PB` (JACoW Publishing) | — |
| *(conference)* ISSN | `relatedIdentifiers[]` ISSN, IsPartOf | `citation_issn` | `ISSN` | `issn` / `SN` | — |

Where an output can name only one publisher, it names JACoW Publishing (see the
[conference record](conference-record.md#proceedings)). The DataCite mapping in full, with the conference DOI and the corrections of registered DOIs, is
the [DataCite mapping](datacite.md) specification.

## Examples

### From Indico: TAC'27 MOXD01

A record built from contribution MOXD01 of the test conference TAC'27 on the JACoW staging server:
titles, authors, affiliations, ROR IDs and Indico IDs are as in Indico there. The test conference
has no real proceedings, so the DOI, pages, dates and files are illustrative and the DOI is not
registered. Its conference record is the [TAC'27 example](conference-record.md#from-indico-tac27). The ORCID iD is [ORCID's fictitious example iD](https://orcid.org/0000-0002-1825-0097).
The authors show both name choices: I. Halvorsen and R. Ashdown chose initials, Tomasz Wierzbicki
his given name in full.

[Download the example](../schema/paper/examples/TAC2027-MOXD01.json)

```json
--8<-- "schema/paper/examples/TAC2027-MOXD01.json"
```

What is generated from it:

- The author line on the paper and on the proceedings site, from `as_printed`:

    > I. Halvorsen, Tomasz Wierzbicki, R. Ashdown

- The reference text for citing it, always with initials (JACoW style):

    > I. Halvorsen, T. Wierzbicki, and R. Ashdown, "Status of the European Spallation Source Linac
    > Commissioning", in *Proc. TAC'27*, Lund, Sweden, May 2027, pp. 1–5.
    > doi:10.18429/JACoW-TAC2027-MOXD01

- The second author in the DataCite record, with the full given name and ROR IDs:

    ```json
    {
      "name": "Wierzbicki, Tomasz",
      "nameType": "Personal",
      "givenName": "Tomasz",
      "familyName": "Wierzbicki",
      "affiliation": [
        { "name": "European Spallation Source", "affiliationIdentifier": "https://ror.org/01wv9cn34",
          "affiliationIdentifierScheme": "ROR", "schemeUri": "https://ror.org" },
        { "name": "Istituto Nazionale di Fisica Nucleare", "affiliationIdentifier": "https://ror.org/005ta0471",
          "affiliationIdentifierScheme": "ROR", "schemeUri": "https://ror.org" }
      ]
    }
    ```

- The first author's Highwire Press tags on the landing page:

    ```html
    <meta name="citation_author" content="Halvorsen, Ingrid">
    <meta name="citation_author_institution" content="European Spallation Source">
    <meta name="citation_author_orcid" content="https://orcid.org/0000-0002-1825-0097">
    ```

### From SPMS: IPAC'19 WEPGW034

A record built from the SPMS export of IPAC'19 (JPSP, 2021), as the SPMS converter would write it.
The title, abstract, names, printed initials, SPMS IDs, institutes and pages are from the export;
the issue date (only the month is known) from the live DataCite record. The printed initials show
why SPMS's `iname` is kept as it is: E.-S. Kim keeps the hyphen, S.W. Jang doesn't. SPMS has no
ROR IDs, and the abstract keeps the export's text, typos included. The license is CC BY 3.0, as in
the paper's DataCite record. Its conference record is the [IPAC'19
example](conference-record.md#from-spms-ipac19).

[Download the example](../schema/paper/examples/IPAC2019-WEPGW034.json)

```json
--8<-- "schema/paper/examples/IPAC2019-WEPGW034.json"
```

## Validation

`tools/validate.py` in this repository checks a record against its schema and the rules a schema
can't express:

- `record.id` and the DOI match the conference ID and the programme code;
- every affiliation an author refers to exists, and every affiliation is used;
- at least one primary author;
- for records from Indico: `as_printed` follows the rule above, and `given_name` holds no initials
  (a given name that really is one letter would be reported too, and needs a look);
- for records from SPMS: `as_printed` ends with the family name;
- the first page is not after the last, and the dates are in order; records from Indico have
  full dates;
- one `changes` entry for each version after the first;
- no email address anywhere in the record, all text in Unicode NFC, and `https` links; ORCID iDs and
  ROR IDs have correct check digits;
- against its conference record: a published or withdrawn paper only in published proceedings.

```sh
pip install -r tools/requirements.txt
python tools/validate.py meta/*.json
```

Given a site's whole `meta/` directory, the tools leave out the files that aren't records
(`meta/site.json`) and the archived versions (`<code>.v<version>.json`).

Pull requests to this repository run it on the examples.

## Open questions

- **Pre-filling the custom initials.** The JACoW profile gets a field for the author's own initials
  (`custom_initials`), because SPMS printed curated initials that the rule can't derive for about
  one author in five. Should the field be pre-filled from SPMS's `iname` for authors whose Indico
  account is linked to their SPMS ID (which depends on the answer about the SPMS migration), or
  left for authors to fill in?
- **Author identifiers from Indico.** MEOW's author ID is a slug of the email address or of the
  name and affiliations (see [Identifiers](#identifiers)), not an Indico ID, and it goes to
  DataCite under `JACoW-ID`, the scheme of the SPMS IDs. What should replace it: the
  indico.jacow.org user ID under a scheme of its own, the SPMS ID where the account carries one, or
  nothing beyond the ORCID iD? Waiting on whether the migration from SPMS to Indico kept the SPMS
  IDs of the accounts it imported.

## Changes

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-11-16 | Review: records from pre-press on; withdrawn papers keep everything and record `withdrawal`; an affiliation for every author of a published paper; `custom_initials` whatever the display choice; mapping table aligned with the other specifications; SPMS–CAT cut-over per conference; more checks |
| 0.1 | 2026-11-15 | First draft; conference fields moved to the conference record; the reference text shows the conference's month and year; `also_presented_as` and `funding`; SPMS findings from three exports; no name identifiers derived from personal data, and MEOW's email-derived identifiers; `custom_initials`; `funders`; attendance from JICT in its own field; archive in object storage; SPMS initials completed where linked |
