# Reference exports

| | |
|---|---|
| Status | Draft |
| Version | 0.1 |
| Owner | Johan Olander |
| Implemented by | The shared XSLT templates, and the reference XML that MEOW and the Reference Search Tool build for them; the JACoW CSL style |
| Builds on | [Paper metadata record](paper-record.md), [Conference metadata record](conference-record.md) |
| Style | The JACoW Unique Style Guide (JUStG); until its reference rules are fixed, Annex B of the JACoW MS Word style guide and Appendix B of the JACoW LaTeX style guide |
| Templates | `docs/reference-templates/0.2/xslt/` in this repository, published at `/reference-templates/0.2/xslt/` (0.1 is superseded) |
| Reference implementation | `tools/references.py` in this repository |
| Accepted | not yet |

## Summary

Every paper page on a proceedings site offers the reference for citing the paper in five formats:
Word, LaTeX, BibTeX, RIS and EndNote. This specification defines the one JACoW reference text they
all render, the data they are generated from, and what each format must contain. It adds CSL-JSON,
which the JACoW CSL style turns into the same reference in Zotero and other reference managers.

Today each template has its own author rule, punctuation and page-range dash, and none of them
follows the style guides completely (see [What the templates do today](#what-the-templates-do-today)).
With one definition of the reference text, and a check that runs any set of templates against it,
a template change can be tested before a conference goes out.

## Scope

This specification covers references **to papers in JACoW proceedings**, made from the paper and
conference records: the exports on the proceedings sites, the reference XML that MEOW passes to
the XSLT templates, and CSL-JSON.

It doesn't cover references to other works (journal articles, books, reports), which authors format
themselves, or with the JACoW CSL style, by the JUStG; nor how authors' templates and Cat Scan check
reference lists.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14) (RFC 2119, RFC 8174) when, and only when, they
appear in capitals.

### General rules

1. **Everything comes from the records.** The exports are generated from the paper record and the
   conference record, through the [reference XML](#the-reference-xml), and from nothing else.
2. **One reference text.** The Word and LaTeX exports MUST read exactly as the
   [reference text](#the-reference-text), apart from their markup (italics, quotation marks, the
   DOI command). BibTeX, RIS, EndNote and CSL-JSON carry the same data, field by field, so that a
   reference manager produces the same reference, with one exception: CSL-JSON carries the full
   given names, and can't carry initials, so the JACoW CSL style derives them by the rule. For an
   author with the author's own or curated initials (Y.B. Leng, S.W. Jang), a reference made by a
   reference manager from CSL-JSON reads Y. Leng, S.-W. Jang.
3. **A reference to a paper that isn't in the proceedings carries nothing of the proceedings**:
   no proceedings title, ISBN, ISSN, publisher, editors, pages or DOI, in any format, so that
   reference managers don't file it as a published paper.
4. **The JUStG decides the style.** Where its reference rules are not fixed yet, this specification
   follows Annex B / Appendix B and marks the choices it makes (see [Open questions](#open-questions)).
5. The text is Unicode. Quotation marks and the apostrophe in the acronym are typographic (“ ” ’)
   everywhere except in LaTeX and BibTeX, which write ``` `` ''``` and `'`.

### The reference text

Which form a reference takes depends on the paper's state when the export is made:

| Record | Reference status | Form |
|---|---|---|
| `publication.status` `published`, or `withdrawn` (it keeps everything it had when published) | `in_proceedings` | in *Proc. TAC’27*, place, date, pages, DOI |
| `publication.status` `unpublished` | `unpublished` | presented at TAC’27, place, date, paper code, "unpublished" |
| `publication.status` `in_preparation` (the pre-press site) | `to_be_published` | presented at TAC’27, place, date, paper code, "to be published" |
| — (an author citing a paper of the conference they write for) | `conference` | presented at TAC’27, place, date, paper code, "this conference" |

The `conference` form is never produced by a proceedings site; it is in the templates and the CSL
style for authors, so that all four forms are defined in one place.

The parts, in order, separated by commas:

1. **Authors.** Each author as their initials and family name. The initials are those printed on
   the paper where the author chose initials (`published_name.as_printed` without the family name:
   the rule, hyphenated, the author's `custom_initials`, or SPMS's curated ones); for an author who
   chose the full name, their `custom_initials` where they set them ("Yongbin" → "Y.B."), else
   the initials by the rule ("Tomasz" → "T."). Up to six authors are all
   listed: two joined by "and", three or more with a serial comma ("A, B, and C"). Above six, the
   first author and *et al.* (italic where the format has italics).

    An author who cites the paper MAY list more authors before *et al.*, for example to show a
    particular contribution: the style guides show "A. T. Alpha, B. Beta, *et al.*" for two primary
    authors. How many are listed is the citing author's choice, and checks MUST NOT report it. The
    first author MUST be the paper's first author as published.
2. **Title**, in quotation marks, with the comma outside: “Title”,.
3. **Where.** Published: "in" and *Proc.* and the conference acronym, in italics (*Proc. TAC’27*).
   Otherwise: "presented at" and the acronym, in roman.
4. **Place**: the conference's `venue.as_printed` (Lund, Sweden; Chicago, IL, USA).
5. **Date**: the month and year the conference started, not the issue date of the proceedings:
   the month as a three-letter abbreviation with a period, except May (Jun. 2025, May 2027).
6. **Pages**, published papers only: "pp. 57–59", or "p. 57" for one page, with an en dash.
7. **Paper code**: "paper MOXD01", only where there is no DOI.
8. **Ending**: a period; for the other forms first "unpublished", "to be published" or "this
   conference".
9. **DOI**, published papers only: after the final period, a space and `doi:` and the DOI, with no
   space after the colon and no period after it.

```text
I. Halvorsen, T. Wierzbicki, and R. Ashdown, “Status of the European Spallation Source Linac
Commissioning”, in Proc. TAC’27, Lund, Sweden, May 2027, pp. 1–5. doi:10.18429/JACoW-TAC2027-MOXD01

I. Halvorsen, T. Wierzbicki, and R. Ashdown, “Status of the European Spallation Source Linac
Commissioning”, presented at TAC’27, Lund, Sweden, May 2027, paper MOXD01, unpublished.

S.W. Jang, H. Hayano, and E.-S. Kim, “Development of L-band Cavity BPM for STF”, in Proc. IPAC’19,
Melbourne, Australia, May 2019, pp. 2547–2549. doi:10.18429/JACoW-IPAC2019-WEPGW034
```

The last is a record from SPMS: "S.W." is SPMS's curated initials, which the rule would give as
"S.-W.".

### The reference XML

MEOW passes each paper to the XSLT templates as an XML document. It stays MEOW's format, so that
the templates keep working, with these elements filled from the records; the elements marked
*new* are added, and those marked *changed* get another value than MEOW gives them today.

| Element | From | |
|---|---|---|
| `publisher`, `publisher-venue` | The first of the proceedings' `publishers` (JACoW Publishing): name and place | |
| `publishers/publisher/@name`, `@place` | All `publishers` | *new*, for co-published proceedings |
| `language` | The paper's `language`, as a name (English) | |
| `conference/code` | The conference ID in lower case (`tac2027`) | |
| `conference/booktitle-short` | `conference.acronym` (`TAC'27`) | *changed*: PURR's `booktitle_short` setting |
| `conference/booktitle-long` | `proceedings.title` | *changed*: PURR's `booktitle_long`, which has the acronym in brackets |
| `conference/series`, `series-number` | `conference.series` name and number | |
| `conference/venue` | `conference.venue.as_printed` | *changed*: PURR's free-text `location` |
| `conference/start-date`, `end-date` | `conference.dates` | |
| `conference/year`, `month` | The year and the three-letter English month of `conference.dates.start` (`May`, `Jun`) | |
| `conference/isbn`, `issn` | `proceedings.isbn`, `issn`; no `issn` element where there is none | |
| `conference/doi` | `proceedings.doi` | *new* |
| `contribution/status` | The reference status above | *changed*: MEOW never produces `conference`, and writes `to_be_published` for every paper on a pre-press site |
| `contribution/paper-code` | `code` | |
| `contribution/authors-list/author/first-name`, `last-name` | `given_name`, `family_name` | |
| `contribution/authors-list/author/initials` | The author's initials in the reference (part 1 above) | *new*: the templates MUST print these, not derive initials from `first-name` |
| `contribution/editors-list/editor` | `proceedings.editors`, with `initials` by the rule | `initials` *new* |
| `contribution/title`, `abstract`, `keywords` | `title`, `abstract`, `keywords` | |
| `contribution/pages/start-page`, `end-page`, `number` | `publication.pages`; `number` is the page count; 0 when not published | `end-page` *new* |
| `contribution/url` | `publication.landing_page` | *changed*: the PDF |
| `contribution/doi` | `publication.doi`, published papers only | |

### Formats

| Format | Output | Rules |
|---|---|---|
| Word | An HTML fragment (one `<p>`), pasted into Word | The reference text. Times New Roman 9 pt, justified, line spacing exactly 10.4 pt, 3 pt after (Annex B, Table 1); no hanging indent, which the References style of the JACoW Word template gives. *Proc. …* and *et al.* in italics; the DOI in Liberation Mono 8 pt, on one line, linked to `https://doi.org/<DOI>` |
| LaTeX | `%\cite{key}` and a `\bibitem{key}` | The reference text: ``` ``Title'' ```, `\emph{Proc. TAC'27}`, `\emph{et al.}`, `--` in page ranges, the DOI as `\doi{...}` (the JACoW LaTeX template's command). The characters `\ { } ~ ^ & % $ # _` are escaped |
| BibTeX | One entry | `@inproceedings` when published, `@unpublished` otherwise (also for "this conference"). Key: see [The citation key](#the-citation-key) (`halvorsen:tac2027-moxd01`), the same as the LaTeX `\bibitem`. `author`: every author as "Family, Initials", joined by `and`. `title`, `paper`, `venue`, `month` as the macro (`may`), `year` the conference's, `url` where there is a landing page, `language`, `eventdate`. When published: `booktitle` "Proc. TAC'27"; `pages` `1--5` (`5` for one page); `publisher` (every publisher, joined by `and`) and `address` (JACoW's place) apart; `series`, `number`, `isbn`, `issn`, `doi`. Otherwise: `intype` and `note` with "presented at ..., paper ..., unpublished". Escaped as for LaTeX, with braces as `\textbraceleft{}`, `\textbraceright{}` |
| RIS | Tagged lines | Each line the tag, two spaces, a hyphen, a space and the value; no line without a value, except `ER  - `. `TY` CONF when published, UNPB otherwise; `AU` every author as "Family, Initials"; `TI`; `CY` the venue; `DA` and `PY` the conference's year and month; `UR`; `KW`; `AB`; `LA`. When published: `ED` the editors; `T2` the proceedings title; `J2` "Proc. TAC’27"; `T3` the series; `SP`, `EP`; `PB` (JACoW Publishing); `SN` the ISBN, or the ISSN where there is no ISBN; `DO`. Otherwise: `N1` "presented at ..., paper ..., unpublished" |
| EndNote | EndNote XML | `ref-type` 10 (Conference Proceedings) when published, 47 (Conference Paper) otherwise; authors as "Family, Initials"; `dates` the conference's year and month; `work-type` "Contribution to a conference proceedings", or "Presented at the conference, unpublished" (to be published, this conference). When published: `secondary-title` "Proc. TAC’27"; `publisher`, `pub-location` (JACoW's), `isbn`, `issn`; the DOI in `electronic-resource-num` and as `https://doi.org/<DOI>` in `urls`; `pages` as first-last, or the page for one page (EndNote styles set the dash). Otherwise `secondary-title` the acronym alone |
| CSL-JSON | One CSL item | See below |

#### The citation key

The BibTeX key and the LaTeX `\bibitem` key: the first author's family name, a colon, the
conference ID, a hyphen and the paper code, in lower case ASCII (`halvorsen:tac2027-moxd01`). The
family name is folded to ASCII:

1. letters written as two in ASCII become two: ß ss, æ ae, œ oe, þ th, ĳ ij;
2. every other Latin letter with diacritics becomes its base letter, the letter its Unicode
   decomposition starts with (ş s, ă a, ễ e, ő o), and the letters without one their usual
   equivalent (ø o, ł l, đ d, ð d, ı i, ħ h, ŋ n);
3. spaces become hyphens, and any other character is dropped.

Where nothing of the name is left (a name in another script, 王), the key is the conference ID
and the paper code alone: `tac2027-moxd01`. `tools/references.py` holds the tables (`EXPAND`,
`STROKES`, and the base letters of U+00C0–U+024F and U+1E00–U+1EFF), and the templates carry the
same tables.

**CSL-JSON** carries the full names (`given`, `family`), as for every output meant for machines;
the JACoW CSL style abbreviates them. A published paper is `paper-conference`, with
`container-title` the proceedings title and `container-title-short` "Proc. TAC’27", which the
style prints after "in"; an unpublished one is `speech`, with `status` ("unpublished", "to be
published"). Both have `event-title` (the acronym, "TAC’27"), `event-place`, `event-date` (the
conference), `number` (the paper code), `language`, `abstract` and `keyword` (the keywords, comma
separated), and, when published, `page` ("1-5", or "6" for one page), `DOI`, `URL`, `ISBN`,
`ISSN`, `editor` (the proceedings' editors), `publisher` and `publisher-place` (JACoW Publishing,
Geneva, Switzerland), `collection-title` and `collection-number` (the series) and `issued` (the
paper's issue date). An author's `custom_initials` can't be carried in CSL-JSON (general rule 2).

```json
{
  "id": "TAC2027-MOXD01",
  "type": "paper-conference",
  "title": "Status of the European Spallation Source Linac Commissioning",
  "author": [{ "given": "Ingrid", "family": "Halvorsen" }, { "given": "Tomasz", "family": "Wierzbicki" },
             { "given": "Rachel", "family": "Ashdown" }],
  "event-title": "TAC’27",
  "event-place": "Lund, Sweden",
  "event-date": { "date-parts": [[2027, 5, 3], [2027, 5, 5]] },
  "number": "MOXD01",
  "language": "en",
  "keyword": "linac, commissioning, spallation",
  "container-title": "Proceedings of the 1st Test Accelerator Conference",
  "container-title-short": "Proc. TAC’27",
  "collection-title": "Test Accelerator Conference",
  "collection-number": 1,
  "editor": [{ "given": "Ingrid", "family": "Halvorsen" }, { "given": "Rachel", "family": "Ashdown" }],
  "publisher": "JACoW Publishing",
  "publisher-place": "Geneva, Switzerland",
  "issued": { "date-parts": [[2027, 8, 16]] },
  "page": "1-5",
  "DOI": "10.18429/JACoW-TAC2027-MOXD01",
  "URL": "https://jacow.org/tac2027/doi/jacow-tac2027-moxd01/",
  "ISBN": "978-3-95450-999-7"
}
```

## What the templates do today

Checked with `tools/references.py --check` on the example records and a constructed paper with
seven authors, diacritics, an author with custom initials and LaTeX special characters in the
title, in all four forms.

| Check | MEOW `xslt/` (September 2026) | Shared templates (November 2026) |
|---|---|---|
| Serial comma ("A, B, and C") | missing | ✓ |
| Typographic quotation marks in Word | straight quotes | ✓ |
| *et al.* above six authors | above three | ✓ |
| "this conference" form | no paper code (LaTeX); "unpublished" (Word) | ✓ |
| LaTeX key the same as BibTeX's | no | ✓ |
| RIS lines (two spaces before the hyphen) | one space | ✓ |
| LaTeX escaping | none | ✓ |
| En dash in page ranges | hyphen everywhere | ✓ |
| Curated and custom initials (S.W., Y.B.) | derived from the first name (S.-W.) | ✓ |
| Every initial (J.-P.) | first initial only (J.), in every format | ✓ |
| BibTeX authors as "Family, Initials" | "J. Müller" | ✓ |
| BibTeX month as a macro | `{05}` | ✓ |
| BibTeX key in ASCII | no (`müller:...`) | ✓ |
| RIS `T2` the proceedings title | the series | ✓ |
| EndNote DOI as a URL | the bare DOI | ✓ |
| `publisher` and `address` apart in BibTeX | no | ✓ |

Version 0.2 of the shared templates (November 2026) follows the review of the specifications: the
citation key folds every Latin letter (0.1 dropped ş, ă, ễ and ß and left a key starting with a
colon for a name in another script), references to papers that aren't in the proceedings carry
nothing of the proceedings (0.1 kept the proceedings title, ISBN and publisher, and RIS the
editors), RIS no longer writes the publisher's place as `CP`, and EndNote gives one page as one
page.

The shared templates started as drafts in October 2026, in the Reference Search Tool's repository, that fixed most of what the style guides
and the consistency plan found; in November 2026 they were changed to take the initials from the
new `initials` element (which fixed the curated and custom initials, and every initial in RIS and
EndNote), the en dash in Word, the ASCII key, `publisher` and `address` apart in BibTeX, `T2` and
`SN` in RIS, and the DOI URL in EndNote. They pass `--check` in every form.

## Shared templates

1. **One set of templates** serves every tool that makes these exports: MEOW on the proceedings
   sites and the Reference Search Tool. Neither keeps a copy of its own.
2. **The reference XML is the interface.** Each tool builds the reference XML for a paper, as
   above, and runs the templates on it; the templates read nothing else. A change of the
   reference rules is then made once, in the templates, and a change of the records once, in the
   code that builds the reference XML.
3. The templates MUST keep working on reference XML without the elements marked *new*, falling
   back to what MEOW's reference XML has (initials derived from `first-name`, one publisher), so
   that they can be deployed before MEOW builds the reference XML from the records.
4. A change to the templates is checked with `tools/references.py --check` before it is released.
   `tools/check.sh` checks the newest version against the current rules, and every released
   version against its `SHA256SUMS` only: a released version follows the rules of its time.
5. **The templates live in this repository**, next to this specification and the checker, so that a
   change of a rule, the template change and the passing check go into one commit. Each released
   set has a version directory, `docs/reference-templates/<version>/xslt/`, with the five templates
   and a `SHA256SUMS` file; a released set is never changed, a new version gets a new directory.
6. **The tools fetch a pinned version** from the specs site at build time, and check it:

    ```sh
    # MEOW: into xslt/, where it loads them from (generate_contribution_references.py)
    base=https://specs-docs.jacow.org/reference-templates/0.2/xslt
    for f in bibtex.xml endnote.xml latex.xml ris.xml word.xml SHA256SUMS; do
      curl -fsSO --output-dir xslt "$base/$f"
    done
    (cd xslt && sha256sum -c SHA256SUMS)
    ```

    The Reference Search Tool (PHP) does the same into a directory of its own, and runs them with
    PHP's `XSLTProcessor` (XSLT 1.0, like lxml in MEOW). Once this repository has a public remote,
    a Git submodule is the alternative to fetching.

## Validation

```sh
pip install -r tools/requirements.txt
# the reference text and CSL-JSON of each paper; --status for another form
python tools/references.py meta/conference.json meta/MOXD01.json
# the output of a set of templates
python tools/references.py --xslt docs/reference-templates/0.2/xslt meta/conference.json meta/MOXD01.json
# check a set of templates against the reference text, in every form
python tools/references.py --check docs/reference-templates/0.2/xslt meta/*.json
# only check that released templates match their SHA256SUMS
python tools/references.py --verify docs/reference-templates/*/xslt
```

`--check` renders each paper in every form that applies to it and checks that:

- the Word output, without its HTML, and the LaTeX output, without its markup, read as the
  reference text;
- every RIS line has the tag, two spaces and a hyphen, the record ends with `ER  - `, and the
  authors have the initials of the reference;
- the EndNote output is well-formed XML;
- the templates match their `SHA256SUMS`, where the directory has one;
- the BibTeX entry has balanced braces and the key of the rule above, and the LaTeX `\bibitem`
  the same key; and that the templates fold every letter of the key's tables, and a name in
  another script, as the rule says;
- the forms that aren't in the proceedings carry no proceedings title, ISBN, ISSN, publisher,
  pages, DOI or editors in BibTeX, RIS and EndNote; and EndNote gives one page as one page.

## Open questions

- **For the JUStG.** The reference rules this specification had to choose until the JUStG
  settles them: the en dash in page ranges (the LaTeX guide asks for one, its examples and the
  Word templates use a hyphen); "May" without a period (example [10] in both guides has "May.");
  Decided: the author's own and hyphenated initials print in references as on the paper; above six
  authors the exports give the first author and *et al.*, and a citing author may list more.
- **CSL-JSON on the proceedings site.** Where is it offered: as a sixth export on the paper page,
  embedded in the landing page for Zotero's connector, or both?
- **Adopting the shared templates.** Neither tool uses them yet: MEOW has its own `xslt/`, and the
  Reference Search Tool builds its references with Twig templates. Each needs a change request:
  fetch the pinned templates at build time and, for the Reference Search Tool, build the reference
  XML and run them with `XSLTProcessor`.

## Changes

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-11-16 | How many authors a citation lists before *et al.* is the citing author's choice; the first author is the paper's first author as published |
| 0.1 | 2026-11-16 | Review: templates 0.2; the citation key folds every Latin letter, and a name in another script gives the conference ID and code alone; references to papers not in the proceedings carry nothing of the proceedings; the author's own initials also for authors who show the full name; CSL `editor`, `keyword`, one page; one publisher means JACoW Publishing; withdrawn papers keep their exports |
| 0.1 | 2026-11-15 | First draft, with the checks of MEOW's templates and the shared templates |
