# Landing page metadata

| | |
|---|---|
| Status | Draft |
| Version | 0.1 |
| Owner | Johan Olander |
| Implemented by | MEOW (the DOI landing pages of proceedings sites) |
| Builds on | [Paper metadata record](paper-record.md), [Conference metadata record](conference-record.md) |
| Standards | Highwire Press `citation_*` tags, as [Google Scholar's inclusion guidelines](https://scholar.google.com/intl/en/scholar/inclusion.html#indexing) describe them and as Zotero's Embedded Metadata translator reads them; [Dublin Core in HTML](https://www.dublincore.org/specifications/dublin-core/dc-html/) |
| Reference implementation | `tools/landing.py` in this repository |
| Accepted | not yet |

## Summary

Every JACoW paper DOI resolves to a landing page on the proceedings site. Google Scholar,
repository harvesters and reference managers (Zotero's browser connector) read the paper's
metadata from `<meta>` tags in that page's head: the Highwire Press `citation_*` tags and Dublin
Core. This specification says which tags a landing page carries and how each is generated from
the records.

SPMS-era pages carry tags with defects of their own; the CAT-era sites published so far carry
none, although MEOW can produce them since October 2026. Every page, of both eras, puts a
person's email address in a `<meta name="author">` tag (see [What the landing pages
show](#what-the-landing-pages-show)).

## Scope

This specification covers the head of a paper's landing page: its `<title>`, the Highwire Press
and Dublin Core tags, and what else the head may say about people. It doesn't cover the visible
content and layout of the page, the proceedings site's other pages, or the DataCite metadata
([DataCite mapping](datacite.md)), whose values the tags repeat.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14) (RFC 2119, RFC 8174) when, and only when, they
appear in capitals.

### General rules

1. Every published paper (`publication.status` `published`) has one landing page, the
   `publication.landing_page` of its record, to which its DOI resolves. A withdrawn paper keeps its
   page and its tags; the page says when and why it was withdrawn (`publication.withdrawal`).
2. **The tags come from the records**, the paper record and the conference record, and from
   nothing else; they repeat the values sent to DataCite.
3. **No email address or other contact detail** appears anywhere in the page head, including
   `<meta name="author">`, `generator` and comments. The page MAY have `<meta name="author"
   content="JACoW Publishing">`.
4. The `<title>` is the paper's title.
5. Values are plain text, HTML-escaped, with runs of white space collapsed: no markup, no
   placeholders.
6. The head declares the Dublin Core vocabularies:
   `<link rel="schema.DC" href="http://purl.org/dc/elements/1.1/">` and
   `<link rel="schema.DCTERMS" href="http://purl.org/dc/terms/">`; Dublin Core names are written
   `DC.<element>` for the fifteen DC 1.1 elements (title, creator, subject, publisher,
   identifier, language, rights, ...) and `DCTERMS.<term>` for the other DCMI terms (issued,
   isPartOf), never `DC:` or `dcterms:`.

### The tags

In this order:

| Tag | Value | Rule |
|---|---|---|
| `citation_title` | `title` | |
| `citation_author` | Each author, in order, as "Family, Given" in full | Followed by that author's tags below |
| `citation_author_institution` | Each of the author's affiliations, in order: its name | After its author |
| `citation_author_orcid` | The author's ORCID iD as a URL, where the record has one | After its author |
| `citation_publication_date` | `publication.dates.issued`, as YYYY/MM/DD | YYYY/MM or YYYY for records from SPMS that have no more: never an invented day |
| `citation_conference_title` | `proceedings.title` ("Proceedings of the 16th International Particle Accelerator Conference") | Not the acronym, place and dates |
| `citation_publisher` | The first of the proceedings' `publishers` ("JACoW Publishing") | The name only; one tag, so JACoW |
| `citation_firstpage`, `citation_lastpage` | `publication.pages` | Both, also for a one-page paper |
| `citation_doi` | `publication.doi` | |
| `citation_isbn`, `citation_issn` | `proceedings.isbn`, `issn` | Where there is one |
| `citation_keywords` | One tag per keyword | |
| `citation_language` | `language` | |
| `citation_abstract` | `abstract` | |
| `citation_pdf_url` | The URL of the `paper` file, `https`, on the same site as the landing page | |
| `DC.title` | `title` | |
| `DC.creator` | Each author, as for `citation_author` | |
| `DCTERMS.issued` | `publication.dates.issued`, ISO 8601 (2027-08-16) | |
| `DC.publisher` | Each of the proceedings' `publishers`, JACoW first | |
| `DC.identifier` | `https://doi.org/` and the DOI | |
| `DCTERMS.isPartOf` | `urn:ISBN:` and the ISBN | Where there is one |
| `DC.subject` | One tag per keyword | |
| `DC.language` | `language` | |
| `DC.rights` | The URL of `publication.license` | |
| `DC.citation.spage`, `DC.citation.epage` | `publication.pages` | Not DCMI terms: the names Open Journal Systems uses for pages next to Dublin Core |

`citation_author_institution`, `citation_author_orcid`, `citation_doi`, `citation_keywords`,
`citation_language` and `citation_abstract` are Highwire Press tags that Google Scholar's
guidelines don't list; Zotero and other harvesters read them.

**No `citation_journal_title`**: a conference paper has `citation_conference_title` only, or Google
Scholar takes it for a journal article. Tags without a value are left out, never written empty.

## What the landing pages show

Checked with `tools/landing.py --lint` against the live landing pages in November 2026, and
against MEOW's landing page template.

| | JPSP (SPMS era) | MEOW, sites published so far | MEOW since b0d97a7 (October 2026, no site yet) |
|---|---|---|---|
| Highwire and Dublin Core tags | yes in the pages checked from IPAC'16 to LINAC'22; none for FEL'15 | **none** (IPAC'25, COOL'25, SRF'25, ERL'24 checked) | yes |
| `<meta name="author">` | an editor's email address, with the dots replaced by spaces | a developer's email address | a developer's email address |
| `<title>` | "DOI - JACoW-IPAC2019-WEPGW034" | the paper code | the paper title |
| `citation_author_institution`, `citation_author_orcid` | none | — | none |
| `citation_publication_date` | an invented day (2019/06/01 for June 2019) | — | ✓ |
| `citation_conference_title` | "10th Int. Particle Accelerator Conf. (IPAC'19), Melbourne, Australia, 19-24 May 2019" | — | "IPAC2025, Taipei, Taiwan, ..." (code, venue, dates) |
| `citation_journal_title` | — | — | "Proceedings of IPAC2025" |
| Pages of a one-page paper | ✓ | — | left out (only a range "a-b" gives pages) |
| Issue date in Dublin Core | the unfilled placeholder `meta_cit_date` (IPAC'16), otherwise YYYY/MM: not ISO 8601 | — | YYYY/MM/DD: not ISO 8601 |
| Dublin Core names | `DC:identifier`, `dcterms:issued`, `dcterms:isPartOf` | — | `dcterms:issued`, `dcterms:isPartOf` |
| `citation_pdf_url` | `http` in some (IPAC'19), `https` in others (IPAC'21) | — | ✓ |
| Publisher | "JACOW Publishing, Geneva, Switzerland" | — | "JACoW Publishing, Geneva, Switzerland" |
| Keywords | one tag, comma-separated | — | one tag, comma-separated |

So the CAT-era papers published so far can't be indexed from their landing pages by Google
Scholar. Every site regenerated with the current MEOW gets tags, but
without institutions or ORCID iDs, with a conference title Scholar doesn't recognise, and with
the journal title that makes it misclassify the papers.

## Examples

Generated by `tools/landing.py` from the example records:
[TAC2027-MOXD01](../examples/landing/TAC2027-MOXD01.html) (from Indico) and
[IPAC2019-WEPGW034](../examples/landing/IPAC2019-WEPGW034.html) (from SPMS, issue date of only
year and month). Part of the first:

```html
<title>Status of the European Spallation Source Linac Commissioning</title>
<link rel="schema.DC" href="http://purl.org/dc/elements/1.1/">
<link rel="schema.DCTERMS" href="http://purl.org/dc/terms/">
<meta name="citation_title" content="Status of the European Spallation Source Linac Commissioning">
<meta name="citation_author" content="Halvorsen, Ingrid">
<meta name="citation_author_institution" content="European Spallation Source">
<meta name="citation_author_orcid" content="https://orcid.org/0000-0002-1825-0097">
<meta name="citation_author" content="Wierzbicki, Tomasz">
<meta name="citation_author_institution" content="European Spallation Source">
<meta name="citation_author_institution" content="Istituto Nazionale di Fisica Nucleare">
...
<meta name="citation_publication_date" content="2027/08/16">
<meta name="citation_conference_title" content="Proceedings of the 1st Test Accelerator Conference">
<meta name="citation_publisher" content="JACoW Publishing">
<meta name="citation_firstpage" content="1">
<meta name="citation_lastpage" content="5">
<meta name="citation_doi" content="10.18429/JACoW-TAC2027-MOXD01">
...
<meta name="DCTERMS.issued" content="2027-08-16">
<meta name="DC.identifier" content="https://doi.org/10.18429/JACoW-TAC2027-MOXD01">
<meta name="DCTERMS.isPartOf" content="urn:ISBN:978-3-95450-999-7">
```

## Validation

```sh
pip install -r tools/requirements.txt
# the head of a paper's landing page (or of all of a site's papers: meta/*.json)
python tools/landing.py meta/conference.json meta/MOXD01.json
# check landing pages (files or URLs) against the rules
python tools/landing.py --lint https://jacow.org/ipac2025/doi/jacow-ipac2025-thps127
# ... and that a page has exactly the tags of its records
python tools/landing.py --lint page.html --records meta/conference.json meta/MOXD01.json
```

`--lint` checks that the required tags are there (`citation_title`, `citation_author`,
`citation_publication_date`, `citation_conference_title`, `citation_doi`, `citation_pdf_url`,
`DC.title`, `DC.creator`, `DCTERMS.issued`, `DC.identifier`); that there is no
`citation_journal_title`, no email address in a tag or in a comment in the head, no unfilled
placeholder, and no `DC:`, `dcterms:`, `DC.issued` or `DC.relation.ispartof` name; that dates
have their formats and the PDF URL is `https`; that every author has an institution; and that
`citation_author` and `DC.creator` list the same number of authors. With `--records`, the page's
citation and Dublin Core tags must be exactly those of the records, in order, and the page must
have a `<title>` that is the paper's title.

## Open questions

- **The proceedings home page.** Should the page of the volume (the conference DOI's landing page)
  carry Dublin Core tags of the proceedings: title, editors, publisher, issue date, ISBN?
- **schema.org.** Should landing pages also carry schema.org `ScholarlyArticle` metadata as
  JSON-LD, which general search engines read?
- **Regenerating the CAT-era sites.** The CAT-era sites published so far have no tags. Are they
  regenerated, once MEOW follows this specification, or their landing pages patched?

## Changes

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-11-16 | Review: `DCTERMS.issued`, no `DC.relation.ispartof`; the sources of the tags named; withdrawn papers keep their tags; `--lint` also checks comments and a missing `<title>` |
| 0.1 | 2026-11-15 | First draft, with the checks of the JPSP and MEOW landing pages |
