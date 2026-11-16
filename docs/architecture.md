---
hide:
  - navigation
  - toc
---

# Architecture

How a paper's metadata travels from where it is typed to where it is read, and which
specification governs each step. The diagram shows the **target**, the flow the specifications
describe, and, with the switch, **today's** flow with its known defects.

<div class="arch">
<div class="arch-view" role="radiogroup" aria-label="Which flow to show">
<input type="radio" name="arch-view" id="arch-target" checked><label for="arch-target">Target</label>
<input type="radio" name="arch-view" id="arch-today"><label for="arch-today">Today (November 2026)</label>
<span class="arch-hint">Select a green or purple box to open its specification.</span>
</div>
<div class="arch-scroll">
--8<-- "assets/architecture.svg"
</div>
</div>

In the *Today* view, faded boxes don't exist yet and red text is a known defect. In the *Target*
view, ✓ names the checker in `tools/` that tests that part.

## The flow

1. **Entered once.** Conference organisers, authors and editors type the data into Indico. The
   Indico JACoW plugin adds the author's ORCID iD and ROR-linked affiliations, taken from the
   registries rather than typed. JICT records who presented their paper. Conferences published
   until 2022 are in SPMS instead, and come from its XML exports.
2. **Built into records.** At Final Proceedings, MEOW (from what PURR sends from Indico) writes
   one [conference record](specs/conference-record.md) and one [paper record](specs/paper-record.md)
   per paper. The SPMS converter writes the same records for past conferences. The records are
   stored with the proceedings site, under `meta/`, and archived in object storage with every
   earlier version.
3. **Generated from the records, and only from them.** The [DataCite metadata](specs/datacite.md)
   of the conference DOI and the paper DOIs, the [landing page tags](specs/landing-metadata.md),
   and the [reference exports](specs/reference-exports.md). The exports are made by
   [shared XSLT templates](specs/reference-exports.md#shared-templates), published on this site,
   so that every tool that offers them gives the same result.
4. **Read.** DataCite and doi.org resolve the DOIs and pass the metadata to discovery services;
   Google Scholar and Zotero read the landing pages; authors cite the papers with the exports.
5. **Corrected.** Because the records hold everything, a registered DOI can be corrected, or a past
   conference's DOI registered, by the DOI back-fill from the records alone, without Indico or SPMS.

## Today and the target

| Step | Today | Target | Specification |
|---|---|---|---|
| Author names | The initials format in the JACoW profile; no initials of the author's own choosing | The author's own initials, in the profile | [Paper record](specs/paper-record.md#authors-and-their-names) |
| Funding | Free text in the paper | Funders with ROR or Crossref Funder IDs and award numbers | [Paper record](specs/paper-record.md#funding) |
| Attendance | Only as the contribution field `CAT_publish` = No | A field of its own, written by JICT | [Paper record](specs/paper-record.md#presentation-and-publication) |
| Conference data | Free-text PURR settings | Structured settings, one per value | [Conference record](specs/conference-record.md#where-the-data-comes-from) |
| Records | None: MEOW builds the site and the DOIs straight from what PURR sends | Written by MEOW and the SPMS converter, stored and archived | [Paper record](specs/paper-record.md#storage) |
| DataCite | Author identifiers made from email addresses; no conference DOIs for past conferences | Generated from the records by the mapping | [DataCite mapping](specs/datacite.md) |
| Landing pages | No tags on the CAT-era sites published so far; an email address in every page's head | Highwire and Dublin Core tags from the records | [Landing page metadata](specs/landing-metadata.md#what-the-landing-pages-show) |
| Reference exports | MEOW's own templates, which differ from the reference text | The shared templates, checked against the reference text | [Reference exports](specs/reference-exports.md#what-the-templates-do-today) |

## Specifications and their checkers

Each specification comes with a reference implementation in `tools/`, which generates the output
from the records and checks any output against the rules. `tools/check.sh` runs them all.

| Specification | Governs | Checked by |
|---|---|---|
| [Paper metadata record](specs/paper-record.md) | The record of each paper | `validate.py` |
| [Conference metadata record](specs/conference-record.md) | The record of each conference and its proceedings | `validate.py` |
| [DataCite mapping](specs/datacite.md) | The metadata sent to DataCite, for new DOIs and corrections | `datacite.py --lint` |
| [Landing page metadata](specs/landing-metadata.md) | The tags in the head of each landing page | `landing.py --lint` |
| [Reference exports](specs/reference-exports.md) | The reference text, the reference XML and the export formats | `references.py --check` |

## Not shown

The paper templates, Cat Scan and the planned JACoW style rule set, which govern how papers are
written and checked rather than their metadata; and the editing workflow in Indico. The Reference
Search Tool is parked: it is meant to use the shared templates once it resumes.
