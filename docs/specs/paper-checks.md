# Paper checks

| | |
|---|---|
| Status | Draft |
| Version | 0.1 |
| Owner | Johan Olander |
| Implemented by | Cat Scan: `catscan-checker` (Word) and `catscan-latex` (LaTeX) |
| Builds on | The JACoW Word template and LaTeX class, the JACoW style guides for Word and LaTeX, [Reference exports](reference-exports.md), [Paper metadata record](paper-record.md) |
| Accepted | not yet |

## Summary

Cat Scan checks the papers authors submit to Indico against the JACoW templates and style guides,
and leaves its report on the paper's revision as a comment. Its rules are written into its code:
style names, font sizes, spacing, margins and the reference checks, each in the Python or Go file
that checks it, with no reference to where the rule comes from.

This specification lists every rule Cat Scan checks today (November 2026), the source each comes
from, and where Cat Scan, the templates and the guides disagree. It is the first draft of the
JACoW style rule set: the one versioned, machine-readable set of rules that the templates, the
guides, Cat Scan and the reference exports are to follow.

## Scope

This specification covers what Cat Scan checks in a paper's source file (`.docx` or `.tex`) and
how it reports it. It doesn't cover how authors write their papers (the style guides), how
references are generated for citing JACoW papers ([Reference exports](reference-exports.md)), or
how Cat Scan is deployed.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as described in
[BCP 14](https://www.rfc-editor.org/info/bcp14) (RFC 2119, RFC 8174) when, and only when, they
appear in capitals.

### General rules

1. **Every check has a source.** Each rule a checker applies MUST come from a source listed in
   [The sources](#the-sources): the template, a style guide or a JACoW specification. A rule
   without a source is either added to a source or dropped.
2. **One value in one place.** A value (a font size, a style name, an indent) is defined once, in
   the rule set, and read from there by the checkers; until the rule set exists, the
   [inventory](#the-rules) below is that place.
3. **What a check must not report.** A choice the rules leave to the author is not an error: how
   many authors a reference lists before *et al.* (see [Reference
   exports](reference-exports.md#the-reference-text)) and, in general, anything the sources call
   optional.
4. **Errors and warnings.** Each check is an error (the paper must be corrected before
   publication) or a warning (an editor should look). The report says which, what is wrong,
   and where in the paper.
5. **No paper content to outside services** without a decision of the JACoW board (the planned
   policy on AI in paper processing). Cat Scan's LaTeX checker sends the issues it found in a
   paper's references to Google Gemini for a summary; until the policy is decided, it runs
   without (staging) and lists the issues instead.
6. **Names and titles from Indico.** The title and author list in the paper are compared with
   the contribution in Indico, the source of the paper record, not with a copy elsewhere.

### The sources

| Source | Version checked | Where |
|---|---|---|
| JACoW Word template (`JACoW_MSWord.dotx`) | As bundled in the Indico JACoW plugin (November 2026) | `indico_jacow/paper_templates/bundled/MSWord/` |
| JACoW LaTeX class (`jacow.cls`) | v3.00, 2026-02-02, as bundled in the Indico JACoW plugin | `indico_jacow/paper_templates/bundled/LaTeX/` |
| Style guide for JACoW conference papers (Word) | February 2026 | JACoW website ([Templates](https://www.jacow.org/Authors/Templates)); versioned in Git |
| JACoW LaTeX style guide | February 2026 | JACoW website |
| [Reference exports](reference-exports.md) | 0.1 | this site |

The template and the class implement the guides. Where they agree, the value is settled; where
they disagree, the inventory says so.

#### Page

| | Word template | Word guide | LaTeX class | LaTeX guide |
|---|---|---|---|---|
| Page size | 11901 × 15842 twips (595 × 792 pt) | 595 × 792 pt (20.99 × 27.94 cm) | 595 × 792 bp | 595 × 792 pt (210.0 × 279.5 mm) |
| Margins top, bottom | 19 mm (1077 twips) | 19 mm (0.75 in) | 19 mm (18.5 mm with `a4paper`, by the class's comments) | set by the class |
| Margins left, right | 20 mm (1134 twips) | 20 mm (0.79 in) | from the text width, 170 mm | set by the class |
| Columns | two, 5.08 mm apart (288 twips) | two of 82.5 mm, 5.3 mm (0.2 in) apart | two, 5 mm apart (`columnsep`) | two of 82.5 mm and a 5 mm gutter, 170 mm |

The page is JACoW's own size: the width of A4 and the height of US Letter. The Word guide's gap of
"5.3 mm (0.2 in)" disagrees with itself (0.2 in is 5.08 mm) and with its own text width (2 × 82.5
+ 5.3 is 170.3 mm, not 170 mm); the template's 5.08 mm and the class's 5 mm are what papers have.

#### Word styles

From the template's `styles.xml`, with the Word guide's Table 2 (Summary of Styles) and Annex B
Table 1 (Formatting of References):

| Style | Template | Word guide |
|---|---|---|
| `JACoW_Paper Title` | 14 pt, centred, 3 pt after | 14 pt bold uppercase, 0 pt before, 3 pt after |
| `JACoW_Author List` | 12 pt, centred, 9 pt before, 12 pt after | 12 pt, 9 pt before, 12 pt after |
| `JACoW_Abstract_Heading` | 12 pt, 0 pt before, 3 pt after | 12 pt italic, 0 pt before, 3 pt after |
| `JACoW_Section Heading` | 9 pt before | 12 pt bold uppercase, centred, 9 pt before, 3 pt after |
| `JACoW_Subsection Heading` | (from Heading 3) | 12 pt italic, Title Case, left, 6 pt before, 3 pt after |
| `JACoW_Third-level Heading` | 6 pt before, 0 pt after, first line 0.33 cm | 10 pt bold, run in, 6 pt before, 0 pt after |
| `JACoW_Body Text Indent` | justified, first line 0.33 cm (187 twips) | 10 pt, justified, first line 0.33 cm |
| `JACoW_Bulleted List`, `JACoW_Numbered list` | left 0.69 cm, hanging 0.36 cm | left 0.33 cm (0.3 cm in the text), hanging 0.36 cm |
| `JACoW_Reference when <= 9 Refs` | 9 pt, justified, line exactly 10.4 pt, 3 pt after, hanging 0.52 cm | 9 pt, justified, line exactly 10.4 pt, 0 pt before, 3 pt after, hanging 0.52 cm |
| `JACoW_Reference #1-9 when >= 10 Refs` | as above, left 0.68 cm, hanging 0.52 cm | left 0.16 cm, hanging 0.52 cm |
| `JACoW_Reference #10 onwards` | as above, hanging 0.68 cm | hanging 0.68 cm |
| `JACoW_Reference url_doi` | Liberation Mono 8 pt | Liberation Mono 8 pt |
| `JACoW_Footnote Text` | 8 pt | 8 pt |

Word measures a hanging indent from the left indent, the guide from the margin, so the
template's left 0.69 cm with hanging 0.36 cm is the guide's 0.33 cm and 0.36 cm, and the
template's left 0.68 cm with hanging 0.52 cm the guide's 0.16 cm and 0.52 cm.

### The rules

What Cat Scan checks today, from its code (`catscan-checker` of February 2026, `catscan-latex` of
June 2025), with the source of each rule. **Status**: ✓ agrees with the sources; **≠** disagrees;
**no source**: the sources don't say it; **not checked**: Cat Scan states the rule in its help text
but doesn't check it.

How Cat Scan reports: each section of the Word report is Ok, a Warning or an Error, from its
checks; every check also counts in a score, which has no pass mark. The Indico comment on a Word
paper only links to the report; on a LaTeX paper it lists the issues. Values were compared exactly
(a first-line indent of 9.35 pt, not 9.36; on the branch, indents within 0.6 pt pass, see item 15),
and the font family is never compared.

#### Page and file (Word)

| ID | Check | Cat Scan | Source | Status |
|---|---|---|---|---|
| `page-size` | Page size of each section | JACoW (210 × 279.5 mm), A4 (210 mm wide, any height) or US Letter (8.5 in wide, any height) | Guides: the JACoW page, 595 × 792 pt | **no source** for A4 and Letter |
| `margins` | Margins (top, bottom, left, right) | JACoW 19, 19, 20, 20 mm; A4 37, 19, 20, 20 mm; Letter 0.75, 0.75, 0.79, 1.02 in | Guide: 19, 19, 20, 20 mm on the JACoW page | ✓ for the JACoW page; **no source** for A4 and Letter |
| `columns` | One column, or two 0.51 cm apart | 0.51 cm | Template: 288 twips (0.508 cm) | ✓ |
| `tracking` | No tracked changes | Rejects the file (only insertions are detected) | — | **no source**; reasonable |
| `docx` | The file is `.docx` | — | — | ✓ |

#### Styles (Word)

| ID | Check | Cat Scan | Source | Status |
|---|---|---|---|---|
| `styles-present` | The 14 JACoW styles are in the document | Error if one is missing | Template | ✓ (but `JACoW_Third-level Heading` is checked under another name elsewhere, see below) |
| `styles-only` | Every paragraph uses a JACoW style or a caption style | Warning per paragraph; `Normal` is warned about | Guide: "Standard JACoW styles" | ✓, but the template's other paragraph styles (body text without indent, footnotes, table text, equations) are warned about too |
| `template-current` | "The latest JACoW template must be used" | — | Guide | **not checked** (only the style names are) |

#### Title, authors, abstract (Word)

| ID | Check | Cat Scan | Source | Status |
|---|---|---|---|---|
| `title-format` | Title paragraph | centred, 14 pt, bold, 0 pt before, 3 pt after | Guide Table 2; template | ✓ |
| `title-case` | Title in uppercase | more than 70% of letters uppercase | Guide: uppercase, single letters may be lowercase (GeV, SwissFEL) | ✓ |
| `author-format` | Author list paragraphs | centred, 12 pt, 9 pt before, 12 pt after, not bold or italic | Guide Table 2, Annex A | ✓ |
| `author-case` | Upper and lowercase | — | Guide | **not checked** |
| `abstract-present` | A paragraph reading "Abstract" | no report at all without it | Template | ✓ |
| `abstract-format` | Abstract heading | 12 pt italic, 0 pt before, 3 pt after | Guide Table 2 | ✓ |
| `*-style-name` | Title, author list and abstract heading in their JACoW style | counted in the score only | Template | ✓, but has no effect on the result |

#### Headings and body text (Word)

| ID | Check | Cat Scan | Source | Status |
|---|---|---|---|---|
| `h-section` | Section headings | centred, 12 pt bold, 9 pt before, 3 pt after; uppercase not checked | Guide: 12 pt bold uppercase, centred | ✓ (case **not checked**) |
| `h-subsection` | Subsection headings | 12 pt italic, 6 pt before, 3 pt after; Title Case not checked | Guide | ✓ (case **not checked**) |
| `h-third` | Third-level headings | 10 pt bold, 6 pt before, 0 pt after, no alignment | Guide: 10 pt bold, run into the paragraph; template: justified, first line 0.33 cm | **≠**: looked for under the style name `JACoW_Third - Level Heading`; the template's is `JACoW_Third-level Heading`, so third-level headings aren't recognised, and long ones are checked as body text. Once recognised, the template's own fail: a run-in heading is a justified, indented paragraph, and only its first words are bold |
| `para-format` | Body paragraphs of 50 characters or more | justified, 10 pt, 0 pt before and after, first line 9.35 pt (0.33 cm) | Guide; template (187 twips) | ✓ |
| `font-family` | Times or Times New Roman, and Symbol | — | Guide: Fonts, checklist | **not checked** |
| `no-page-numbers` | No page numbers | — | Guide | **not checked** |

#### Figures and tables (Word)

| ID | Check | Cat Scan | Source | Status |
|---|---|---|---|---|
| `fig-caption` | "Figure n:" with a colon | Error otherwise | Guide | ✓ |
| `fig-numbering` | One caption per number, no gaps, each figure cited in the text | Error | Guide: numbered in ascending order | ✓ |
| `caption-styles` | Captions in a caption style | Word's `Caption`, `Figure Caption`, `Table Caption` and their Multi Line forms | Template: `JACoW_Fig_Caption`, `JACoW_Table_Caption` and their Multi Line forms | **≠**: captions in the template's own styles always get a warning |
| `fig-format` | Caption 10 pt, 3 pt before, at least 3 pt after; centred up to 55 characters, justified above | 55 characters stand for "one line"; 40 to 80 characters always a warning | Guide: one line centred, more justified | ✓ (the length is an approximation) |
| `fig-mention` | "Fig. n" in a sentence, "Figure n" at its start; caption below the figure, ending with a period | — | Guide | **not checked** |
| `tbl-caption` | "Table n:" | Error otherwise | Guide | ✓ |
| `tbl-titlecase` | Caption in Title Case | strict title case (`titlecase` library) | Guide: principal words capitalised | ✓ (stricter than the guide) |
| `tbl-no-period` | No period at the end | Error for any period | Guide: a heading without a period, **or** a sentence in sentence case with a period | **≠**: a sentence caption is correct but reported |
| `tbl-order`, `tbl-used` | Tables numbered in order, each cited | order: Error; cited: shown, but not part of the result | Guide | ✓ order; `tbl-used` has no effect |
| `tbl-format` | Caption 10 pt, at least 3 pt before, 3 pt after; centred up to 55 characters, justified above | as figures | Guide Table 2 | ✓ |

#### References (Word)

| ID | Check | Cat Scan | Source | Status |
|---|---|---|---|---|
| `ref-tab` | "[n]" followed by a tab | Error | Template | ✓ |
| `ref-order` | Numbered in the order first cited; no duplicates | Error | Guide | ✓ |
| `ref-used` | Every reference cited | Error | Guide checklist | ✓ |
| `ref-citation` | Citations "[1]", "[2, 3]", "[1-3, 10]" | only a hyphen in ranges; an en dash range isn't seen as a citation | Guide: "[1-3, 10]"; Cat Scan's help: "[n – n3]" | **≠** (help text and code) |
| `ref-format` | 9 pt, justified, 0 pt before, 3 pt after; hanging 0.52 cm (≤ 9 references, and 1 to 9 of more), 0.68 cm (10 onwards) | the first-line indent only | Guide Annex B Table 1; template | ✓, but the left indent (0.16 cm for 1 to 9 of more) and the line spacing (exactly 10.4 pt) are **not checked** |
| `ref-style-name` | The three reference styles by count | never checked (a switch that is never on); one name is wrong (`JACoW_References when ≤ 9`) | Template: `JACoW_Reference when <= 9 Refs` | **not checked**; **≠** name |
| `ref-url-font` | DOIs and URLs in Liberation Mono 8 pt | Error | Guide | **≠**: the text inside hyperlinks isn't read (python-docx 0.8.11 leaves it out), so a DOI linked as the guide asks is never checked; and a run's font is taken from its character style before its own formatting, the other way round from Word |
| `ref-doi-link` | DOIs hyperlinked, URLs not | — | Guide | **not checked**; on the branch, an error both ways (item 11) |
| `ref-empty` | A paper with no reference list | the References section disappears from the report | — | **bug** |

#### References (LaTeX)

Only `\bibitem` entries in a single `.tex` file are checked; papers with a `.bib` file are skipped,
and title, authors, layout and the rest of the paper aren't checked.

| ID | Check | Cat Scan | Source | Status |
|---|---|---|---|---|
| `ET_AL_NOT_WRAPPED` | *et al.* in italics | Issue | Guides | ✓ |
| `ET_AL_WITH_COMMA` | No comma before *et al.* | disabled | [Reference exports](reference-exports.md#the-reference-text): how many authors are listed is the citing author's choice | ✓ disabled; MUST stay off |
| `DOI_CONTAINS_SPACE`, `NO_DOI_PREFIX`, `DOI_IS_URL` | "doi:10..." with no space, not a doi.org URL | Issue | Guides | ✓ |
| `DOI_ENDS_IN_PERIOD`, `_PARENTHESIS`, `_NOT_FOUND` | The DOI resolves at doi.org | Issue | Guides: the DOI where one exists | ✓ |
| `VOLUME_ISSUE` | "vol. X, no. Y", not "Vol. X, Issue Y" | Issue | Guide Annex B | ✓ |
| `INCORRECT_STYLE_REFERENCE` | No APS-style "12, 345 (2019)" or "N. p. Web." | Issue | Guide: IEEE style | ✓ |

#### Title and authors against the conference's records (Word)

| ID | Check | Cat Scan | Source | Status |
|---|---|---|---|---|
| `title-match` | The title as in the conference's records | compared with refdb's copy, ignoring case and spaces | — | ✓ intent; **≠** general rule 6 (refdb, not Indico) |
| `authors-match` | The author list as in the records | compared name by name with refdb's copy; initials and surname as a looser match (warning) | — | as above; and it runs only if refdb's conference ID equals the Indico event ID, which it doesn't for papers checked from Indico |
| `authors-parse` | Which names in the author paragraphs are authors | only names with initials ("A. B. Name") | [Paper record](paper-record.md#authors-and-their-names): an author may show the first name in full | **≠**: "Tomasz Wierzbicki" isn't seen as an author |

### Rules the sources give that Cat Scan doesn't check

From the Word guide: fonts (Times, Times New Roman, Symbol); the line spacing of references
(exactly 10.4 pt) and the left indent of references 1 to 9 when there are 10 or more (0.16 cm);
list indents (0.33 cm left, 0.36 cm hanging; the guide's text says 0.3 cm); equations (at least
6 pt before and after, number flush right); footnotes in a text box, 8 pt; third-level headings in
Initial Caps; figure captions below figures and table captions above tables; a DOI on a single
line; reference titles in sentence case and ISO 4 journal abbreviations; the JACoW Word
template's current version. From the LaTeX guide: everything but the references.

Checked on the local branch since November 2026 (item 17 below): page numbers, Word footnotes,
fonts embedded, figures in line with the text, citations in the abstract, "Tab. n", uppercase
section headings, Title Case subsection headings, and a DOI linked to the DOI it shows.

### Cat Scan against itself

Defects that need no decision, to be fixed in Cat Scan. All are fixed on the local branch
`spec-fixes` of `catscan-checker` and `catscan-interface` (November 2026), with tests, and run on
the staging server; none is in Cat Scan's own repositories yet.

1. **Style names** that don't match the template: `JACoW_References when ≤ 9` (the reference
   check) and `JACoW_Third - Level Heading` (the heading check).
2. **Checks that don't count**: the reference style names (never checked), whether tables are cited
   (not part of the result), and the title, author and abstract style names (score only).
3. **A paper without references** loses the References section from its report instead of getting
   an error.
4. **Table captions**: Cat Scan's help says a period is allowed when the caption is longer than
   two lines; the code reports every period; the guide allows it for a sentence.
5. **Citation ranges** with an en dash aren't seen, although Cat Scan's help text shows one.
6. **Warnings shown as errors and the other way round**: values reported as "should be" are amber
   in the report but counted as errors in the score.
7. **refdb's conference ID and Indico's event ID** are compared as if they were the same (the
   upstream quirk noted in the staging README).
8. **The Word checker reads papers from `https://indico.jacow.org`**, fixed in its code, while the
   worker and finder take the Indico address from their settings.
9. **Stored reports are deleted after five minutes**, by the clean-up function, which removes every
   object older than that from the bucket, the reports linked from the Indico comments among them.
   As written, the function also compares a time with a time zone with one without, which Python
   refuses, so it may fail before deleting anything; what happens on the production bucket is to
   be confirmed.
10. **Authors who show their first name in full** are dropped from the author list Cat Scan reads
    from the paper (`authors-parse`); with the Indico comparison, the names Indico expects are
    kept.
11. **Hyperlinks are invisible** to the Word checker (`ref-url-font`), and run fonts are resolved in
    the wrong order. Fixed on the branch: hyperlinks are read; DOIs and URLs are checked for
    Liberation Mono 8 pt, DOIs for a link to `https://doi.org/` (an error when there is none or it
    goes elsewhere), and other URLs and text for having no link (an error since 2026-11-17: the
    guide says three times that only DOIs are linked; it was a warning before); a run's own
    formatting comes first.
12. **Captions of 40 to 80 characters** always got a warning, with internal text ("'X' checking
    against type 'Y'"), because their number of lines can't be read from the document. Fixed: either
    form is accepted, and the caption is checked against the one it follows.
13. **Every help link of the report** went to a page that no longer exists on jacow.org
    (`/Authors/<topic>`, `/Authors/CSEHelp`, `/Authors/FormattingCitations`). Fixed: they go to the
    Templates page (the style guides) and the authors' home page.
14. **The template's own styles** that Cat Scan doesn't know: the caption styles (`JACoW_Fig_Caption`,
    `JACoW_Table_Caption` and their Multi Line forms) and the other paragraph styles of the template
    get warnings, and third-level headings, once recognised, fail on alignment and bold (see
    `h-third`).

15. **False positives** against the style guide of February 2026, each reproduced on the
    template:
    - indents were compared exactly, so the guide's own inch values failed (a reference hanging
      indent of 0.2 in, "should be 0.52 cm"). Fixed: within 0.6 pt of the rule;
    - 0 pt before a heading or a table caption was an error, though the guide allows it at the
      top of a column (footnote 1 of Table 2), which Cat Scan can't see. Fixed: a warning;
    - one run decided a whole paragraph's font: the last with formatting of its own, so a title's
      "*" in 12 pt or a reference's final "." in Liberation Mono failed the paragraph. Fixed: the
      value most of the text has, without punctuation, footnote marks, superscripts and
      subscripts;
    - unit symbols failed Title Case ("Beam Size in mm"). Fixed: they keep their case;
    - an empty line between a table caption and its table was taken as the caption. Fixed;
    - "Figs. 1 and 2", "Figures 2–4", "Tables 1–3" (the guide's own forms) cited only the first
      number, or none. Fixed;
    - a caption for the parts of one figure ("Figure 4a and 4b:", MOI1T02) wasn't taken for the
      figure's caption, and the caption counted as a citation of its figure. Fixed;
    - a column gap of 5.3 mm, as the guide's text gives it, failed; the template has 5.08 mm.
      Fixed: 0.50 to 0.53 cm. The guide should give one value (and 170 − 2 × 82.5 is 5 mm).
16. **Defects**: "[1 0]" in the text (a matrix row) was taken for a citation and stopped the
    check; and the heading and paragraph checks ended at any paragraph reading "References",
    such as the template's subsection, leaving the rest of the paper unchecked. Fixed.
17. **New checks** from the guide, in the report's new section "Document" and in Headings,
    Tables and References: no page numbers; no Word footnotes; fonts embedded; figures in line
    with the text (to check: the guide's procedure rather than a rule); no citations in the
    abstract; "Table n", never "Tab. n"; section headings in uppercase; subsection headings in
    Title Case (to check: principal words vary); a DOI linked to the DOI it shows.

Run on the style guide's own `.docx`, the checks now reach the sections after its "References"
subsection and find the guide itself off in places: two section headings with 6 pt before, the
example DOIs (`…-PAPERID`) linked to shorter DOIs, and reference [8] linked to a file on an
editor's computer (`file:///C:\Users\…`). The template's reference [2] has the same short link.

### Measured on 300 IPAC'26 Word papers

Measured on 2026-11-18. The papers were downloaded with `catscan-latex/tools/fetch_papers.py --kind word`
and checked with `catscan-checker/packages/catscan/word/samples.py`, offline: without the Indico
and refdb comparisons. Of the 300 papers, 299 have both the author's first revision and the
editors' revision, 591 revisions in all. "Fixed" is the share of papers with the finding in the
author's revision that no longer have it after editing. Unlike the LaTeX measurement
([LaTeX paper checks](latex-checks.md)), it counts papers, not findings, because a formatting
finding's values change as the editors work on a paragraph.

| Check | Papers | Fixed | Result |
|---|---|---|---|
| Reference number not followed by a tab | 108 | 79% | fix |
| Body text indent | 108 | 63% | fix |
| Figure caption spacing | 97 | 75% | check |
| DOI without a link | 80 | 81% | fix |
| Subsection heading not in Title Case | 72 | 76% | check |
| Table caption not in Title Case | 62 | 73% | fix |
| URL or other text with a link | 61 / 49 | 75% / 65% | fix |
| URL / DOI not in Liberation Mono | 50 / 41 | 78% / 93% | fix |
| Figure / table not cited | 44 / 31 | 86% / 87% | fix |
| Title not in uppercase | 41 | 83% | fix |
| DOI or URL sharing formatting with the text before it | 39 | 97% | fix |
| Figure caption without a colon | 36 | 81% | fix |
| DOI linked to a different DOI | 30 | 73% | fix |
| References not cited / out of order | 25 / 20 | 80% / 85% | fix |
| Tables numbered out of order | 13 | 92% | fix |
| No JACoW styles | 16 | 69% | fix |
| Figures wrapped rather than in line | 31 | 45% | check |
| Fonts not embedded | 17 | 35% | fix |
| Formatted correctly in another style (references / figures) | 49 / 37 | 43% / 35% | check |
| Paragraphs in a non-JACoW style | 145 | 19% | check |

What the measurement shows:

- **Confirmed.** The reference, citation, caption and DOI checks find what the editors correct:
  they fix 73–97% of these findings.
- **Missed by the editors.** Editors don't add DOI links or fonts later, in the PDF (confirmed
  2026-11-18). So the DOI findings left in the editors' revisions are real errors: 83 DOIs without
  a link and 62 not in Liberation Mono. Another 25 links written as `doi:10.…`, which most browsers
  can't open, first appear in the editors' revisions. The DOI checks stay fixes.
- **Mostly left by the editors.** A paragraph in a non-JACoW style (19% fixed) and text formatted
  correctly in another style (35–43%) are warnings, and editors mostly leave them. "Fonts not
  embedded" (35%) may be done when the PDF is made. All three are open questions.
- **Defects found and fixed** (`catscan-checker` `4ef9573`):
  - one paper stopped the checker with an indent written as 202.00000000000003 twips; such values
    are now rounded;
  - in 63 papers, a missing indent was worded "None";
  - a caption whose bold was switched off explicitly was told "not bold … should be not bold".
- **Not checked.** Four revisions had tracked changes, which Cat Scan refuses. One file wasn't a
  .docx, and two LaTeX papers came with a .docx that was a cover letter or a list of sources.

### The report

Cat Scan's report was a set of tables of its checks, by section, with a score that has no pass
mark; the Indico comment only linked to it. On the branch, the checker also makes a **What to
fix** list (`word/fixes.py`): one plain sentence per finding, saying where it is, what is wrong and
what to do, as *fix* (an error) or *check* (a warning), with the section of the style guide. The
report page opens with it; the sections follow, folded, those with findings first; and the Indico
comment carries the list itself.

Each finding has a **message**, the same wherever the same problem is, and a **detail**, what it
is about (the URL, the start of a caption); the report and the Indico comment give a message once,
with every place it applies to. Messages are worded the same way throughout:

- a *fix* says what the paper currently has and what it should have: "The URL is currently in
  Times New Roman 9 pt; it should be in Liberation Mono 8 pt.";
- a *check* is softer, as Cat Scan isn't sure: what the paper seems to have, what the style guide
  asks for, and "Please check": "Seems to have no space before. The style guide asks for 9 pt
  before, except at the top of a column, where none is needed. Please check."

Each part of the report also shows the style guide's rules for it, in plain sentences written
from the guide of February 2026, with the formatting of each JACoW style.

Two IPAC'26 papers, as production Cat Scan and the branch report them:

| Paper | Production | Branch |
|---|---|---|
| TUI3T01 | 16 warnings, all on the template's caption style | 2 to fix: two DOIs linked elsewhere than doi.org (one to the text `doi:…`, which doesn't open, one to arxiv.org) |
| MOI1T02 | 44 warnings, 3 errors | 6 to fix: three web URLs in Times New Roman 9 pt, and the same URLs are hyperlinks (3 to check until links became errors). (The caption "Figure 4a and 4b:" was first reported as Figure 4 without a caption; one caption for the parts of a figure is that figure's caption.) |

Run on the Word style guide (the `.docx` in Cat Scan's repository), the fixed checker passes every
section except Tables and References, where the guide's annexes start their numbering again, and
the paragraph styles, where the guide has `Normal` paragraphs.

### Proposed checks

From the records, which Cat Scan doesn't use yet:

1. **Title and author list against Indico**: the contribution's title, and the author list as the
   paper record prints it (`as_printed`, in the order of the contribution), instead of refdb's
   copy (general rule 6). It works for every conference in Indico and needs no refdb.
   *Implemented on the local branches* (November 2026): the Indico JACoW plugin gives the title
   and the author list as its paper templates print them
   (`/event/<id>/contributions/<id>/paper-template/data`, no email addresses), and Cat Scan
   compares papers checked from Indico with it, in the report section "Title and Authors in
   Indico". Papers checked on the web page are still compared with refdb, when a conference is
   chosen.
2. **References to JACoW papers** (a DOI `10.18429/JACoW-...`): the first author is the paper's
   first author as published, and the conference, year and pages are those of the published
   paper; the number of authors before *et al.* isn't checked.
3. **DOIs in Word references** resolve, as the LaTeX checker already does.
4. **The paper in Indico**, from the metadata of the Word files the JACoW plugin generates (custom
   properties: `JACoW paper code`, `JACoW contribution`, `JACoW template`, `JACoW authors`).
   The file's metadata is a snapshot from when it was downloaded, so it only says which
   contribution and which templates the file came from; ORCID and ROR come from Indico as it
   is when the paper is checked. *Implemented on the local branches* (November 2026), for
   papers checked from Indico, in the report section "Paper in Indico":

   | ID | Check | Result | Needs |
   |---|---|---|---|
   | `indico-code` | The file was generated for the contribution it is uploaded to | fix; check when the paper's title is this contribution's (the paper may only have started from another one's file) | the file's metadata |
   | `indico-template` | The file comes from the templates the event serves now | check | the file's metadata |
   | `indico-orcid` | Each author has an ORCID iD in Indico | check: not required to publish, but it reaches DataCite and INSPIRE | Indico |
   | `indico-ror` | Each affiliation is linked to ROR (chosen from Indico's list, not typed in) | check, once per affiliation | Indico |

   A paper checked on the **web page** is compared too, when its file names a contribution on the
   Indico Cat Scan is configured for (never another address taken from a file): the title and
   authors, the template, ORCID and ROR, but not `indico-code`, as nothing was uploaded to a
   contribution. The report names the contribution it compared with, and Indico comes before
   refdb. Anyone who edits a file's metadata can so see a contribution's title, authors,
   affiliations and whether each author has an ORCID iD; all but the last are public in the
   timetable.

   A **LaTeX** paper uploaded to Indico gets the same four checks, from the `%%` header Indico
   writes before `\documentclass` (`Paper code`, `Contribution`, `Template`) and the plugin's paper
   data, in the comment Cat Scan leaves on the revision, under "Paper in Indico". All four are
   checks there, as the LaTeX checker doesn't read the title to tell a paper started from another
   contribution's file from one uploaded to the wrong contribution. The comment's links now go to
   the Cat Scan and Reference Search it is configured for, and to the Templates page instead of the
   removed Formatting Citations page. A LaTeX paper checked on the web page isn't compared. A paper with a
   `.bib` file, which was skipped, gets these checks too.

   The plugin's paper data gives, for this, whether each author has an ORCID iD (never the iD),
   the ROR IDs of the affiliations, and the templates the event serves. A file without the
   metadata gets the ORCID and ROR checks only. A paper generated from the current template
   gets one finding from the template itself until its sample references are replaced: the
   template's reference [2] links its example DOI to a shorter one (see item 17).

## External services and personal data

| Service | Used for | Note |
|---|---|---|
| refdb's MySQL database | The title and author comparison; the list of conferences; Cat Scan's queue tables | Replaced by Indico in proposed check 1; refdb is parked |
| Indico | Fetching paper revisions, posting the report comment; the paper data (title, authors as printed, affiliations with ROR IDs, whether each author has an ORCID iD, the event's templates) | No email addresses or ORCID iDs |
| doi.org | Whether DOIs resolve (LaTeX) | One request per DOI |
| Google Gemini | A summary of the issues found in a LaTeX paper's references, when there are more than three | Sends the list of issues (reference keys and fixed descriptions), not the paper's text; off in staging until the AI policy is decided (general rule 5) |
| DigitalOcean Spaces | The uploaded paper and the stored report | |
| Sentry | Error reports from the worker, finder and notifications | Configured to send personal data (`send_default_pii`) |
| Mixpanel | Usage tracking in the web page | Sends file names, scores and errors; off in staging |

## Open questions

- **A4 and US Letter pages.** Cat Scan accepts Word papers on A4 and US Letter pages, with
  margins for each, but the guides define only the JACoW page. Are A4 and Letter still accepted
  (and then written into the guides), or reported?
- **Errors and warnings.** Which checks are errors and which warnings is set in Cat Scan's code,
  check by check, and the score has no pass mark. Should a rule's severity be part of the rule
  set, and should a paper with errors be held back from editing?
- **LaTeX beyond the references.** The LaTeX checker checks only `\bibitem` entries; a paper with a
  `.bib` file gets the Paper in Indico checks only, and its comment says the references weren't
  checked (the web page takes no `.bib` file). Which checks should it get next: the title and authors against Indico,
  figure and table captions, BibLaTeX entries?
- **The rule set's format.** This inventory is its first draft. Is the rule set a file in this
  repository (YAML or JSON, versioned like the reference templates), from which Cat Scan, the
  template documentation and the guides' tables are generated?
- **Links on URLs.** Decided (2026-11-17): the rule is kept, as the Word guide states it three
  times ("its hyperlink should NOT be added", "Hyperlinks are permitted for DOIs only",
  "hyperlinks to non-DOI URLs are prohibited"), and Cat Scan reports a link on anything but a DOI
  as an error. The template and the guide still break it: the template's reference [1] links
  "JACoW.org/Authors/Templates" and its [2] links its DOI to a shorter one, so a paper generated
  from it has two errors until its sample references are replaced; the guide's [13], [14] and
  [25] link URLs and its [8] links a DOI to a file on an editor's computer (JACoW_Templates
  issues #15, #17, #18 and #21).
- **Checks the editors mostly leave.** In 300 IPAC'26 Word papers, editors fixed only 19% of
  the paragraphs in non-JACoW styles, 35–43% of the text formatted correctly in another style,
  and 35% of the papers with fonts not embedded. Should these warnings stay in the author's
  list? And is embedding fonts a check on the `.docx`, or on the PDF?
- **For the JUStG.** The Word guide's gap between the columns (5.3 mm, against 5.08 mm in the
  template and 5 mm in the LaTeX class); the minimum font size in figures (6 pt in the LaTeX
  guide, none in the Word guide).
- **Personal data.** Sentry is set to send personal data and Mixpanel tracks file names in
  production; both are for the planned policy on author data, with the AI policy for Gemini.

## Changes

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-11-18 | Measured on 300 IPAC'26 Word papers: what the editors fix, three defects fixed, DOI checks kept |
| 0.1 | 2026-11-17 | Papers checked on the web page compared with the contribution their file names |
| 0.1 | 2026-11-17 | The paper in Indico: the file's contribution and template, ORCID and ROR (proposed check 4) |
| 0.1 | 2026-11-17 | The wording of findings and of the style guide texts; one message for the same problem |
| 0.1 | 2026-11-17 | Checked against the style guide of February 2026: eight false positives and two defects fixed, nine checks added |
| 0.1 | 2026-11-17 | Links on anything but a DOI are errors, as the Word guide says |
| 0.1 | 2026-11-17 | The Paper in Indico checks for LaTeX papers uploaded to Indico; the LaTeX comment's links |
| 0.1 | 2026-11-17 | Hyperlinks in references, run fonts, captions of 40 to 80 characters, dead help links; the What to fix list and the report page; two IPAC'26 papers |
| 0.1 | 2026-11-16 | Title and authors against Indico, on the local branches; full first names in author lists |
| 0.1 | 2026-11-16 | The fixes on the local branch; four defects found by running the checker on the template and the style guide |
| 0.1 | 2026-11-16 | First draft: the inventory of Cat Scan's checks, their sources and the conflicts |
