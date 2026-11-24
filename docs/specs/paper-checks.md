# Paper checks

| | |
|---|---|
| Status | Draft |
| Version | 0.2 |
| Owner | Johan Olander |
| Implemented by | Cat Scan: `catscan-checker` (Word, and the worker for both), `catscan-latex` (LaTeX) and `catscan-interface` (the report page) |
| Builds on | The JACoW Word template and LaTeX class, the JACoW style guides for Word and LaTeX, [Reference exports](reference-exports.md), [Paper metadata record](paper-record.md) |
| Accepted | not yet |

## Summary

Cat Scan checks the papers authors submit to Indico against the JACoW templates and style guides,
and leaves its report on the paper's revision as a comment. Its rules are written into its code:
style names, font sizes, spacing, margins and the reference checks, each in the Python or Go file
that checks it, with no reference to where the rule comes from.

This specification is the one set of rules for papers, whatever they are written in. Each rule is
stated once, with its source, and with how it is checked in a Word paper and in a LaTeX paper:
in Word, mostly formatting set paragraph by paragraph; in LaTeX, where `jacow.cls` sets the
formatting, mostly whether the paper overrides the class, and what only a source shows (files,
labels, citation order). It records where Cat Scan, the templates and the guides disagree, what
the checks found on 300 Word and 300 LaTeX papers of IPAC'26, and the plan for what is still to
come: checks on the author's PDF and on whether a LaTeX upload compiles. It is the first draft of
the JACoW style rule set: the one versioned, machine-readable set of rules that the templates, the
guides, Cat Scan and the reference exports are to follow.

## Scope

This specification covers what Cat Scan checks in a paper's files (the `.docx`, or the `.tex`
with its `.bib` files and figures) and how it reports it. It doesn't cover how authors write
their papers (the style guides), how references are generated for citing JACoW papers
([Reference exports](reference-exports.md)), or how Cat Scan is deployed.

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
3. **One rule for both formats.** Where the guides state the same rule for Word and LaTeX, both
   checkers apply it the same way and word it the same way. Title Case is the first such rule: one
   definition ([Title Case](#title-case)), in `word/page.py` and in `catscan-latex`'s `source`.
4. **What a check must not report.** A choice the rules leave to the author is not an error: how
   many authors a reference lists before *et al.* (see [Reference
   exports](reference-exports.md#the-reference-text)) and, in general, anything the sources call
   optional.
5. **Errors and warnings.** Each check is a *fix* (an error: the paper must be corrected before
   publication) or a *check* (a warning: Cat Scan isn't sure, and the author or an editor should
   look). The report says which, what is wrong, and where in the paper.
6. **Measured before authors see it.** A new check is run on a past conference's papers first,
   comparing the author's revision with the editors' revision after editing: a finding the editors
   fixed is confirmed, one they left is likely noise. A check starts as a *check* and becomes a
   *fix* only when the measurement and the guide support it.
7. **No paper content to outside services** without a decision of the JACoW board (the planned
   policy on AI in paper processing). Cat Scan's LaTeX checker sends the issues it found in a
   paper's references to Google Gemini for a summary; until the policy is decided, it runs
   without (staging) and lists the issues instead.
8. **Names and titles from Indico.** The title and author list in the paper are compared with
   the contribution in Indico, the source of the paper record, not with a copy elsewhere.

### The sources

| Source | Version checked | Where |
|---|---|---|
| JACoW Word template (`JACoW_MSWord.dotx`) | As bundled in the Indico JACoW plugin (November 2026) | `indico_jacow/paper_templates/bundled/MSWord/` |
| JACoW LaTeX class (`jacow.cls`), with the biblatex style (`jacow.bbx`, `jacow.cbx`, `jacow.dbx`) | v3.00, 2026-02-02, as bundled in the Indico JACoW plugin | `indico_jacow/paper_templates/bundled/LaTeX/` |
| Style guide for JACoW conference papers (Word) | February 2026 | JACoW website ([Templates](https://www.jacow.org/Authors/Templates)); versioned in Git |
| JACoW LaTeX style guide | v2026-02-23 | JACoW website; `JACoW_Templates/LaTeX` |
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

#### What the LaTeX class sets

`jacow.cls` v3 sets page size, margins, columns, fonts, sizes, spacing and the look of headings,
captions and references; uppercase titles and section headings come from the class (`textcase`),
which leaves `\NoCaseChange`, `\thanks`, `\label`, `\ref`, `\ensuremath`, `\si`, `\SI`, `\qty` and
`\unit` as written. It supports pdfLaTeX, XeLaTeX and LuaLaTeX; the template's first line asks for
LuaLaTeX.

**Bibliographies.** The guide allows `thebibliography` (hand-formatted `\bibitem`s) or, preferred,
the class option `biblatex` with Biber and JACoW's own style. The style formats the entries, so a
`.bib` paper's references are only as good as their data. What matters for checks:

- titles are put in sentence case (`\MakeSentenceCase*`), so a capital that must stay (an
  acronym, a name) needs braces, `{LHC}`;
- the journal name is printed as given, so the abbreviation is the author's;
- of `doi` and `url`, only the first is printed (`\printfirst{doi,url}`), and `venue` is printed;
- a space before `\cite` is already handled (`cite.sty`, and `cite@adjust` in `jacow.cbx`);
- the template's `\ifboolexpr{bool{jacowbiblatex}}{…}{…}` is resolved by the class option.

**Submission.** The guide asks for "the PDF file and all source files (text, figures,
bibliographic references)". Production's Indico has three paper file types
([configuring the file types](https://ipac-docs.jacow.org/PaperEditing/EIC/config/#configuring-the-file-types)):
PDF and Source Files (`tex`, `doc`, `docx`, `odt`), both named `{code}`, and "Supporting files"
(any extension, several, named `{code}_*`), which take the `.bib` files and figures (mostly SVG,
PNG, PDF and JPG). So a figure uploaded as `MOPA001_fig1.png` must be used under that name in the
`.tex`. IPAC'26 also had a "BibTeX file only for LaTeX papers" type. Indico's download has a folder
per file type (`Source_files/MOPA001.tex`, `Supporting_files/MOPA001_fig1.png`), which the editors
flatten. Cat Scan flattens every `.zip` the same way, so that only a file's name counts: the
worker, the compile, and the web page, which unpacks a dropped `.zip` into its files. Staging has
production's file types since 2026-11-17.

### Findings and the report

Cat Scan's report was a set of tables of its checks, by section, with a score that has no pass
mark; the Indico comment on a Word paper only linked to it, and on a LaTeX paper listed the
`\bibitem` issues. On the local branches, both checkers make the same **findings**: `{severity,
section, where, detail, message}`, with severity *fix* or *check*. The Word checker makes them in
`word/fixes.py`; `catscan-latex` sends them in the same form (decision D1), so the worker and the
report treat both the same.

The report page opens with a verdict and the **What to fix** list; the parts follow, folded, each
with its findings counted and the style guide's rules for it in plain sentences, written from the
guides of February 2026; and the Indico comment carries the list itself.

**One structure** (decided 2026-11-24). The Word report, the LaTeX report, the Indico comments and
the rule tables below have the same groups and parts, in the same order, with the same names, so a
finding can be followed from any report to its rule and its code:

| Group | Parts | Word (summary keys) |
|---|---|---|
| Page and styles | Page and layout · Document · JACoW styles · Paragraph styles | Margins, Document, Styles, List |
| Title and authors | Title · Author list · Abstract · Title and authors in Indico · Paper in Indico | Title, Authors, Abstract, Abstract Submission, Indico |
| Text | Headings · Text | Headings, Paragraphs |
| Figures and tables | Figures · Tables | Figures, Tables |
| References | References | References |
| Files and compile (LaTeX) | Files, class and packages · Does it compile | — |

A finding's section is its part's name, in both checkers (the Word report's section titles, the
LaTeX checker's sections), so nothing maps one name to another. The list is kept in three places,
which must agree: `catscan-interface/src/reportParts.ts` (the reports), `PARTS` in
`catscan-checker/.../worker/word.py` (the Indico comment, findings to fix and to check by part)
and this table.

Every finding names its rule (`rule`, the ID in the tables below), and the reports show it small,
linked to its row here. `tools/rule_ids.py` compares the two: an ID the code names that isn't here is an
error, and the rules no code names are listed (set by the class or the template, folded into
another check, or not checked yet). A part a format doesn't have is left out of its report (Word has no
files or compile; LaTeX has no styles, as the class sets them).

When a LaTeX paper is scanned without some of the files its `.tex` uses, the upload page names
them before the scan (the `.bib` files, figures and other `.tex` files, figures also under the
paper code), and the report marks what couldn't be checked: Files when only the `.tex` came,
References when a `.bib` is missing, with a verdict that says so rather than "Nothing to fix"
(2026-11-19).

### The rules

Each rule with its ID, the report part it is in, its source and how it is checked in each
format, grouped as the reports are (see [Findings and the report](#findings-and-the-report)). Each
row has an anchor, `#rule-<ID>`, which the reports link to.

- **Word**: what `catscan-checker` checks on the local branch `spec-fixes` (November 2026), with
  a status: ✓ agrees with the sources; **≠** disagrees; **no source**: the sources don't say it;
  **not checked**. Where upstream differed, the cell says so (**≠** upstream); the fixes are
  listed under [Cat Scan against itself](#cat-scan-against-itself). Indents within 0.6 pt pass
  (item 15), and the font family is never compared.
- **LaTeX**: upstream `catscan-latex` (June 2025) checks only `\bibitem` entries in one `.tex`
  file. Everything else in the LaTeX column is on the local branch `latex-checks`
  (November 2026), with its result (*fix* or *check*) after the measurement. "Class" means the
  class sets it, and only an override can break it.

#### Page and styles

| ID | Part | Rule | Source | Word | LaTeX |
|---|---|---|---|---|---|
| <a id="rule-page-size"></a>`page-size` | Page and layout | The JACoW page | Guides: 595 × 792 pt | JACoW (210 × 279.5 mm), A4 (210 mm wide, any height) or US Letter (8.5 in wide, any height); **no source** for A4 and Letter | class; `\documentclass{jacow}` |
| <a id="rule-margins"></a>`margins` | Page and layout | 19, 19, 20, 20 mm | Guides | JACoW 19, 19, 20, 20 mm; A4 37, 19, 20, 20 mm; Letter 0.75, 0.75, 0.79, 1.02 in; ✓ for the JACoW page, **no source** for A4 and Letter | class; no `geometry`, `\newgeometry`, `\setlength` of `\textwidth`, `\columnsep`, `\oddsidemargin` and the like (fix); the `boxit` option off (fix) |
| <a id="rule-columns"></a>`columns` | Page and layout | Two columns | Template: 288 twips (0.508 cm); class: 5 mm | one column, or two 0.51 cm apart; ✓ | class |
| <a id="rule-fonts-spacing"></a>`fonts-spacing` | Page and layout | Fonts, sizes and spacing of the template | Guides | per style, below | class; no `\linespread`, `\baselinestretch` or `setspace` (fix); no font packages such as `times`, `mathptmx`, or `\setmainfont` (check); 5 or more negative `\vspace` (check: squeezing to fit the page limit) |
| <a id="rule-font-family"></a>`font-family` | Page and layout | Times or Times New Roman, and Symbol | Guide: Fonts, checklist | **not checked** | class; font packages (check) |
| <a id="rule-no-page-numbers"></a>`no-page-numbers` | Page and layout | No page numbers | Guides | page numbers in a header or footer (fix) | no `\pagestyle{plain}` (or `headings`, `fancy`) or `\pagenumbering` (check) |
| <a id="rule-file-type"></a>`file-type` | Document | A `.docx`, or a LaTeX paper | — | ✓ | see `file-main` |
| <a id="rule-tracking"></a>`tracking` | Document | No tracked changes | — | rejects the file (only insertions are detected); **no source**, reasonable | — |
| <a id="rule-no-footnotes"></a>`no-footnotes` | Document | No Word footnotes | Word template: the author list's notes are typed marks | Word footnotes in the document (fix) | class |
| <a id="rule-fonts-embedded"></a>`fonts-embedded` | Document | Fonts embedded | Word guide | report only: the PDF, which the proceedings office makes, embeds them | — |
| <a id="rule-styles-present"></a>`styles-present` | JACoW styles | The 14 JACoW styles are in the document | Template | error if one is missing; ✓ | class |
| <a id="rule-styles-only"></a>`styles-only` | Paragraph styles | Every paragraph uses a JACoW style or a caption style | Guide: "Standard JACoW styles" | warning per paragraph, `Normal` too; ✓, but the template's other paragraph styles (body text without indent, footnotes, table text, equations) are warned about too. On the branch: report only | class |

#### Title and authors

| ID | Part | Rule | Source | Word | LaTeX |
|---|---|---|---|---|---|
| <a id="rule-title-format"></a>`title-format` | Title | Title paragraph | Guide Table 2; template | centred, 14 pt, bold, 0 pt before, 3 pt after; ✓ | class |
| <a id="rule-title-case"></a>`title-case` | Title | Title in uppercase | Guides: uppercase, single letters may be lowercase (GeV, SwissFEL); mixed-case units and acronyms in `\NoCaseChange{…}` | more than 70% of letters uppercase; ✓; a unit in capitals (KEV, GHZ: fix; 2026-11-24) | class uppercases; a unit (keV, GHz, µs) outside `\NoCaseChange` in `\title` or `\section` (fix), a mixed-case word (check); `\NoCaseChange` around part of a word, `\NoCaseChange{m}W` (check) |
| <a id="rule-style-names"></a>`style-names` | Title | Title, author list and abstract heading in their JACoW style | Template | title, author list and abstract heading in their style; correct formatting in another style is a check | class |
| <a id="rule-author-format"></a>`author-format` | Author list | Author list paragraphs | Guide Table 2, Annex A | centred, 12 pt, 9 pt before, 12 pt after, not bold or italic; ✓ | class |
| <a id="rule-author-case"></a>`author-case` | Author list | Upper and lowercase | Guide | **not checked** | — |
| <a id="rule-authors-parse"></a>`authors-parse` | Author list | Which names in the author paragraphs are authors | Indico | names with initials ("A. B. Name"), and the names Indico expects even without them ("Tomasz Wierzbicki") | — |
| <a id="rule-abstract-present"></a>`abstract-present` | Abstract | An abstract | Template | a paragraph reading "Abstract"; no report at all without it | an `abstract` environment (fix); not when only the main `.tex` came and it `\input`s other files (2026-11-24; every one of 596 IPAC'26 revisions has one) |
| <a id="rule-abstract-format"></a>`abstract-format` | Abstract | Abstract heading | Guide Table 2 | 12 pt italic, 0 pt before, 3 pt after; ✓ | class |
| <a id="rule-abstract-alone"></a>`abstract-alone` | Abstract | No citations, references to figures or footnotes in the abstract | Guides | citations in the abstract (fix) | `\cite`, `\ref`, `\eqref`, `\footnote` in `abstract` (fix) |
| <a id="rule-title-match"></a>`title-match` | Title and authors in Indico | The title as in Indico | Indico | upstream: compared with refdb's copy, ignoring case and spaces (**≠** general rule 8); on the branch, with Indico | `\title`, notes and `\NoCaseChange` left out, compared as for Word (fix) |
| <a id="rule-authors-match"></a>`authors-match` | Title and authors in Indico | The author list as in Indico | Indico | upstream: name by name with refdb's copy, initials and surname as a looser match (warning), and only if refdb's conference ID equals the Indico event ID, which it doesn't for papers checked from Indico; on the branch, with Indico | the names in the `\author` commands, compared as for Word: an author missing or not in Indico (fix), a name matching only without some initials (check) |
| <a id="rule-authors-order"></a>`authors-order` | Title and authors in Indico | The authors in the style guide's order: the primary authors first, then the others in alphabetical order of their surnames | Indico | check, a row of "Paper in Indico" with the order expected (since 2026-11-24) | check, with the order expected |
| <a id="rule-indico-code"></a>`indico-code` | Paper in Indico | The file was generated for the contribution it is uploaded to | Indico | fix; check when the paper's title is this contribution's (the paper may only have started from another one's file) | as for Word |
| <a id="rule-indico-template"></a>`indico-template` | Paper in Indico | The file comes from the templates the event serves now ("The latest JACoW template must be used", Word guide) | Word guide; Indico | check | check |
| <a id="rule-indico-orcid"></a>`indico-orcid` | Paper in Indico | Each author has an ORCID iD in Indico | Indico | check: not required to publish, but it reaches DataCite and INSPIRE | check |
| <a id="rule-indico-ror"></a>`indico-ror` | Paper in Indico | Each affiliation is linked to ROR (chosen from Indico's list, not typed in) | Indico | check, once per affiliation | check |

*Implemented on the local branches* (November 2026). The Indico JACoW plugin gives the title and
the author list as its paper templates print them
(`/event/<id>/contributions/<id>/paper-template/data`, no email addresses), whether each author
has an ORCID iD (never the iD), the ROR IDs of the affiliations, and the templates the event
serves. A Word file says which contribution and templates it came from in its custom properties
(`JACoW paper code`, `JACoW contribution`, `JACoW template`, `JACoW authors`), a snapshot from when
it was downloaded; a LaTeX file in the `%%` header Indico writes before `\documentclass` (`Paper
code`, `Contribution`, `Template`). ORCID and ROR come from Indico as it is when the paper is
checked. A file without the metadata gets the ORCID and ROR checks only.

For LaTeX the checks against Indico are in one place, a LaTeX mode of Cat Scan's Word function
(`word/latex_paper.py`, since 2026-11-22): the worker asks it with the event and contribution the
revision was uploaded to (behind Cat Scan's internal token), the web page with the `.tex`. It
reads the title and the `\author` commands, so `indico-code` is a fix or a check as for Word, and
the worker's comment ends with "Title and authors as in Indico" when they are. The abstract isn't
compared: the title and the authors are what matter (they go into the DOI record). The
authors' order is one rule for both (`word/author_order.py`): Indico gives which authors are
primary and their surnames, and an author list grouped by affiliation, as the plugin prints such
lists (the primary authors' affiliations first, then the others alphabetically, each group in the
style guide's order), is accepted too, so the check needs no record of the file's layout. Only
the authors found in both the paper and Indico are compared; a missing or extra author is
reported on its own. A paper
checked on the **web page** is compared too when its file names a contribution on the Indico Cat
Scan is configured for (never another address taken from a file): the title and authors, the
template, ORCID and ROR, but not `indico-code`, as nothing was uploaded to a contribution. The
report names the contribution it compared with, and Indico comes before refdb. Anyone who edits a
file's metadata can so see a contribution's title, authors, affiliations and whether each author
has an ORCID iD; all but the last are public in the timetable. The same holds for a LaTeX paper
on the web page, compared with the contribution its `%%` header names; its report says which, or
why it wasn't compared (no contribution in the header, another Indico, no answer from Indico). A paper generated from the current Word template gets one finding from
the template itself until its sample references are replaced: the template's reference [2] links
its example DOI to a shorter one.

#### Text

| ID | Part | Rule | Source | Word | LaTeX |
|---|---|---|---|---|---|
| <a id="rule-h-section"></a>`h-section` | Headings | Section headings in uppercase | Guides: 12 pt bold uppercase, centred | centred, 12 pt bold, 9 pt before, 3 pt after; ✓; in uppercase (fix) | class uppercases |
| <a id="rule-h-subsection"></a>`h-subsection` | Headings | Subsection headings in Title Case | Guides | 12 pt italic, 6 pt before, 3 pt after; ✓; [Title Case](#title-case) (check) | [Title Case](#title-case) (check) |
| <a id="rule-h-third"></a>`h-third` | Headings | Third-level headings | Guide: 10 pt bold, run into the paragraph; template: justified, first line 0.33 cm | recognised under the template's style name `JACoW_Third-level Heading` and checked as a run-in heading (justified, first-line indent, bold not checked on the whole paragraph); upstream looked for `JACoW_Third - Level Heading` and missed them: **≠** upstream | class |
| <a id="rule-h-levels"></a>`h-levels` | Headings | No `\subsubsection` without a `\subsection` before it, no `\paragraph` without a `\subsubsection` | LaTeX guide | a third-level heading after a section heading with no subsection heading between (check; 2026-11-24) | check (the editors left most) |
| <a id="rule-h-order"></a>`h-order` | Headings | Conclusion before Acknowledgements, Appendix, References | LaTeX guide | — | the order of the `\section` titles (check) |
| <a id="rule-para-format"></a>`para-format` | Text | Body paragraphs | Guide; template (187 twips) | paragraphs of 50 characters or more: justified, 10 pt, 0 pt before and after, first line 9.35 pt (0.33 cm); ✓ | class |
| <a id="rule-links"></a>`links` | Text | Hyperlinks only in the references (and the author's email) | Guides | in the references (see `ref-doi-link`); in the body text, from the abstract to the references, but to email addresses (fix; 2026-11-24) | `\url`, `\href` in the body outside `\thanks` and the bibliography (fix); `\url` in a `\footnote` (check: a source belongs in the references) |
| <a id="rule-units"></a>`units` | Text | Units upright, plurals without an apostrophe | LaTeX guide | — | `$\mu$m`, `\mu` before a unit outside siunitx (fix: an italic µ); `LINAC's`, `1980's` (check); `~` used for `\sim`, `distance ~5 m`, outside math and siunitx (check) |
| <a id="rule-fig-mention"></a>`fig-mention` | Text | "Fig. n" in a sentence, "Figure n" at its start; "Table" never abbreviated; a space before the number, best a no-break space ("Fig.&nbsp;2"), so the two stay on one line | Guides; no-break space: JACoW editors | "Tab. n" (fix); "Figure n" mid-sentence and "Fig. n" at a sentence start (check; 2026-11-24); no space, "Fig.2", "Table4" (fix; 2026-11-24, 69 of 590 IPAC'26 revisions). A normal space is accepted: 574 of 590 use one | `Figure~\ref` mid-sentence, `Fig.` at a sentence start (check); `Tab.` (fix); `Fig.\ref`, `Fig.2` without space or `~` (fix; 32 of 596 IPAC'26 revisions) |
| <a id="rule-eq-mention"></a>`eq-mention` | Text | `Eq.~\eqref`, "Equation" at the start of a sentence; "[1, Fig. 2]", not "Fig. 2 of Ref. [1]" | LaTeX guide | — | `Eq.~\ref` without parentheses, `Eq.` at a sentence start, `of Ref.~\cite` (check) |

#### Figures and tables

| ID | Part | Rule | Source | Word | LaTeX |
|---|---|---|---|---|---|
| <a id="rule-fig-caption"></a>`fig-caption` | Figures | "Figure n:" with a colon | Word guide | error otherwise; ✓ | class |
| <a id="rule-fig-numbering"></a>`fig-numbering` | Figures | Numbered in order, each cited in the text | Guides | one caption per number, no gaps, each cited (error); ✓ | each float has a `\label` that is `\ref`'d, with its subfigures' labels (check); first references in order (check: 25% fixed) |
| <a id="rule-caption-place"></a>`caption-place` | Figures | Figure captions below, table captions above | Guides | tables: the paragraph just above a table is its caption and must start "Table n:" (fix), so a caption below is caught; figures **not checked** (captions are found by their text) | a figure's `\caption` above its `\includegraphics`, or a table's below its `tabular` (check) |
| <a id="rule-caption-styles"></a>`caption-styles` | Figures | Captions in a caption style | Template: `JACoW_Fig_Caption`, `JACoW_Table_Caption` and their Multi Line forms | Word's `Caption`, `Figure Caption`, `Table Caption`, and the template's `JACoW_Fig_Caption`, `JACoW_Table_Caption` and their Multi Line forms; upstream warned about the template's own: **≠** upstream | class |
| <a id="rule-fig-format"></a>`fig-format` | Figures | Caption 10 pt, 3 pt before, at least 3 pt after; one line centred, more justified | Word guide | 55 characters stand for "one line"; 40 to 80 characters always a warning; ✓ (the length is an approximation) | class |
| <a id="rule-fig-inline"></a>`fig-inline` | Figures | Figures "In Line with Text" | Word guide | a figure not "In Line with Text" (check) | — |
| <a id="rule-tbl-caption"></a>`tbl-caption` | Tables | "Table n:" | Word guide | error otherwise; ✓ | class |
| <a id="rule-tbl-titlecase"></a>`tbl-titlecase` | Tables | A table caption is a heading in Title Case without a period, **or** a sentence in sentence case with a period | Guides | strict title case (`titlecase` library), stricter than the guide; any period is an error: **≠**, a sentence caption is correct but reported. On the branch: [Title Case](#title-case) unless the caption ends with a period (fix) | the same rule (check) |
| <a id="rule-tbl-order"></a><a id="rule-tbl-used"></a>`tbl-order`, `tbl-used` | Tables | Tables numbered in order, each cited | Guides | order: fix; cited: fix (upstream listed `order_ok` twice, so `tbl-used` had no effect) | as figures |
| <a id="rule-tbl-format"></a>`tbl-format` | Tables | Caption 10 pt, at least 3 pt before, 3 pt after; centred up to 55 characters, justified above | Word guide Table 2 | as figures; ✓ | class |
| <a id="rule-tbl-lines"></a>`tbl-lines` | Tables | Vertical lines in tables "strongly discouraged" | LaTeX guide | — | `\|` in a `tabular` column specification (check) |

#### References

| ID | Part | Rule | Source | Word | LaTeX |
|---|---|---|---|---|---|
| <a id="rule-ref-order"></a>`ref-order` | References | Numbered in the order first cited; no duplicates | Guides | error; ✓ | `thebibliography`: `\bibitem` order is first-citation order (fix); `biblatex` numbers by itself |
| <a id="rule-ref-used"></a>`ref-used` | References | Every reference cited | Guide checklist | error; ✓ | each `\bibitem` cited (fix); `biblatex` prints only cited entries |
| <a id="rule-ref-one"></a>`ref-one` | References | One reference per number | LaTeX guide | — | two DOIs in one `\bibitem` (check) |
| <a id="rule-ref-width"></a>`ref-width` | References | The `{9}`/`{99}` argument fits the number of items | LaTeX guide | — | fewer digits than the item count needs (fix) |
| <a id="rule-ref-citation"></a>`ref-citation` | References | Citations "[1]", "[2, 3]", "[1-3, 10]", inside the sentence | Guides | ranges with a hyphen or an en dash ([1–3]) are citations (upstream: hyphen only, **≠**); a citation after the sentence's period **not checked** | `\cite` after the sentence's period (check); `\cite{a}\cite{b}` side by side (check). No check on a space before `\cite`, which the class handles |
| <a id="rule-ref-tab"></a>`ref-tab` | References | "[n]" followed by a tab | Template | error; ✓ | class |
| <a id="rule-ref-format"></a>`ref-format` | References | 9 pt, justified, 0 pt before, 3 pt after; hanging 0.52 cm (≤ 9 references, and 1 to 9 of more), 0.68 cm (10 onwards) | Word guide Annex B Table 1; template | the first-line indent only; ✓, but the left indent (0.16 cm for 1 to 9 of more) and the line spacing (exactly 10.4 pt) are **not checked** | class |
| <a id="rule-ref-style-name"></a>`ref-style-name` | References | The three reference styles by count | Template: `JACoW_Reference when <= 9 Refs` | the three styles by their place in the list (upstream: never on, and one name wrong, **≠**) | class |
| <a id="rule-ref-url-font"></a>`ref-url-font` | References | DOIs and URLs in Liberation Mono 8 pt | Word guide | error; **≠**: the text inside hyperlinks isn't read (python-docx 0.8.11 leaves it out), so a DOI linked as the guide asks is never checked; and a run's font is taken from its character style before its own formatting, the other way round from Word | class |
| <a id="rule-ref-doi-link"></a>`ref-doi-link` | References | DOIs hyperlinked to `https://doi.org/`, URLs and text not linked | Word guide, three times | a DOI not linked, or linked elsewhere than its `https://doi.org/` address, and a link on a URL or text (fix) | class |
| <a id="rule-ref-doi-form"></a>`ref-doi-form` | References | The DOI as the guide writes it, and resolving | Guides | DOIs linked; resolving is proposed | `\bibitem`: "doi:10..." with no space, not a doi.org URL (upstream); `\doi{10.…}` in messages; `.bib`: the bare DOI in the `doi` field (fix); the DOI resolves at doi.org (fix, upstream); invisible characters copied from a PDF (fix) |
| <a id="rule-ref-jacow-doi"></a>`ref-jacow-doi` | References | JACoW DOIs are `10.18429/JACoW-<CONF><YEAR>-<ID>`, and JACoW papers since 2015 have one | LaTeX guide | a reference naming JACoW, from 2015 on (or IPAC'14), without a DOI and not "to be published" (check; 2026-11-24); the DOI's form **not checked** (3 papers) | the pattern, case-insensitive, in `.bib` and `\bibitem` (fix); a JACoW paper without its DOI, from 2015 or IPAC'14 on and not "to be published" (fix) |
| <a id="rule-ref-etal"></a>`ref-etal` | References | *et al.* in italics; no literal "et al." in `author` | Guides | “et al.” not in italics in a reference (fix; 2026-11-24) | `\bibitem` (upstream); `.bib`: `and others` (fix). A comma before *et al.* is the author's choice ([Reference exports](reference-exports.md#the-reference-text)): MUST stay off |
| <a id="rule-ref-ieee"></a>`ref-ieee` | References | IEEE style: "vol. X, no. Y"; no APS-style "12, 345 (2019)" | Guide Annex B | — | `\bibitem` (upstream) |
| <a id="rule-ref-empty"></a>`ref-empty` | References | A reference list | — | a warning ("No reference list found") when no "[1]" followed by a tab is found; upstream dropped the References section from the report (**bug**) | no `\bibitem`, `\printbibliography`, `\bibliography{…}` or `thebibliography` (check), with the same exception (2026-11-24; every one of 596 IPAC'26 revisions has a list) |

**`biblatex` setup and entries** (LaTeX only). The checks run on the `.bib` files the `.tex` loads
(`\addbibresource{…}`), with the keys the paper cites; each finding names the entry key and field.
Biber can also validate `.bib` data against `jacow.dbx` without compiling
(`biber --tool --validate-datamodel`).

| ID | Check | Result | Note |
|---|---|---|---|
| <a id="rule-bib-option"></a>`bib-option` | The class option `biblatex` is set when `\addbibresource` or `\printbibliography` is used | fix | |
| <a id="rule-bib-classic"></a>`bib-classic` | Classic BibTeX (`\bibliography{…}` with `\bibliographystyle{…}`) isn't used | check | the guide offers `thebibliography` or `biblatex` |
| <a id="rule-bib-keys"></a>`bib-keys` | Each cited key is in a `.bib` file; no key defined twice with different entries | fix | a `.bib` uploaded twice, the exact name first |
| <a id="rule-bib-fields"></a>`bib-fields` | Required fields for the entry type are present, a date (`eventdate`, or a year in `venue`) | fix | from `jacow.dbx` and the guide's Appendix B |
| <a id="rule-bib-pages"></a>`bib-pages` | `pages` holds a page or range; an article number goes in `eid` | check | for paper codes and articles only (JACoW_Templates #14) |
| <a id="rule-bib-braces"></a>`bib-braces` | Capitals that must stay in a title are braced (`{LHC}`) | check | sentence case lowercases the rest; hyphenated words are left alone |
| <a id="rule-bib-journal"></a>`bib-journal` | The journal name is abbreviated (ISO 4) | check | a short list of the journals accelerator papers cite most, NIM A/B and `J. Phys.: Conf. Ser.` among them |

**Not planned:** checking that an entry's data is *correct* (title, authors, year against Crossref
or refdb). It needs an external lookup per entry and refdb is parked.

#### Files and compile (LaTeX)

| ID | Part | Rule | Source | Word | LaTeX |
|---|---|---|---|---|---|
| <a id="rule-file-main"></a>`file-main` | Files, class and packages | One `.tex` with `\documentclass` | — | — | no uploaded `.tex` has a `\documentclass` (fix); a Typst paper is named as such (check) |
| <a id="rule-class-jacow"></a>`class-jacow` | Files, class and packages | The JACoW class, not another or a copy | Guides | — | another class, or the paper's own (fix); a copy of `jacow.cls` uploaded with the paper (check) |
| <a id="rule-files-uploaded"></a>`files-uploaded` | Files, class and packages | Every file the source uses is uploaded | LaTeX guide: "all source files" | — | every `\input`, `\include`, `\includegraphics`, `\addbibresource` file is in the upload (fix), without absolute paths; a different case works on Windows and macOS but not on Linux (check); a file uploaded under the paper code (`MOYD2_f1.png` for `Fig1`) is named as such |
| <a id="rule-fig-files"></a>`fig-files` | Files, class and packages | Figure files uploaded | LaTeX guide | — | see `files-uploaded` |
| <a id="rule-packages"></a>`packages` | Files, class and packages | Packages exist in TeX Live or are uploaded | — | — | from TeX Live's package index (`tools/texlive_packages.py`); no `--shell-escape` packages; `jacow.cls` not replaced by an old copy (fix) |
| <a id="rule-file-encoding"></a>`file-encoding` | Files, class and packages | Text files in UTF-8 | — | — | a `.tex` or `.bib` that isn't UTF-8 (fix; the worker, which reads the files) |
| <a id="rule-compile-runs"></a>`compile-runs` | Does it compile | The paper compiles | — | — | LaTeX stopped (fix: no PDF); the compile took too long (check); see [Does it compile](#does-it-compile) |
| <a id="rule-compile-errors"></a>`compile-errors` | Does it compile | No LaTeX errors | — | — | the first error with its file and line, and how many more (fix) |
| <a id="rule-compile-characters"></a>`compile-characters` | Does it compile | No characters the font lacks | — | — | the characters and their lines, with the engine (fix) |
| <a id="rule-compile-biber"></a>`compile-biber` | Does it compile | Biber reads the bibliography | — | — | a Biber error (fix); a `.bib` loaded from the web (check) |

The file checks (`files-uploaded`, `packages`) are layer 0 of [Does it compile](#does-it-compile).
A `.tex` checked alone on the web page gets no file checks, as its figures can't be there.

#### Title Case

One rule for subsection headings and table captions, in Word and LaTeX (decided 2026-11-18):

- small words are lowercase, except first, last and after a colon: a, an, and, as, at, but, by,
  en, for, if, in, of, on, or, the, to, v, via, vs;
- either case passes for longer prepositions and conjunctions the editors write in lowercase:
  with, into, onto, from, per, than, upon, nor, all, during, between, under, over, up, about,
  after, before, among, along, through, without, within, across, against, below, above, versus;
- acronyms (a capital after the first letter), units and numbers keep their case; numbers and
  math count as words;
- after a hyphen either case passes.

### Rules the sources give that Cat Scan doesn't check

From the Word guide: fonts (Times, Times New Roman, Symbol); the line spacing of references
(exactly 10.4 pt) and the left indent of references 1 to 9 when there are 10 or more (0.16 cm);
list indents (0.33 cm left, 0.36 cm hanging; the guide's text says 0.3 cm); equations (at least
6 pt before and after, number flush right); footnotes in a text box, 8 pt; third-level headings in
Initial Caps; figure captions below figures and table captions above tables; a DOI on a single
line; reference titles in sentence case and ISO 4 journal abbreviations.

From the LaTeX guide: the page size option (no effect, says the guide), `\,` against siunitx
(both allowed), `mhchem`, dashes in running text, acronyms defined at first use, sentences
starting with a number, booktabs rules; deprecated `\SI` (the editors write it themselves);
footnotes (allowed in LaTeX, at the bottom of the column). Fonts of 6 pt and fonts embedded in
figures need the PDF.

### Measurements

Both checkers were run on IPAC'26 papers downloaded from Indico with
`catscan-latex/tools/fetch_papers.py` (`--kind latex` or `--kind word`): for each paper the
author's first revision and the latest revision with other files, usually the editors' after
editing. The papers stay local, outside any repository. LaTeX papers are checked with
`samples_test.go`, Word papers with `word/samples.py`, offline (without the Indico and refdb
comparisons), both into the same CSV form.

"Fixed" is the share that is gone after editing. The LaTeX table counts findings; the Word table
counts papers, because a Word formatting finding's values change as the editors work on a
paragraph, so the same finding can't be matched across revisions.

#### LaTeX: 11 papers (2026-11-17)

11 papers, 20 revisions, 7 papers with both revisions.

- *Confirmed by the editors' edits:* `doi: 10.…` with a space (28 in one paper), figures named
  `Fig1` but uploaded as `MOYD2_f1.png` (now reported as such), a `\cite` in the abstract,
  "et al." typed into `author`, a JACoW DOI for a conference before DOIs (DIPAC2011), a DOI
  with soft hyphens copied from a PDF, \bibitem "et al." upright.
- *Confirmed in the edited PDF but missed by the editors:* a title capital lost to sentence case
  ("snakes for rhic").
- *Removed as noise:* a `url` next to the `doi` (the style prints the DOI only), deprecated `\SI`,
  hyphenated title-case words in `.bib` titles (sentence case lowercases them correctly).
- *Fixed false alarms:* the template's `\ifboolexpr{bool{jacowbiblatex}}{…}{…}` (used by 9 of
  11 revisions) is resolved by the class option; `\jobname`; a `.bib` uploaded twice under two
  names; a year in `venue` counts as the date; JACoW DOIs in capitals resolve; a Typst paper is
  named as such.
- *Kept by the editors:* `$\mu$A` (italic µ) and `{9}` with 10 or 11 references stayed in the
  edited revisions. Decided 2026-11-18: both stay fixes, as the guide is explicit about them.
- *A crash:* more than three \bibitem issues without a Gemini key stopped the LaTeX service
  (`log.Fatal`); it now reports the full text.

#### LaTeX: 300 papers (2026-11-18)

296 with an edited revision.

| Check | Papers | Fixed | Result |
|---|---|---|---|
| A file the source uses not uploaded | 72 | 88% | fix |
| `.bib` title capitals lost to sentence case | 85 | 54% | check |
| Journal name not abbreviated | 78 | 73% | check |
| Italic µ in a unit | 50 | 66% | fix |
| DOI field with an address or `doi:` | 42 | 93% | fix |
| `\bibitem`s not in the order of first citation | 38 | 76% | fix |
| Subsection not in Title Case | 111 | 98% | check |
| Table caption not in Title Case | 49 | 73% | check |
| "Figure" mid-sentence / "Fig." at a sentence start | 45 / 42 | 77% / 69% | check |
| Figure / table not referred to | 41 / 20 | 66% / 72% | check |
| Eq. without parentheses | 30 | 60% | check |
| "Tab." | 15 | 80% | fix |
| Vertical lines in tables | 15 | 87% | check |
| Table caption below the table | 13 | 88% | check |
| Figures first referred to out of order | 12 | 25% | check |
| \cite after the period | 11 | 55% | check |
| Several \cite side by side | 8 | 100% | check |
| geometry / many negative \vspace | 2 / 6 | 100% / 83% | fix / check |

Changed by the measurement: no check on a space before `\cite` (152 papers; the class already
keeps the number from starting a line); heading levels a check, not a fix (the editors left
most); a file name differing only in case a check; the [Title Case](#title-case) rule as it now
stands. Missed by the editors and real: capitals lost to sentence case, unabbreviated journals,
DOIs that don't resolve, different entries under the same key, `~` for "approximately".

#### Word: 300 papers (2026-11-18)

299 with an edited revision, 591 revisions in all.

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
| Fonts not embedded | 17 | 35% | report only |
| Formatted correctly in another style (references / figures) | 49 / 37 | 43% / 35% | report only |
| Paragraphs in a non-JACoW style | 145 | 19% | report only |

- **Confirmed.** The reference, citation, caption and DOI checks find what the editors correct:
  they fix 73–97% of these findings.
- **Missed by the editors.** Editors don't add DOI links or fonts later, in the PDF (confirmed
  2026-11-18). So the DOI findings left in the editors' revisions are real errors: 83 DOIs without
  a link and 62 not in Liberation Mono. Another 25 links written as `doi:10.…`, which most browsers
  can't open, first appear in the editors' revisions. The DOI checks stay fixes.
- **Mostly left by the editors.** The last three rows are report only since 2026-11-19
  (`catscan-checker` `303f107`): the checks in the authors' lists of the 591 revisions drop from
  2 366 to 868, and the authors' revisions with any check from 237 to 179.
- **Defects found and fixed** (`catscan-checker` `4ef9573`):
  - one paper stopped the checker with an indent written as 202.00000000000003 twips; such values
    are now rounded;
  - in 63 papers, a missing indent was worded "None";
  - a caption whose bold was switched off explicitly was told "not bold … should be not bold".
- **Not checked.** Four revisions had tracked changes, which Cat Scan refuses. One file wasn't a
  .docx, and two LaTeX papers came with a .docx that was a cover letter or a list of sources.

#### Word: the checks LaTeX has (2026-11-24)

The checks LaTeX makes and Word didn't, tried on the same IPAC'26 Word papers (285 with an
author's and an editors' revision), with "fixed" as above:

| Check | Rule | Papers | Fixed | Result |
|---|---|---|---|---|
| "et al." not in italics in a reference | `ref-etal` | 126 | 73% | fix |
| "Figure n" mid-sentence | `fig-mention` | 83 | 63% | check |
| "Fig. n" at a sentence start | `fig-mention` | 51 | 52% | check |
| A JACoW paper without a DOI | `ref-jacow-doi` | 11 | 90% | check |
| A unit in capitals in the title (GEV) | `title-case` | 8 | 62% | fix |
| A heading level skipped | `h-levels` | 5 | 60% | check |
| A link in the body text | `links` | 4 | 75% | fix |
| A citation after the sentence's period | `ref-citation` | 13 | 23% | not checked |
| "Eq. n" without parentheses / "Equation (n)" mid-sentence | `eq-mention` | 7 / 5 | 28% / 0% | not checked |
| An apostrophe plural (LINAC's, 1980's) | `units` | 60 | 1% | not checked |
| A figure caption above its figure | `caption-place` | 3 | 33% | not checked |
| A JACoW DOI not in the JACoW form | `ref-jacow-doi` | 3 | 33% | not checked |

- **Built** (2026-11-24): the first seven. Run as built on the same papers, they flag 128 papers
  for `ref-etal` (72% fixed), 128 for `fig-mention` (56%), 11 for `ref-jacow-doi` (90%), 8 for the
  unit in the title (62%), 6 for links (83%; among them an ORCID link and a funder's required
  notice with its URL) and 1 for a skipped level.
- **Not built**: the editors leave most citations after the period and the "Eq." forms, and the
  apostrophe pattern finds possessives ("CERN's", "PSI's", which are right) far more than plurals;
  the rest are too rare to judge. The LaTeX apostrophe check is likely as noisy: to be measured.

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
    Templates page (the style guides) and the authors' home page; so do the LaTeX comment's links,
    which also go to the Cat Scan and Reference Search the worker is configured for.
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
18. **The LaTeX worker and service**: a `.bib` paper skipped the reference check without saying
    so (now it says so, and since phase A checks the `.bib`); the Gemini summary stopped the
    service without a key (now it reports the issues); the comment carries the findings only.
19. **Found measuring 300 Word papers**: a fractional indent stopped the checker; a missing indent
    was worded "None"; an explicit "not bold" was reported against "not bold". Fixed.

Run on the style guide's own `.docx`, the checks now reach the sections after its "References"
subsection and find the guide itself off in places: two section headings with 6 pt before, the
example DOIs (`…-PAPERID`) linked to shorter DOIs, and reference [8] linked to a file on an
editor's computer (`file:///C:\Users\…`). The template's reference [2] has the same short link.

### The guides themselves

For the JACoW_Templates issues and the JUStG:

- **Word guide.** Its gap between the columns (5.3 mm, against 5.08 mm in the template and 5 mm in
  the LaTeX class); its own links on URLs ([13], [14], [25]) and a DOI linked to a file on an
  editor's computer ([8]); the template's reference [1] links "JACoW.org/Authors/Templates" and its
  [2] links its DOI to a shorter one (JACoW_Templates issues #15, #17, #18 and #21). Its
  example references [5] and [25] write "et al." upright, though the guides set it in italics
  (`ref-etal`; found by Cat Scan's check on the guide's own `.docx`, 2026-11-24).
- **LaTeX guide.** "Equations with number must not be referenced" contradicts the sentence before
  it; probably "must be referenced". Not checked until it is settled. Appendix B's examples: page
  ranges with a hyphen where the guide asks for an en dash; `Aug.-Sep`, `Aug 2024` (no period),
  `May. 1998` (period), `Beijing, China Dec.` (no comma); [12] "Optics Express", which Appendix C
  abbreviates as "Opt. Express". Appendix C has entries that aren't ISO 4: `App. Phys. Lett.`
  (`Appl. Phys. Lett.`), `Phys. Plasma` (`Phys. Plasmas`), `Opt. Communic.` (`Opt. Commun.`), and
  stray punctuation in `Comp. Sci. Rev..` and `Quantum Opt,`; Cat Scan follows ISO 4 there, and
  the guide where they agree. Reference [9] links to `jacow.org/Authors/LaTeX`, not the Templates
  page.
- **Both.** The minimum font size in figures: 6 pt in the LaTeX guide, none in the Word guide.

### Still to come

#### Proposed checks

1. **References to JACoW papers** (a DOI `10.18429/JACoW-...`): the first author is the paper's
   first author as published, and the conference, year and pages are those of the published
   paper; the number of authors before *et al.* isn't checked.
2. **DOIs in Word references** resolve, as the LaTeX checker already does, and JACoW DOIs have
   the JACoW form (`ref-jacow-doi`).
3. **Title and authors against Indico for LaTeX**, from `\title` with the markup removed and the
   `\author` block Indico writes in a generated paper (others: best effort, as a check).

#### The author's PDF

Every paper in Indico comes with the author's PDF, which already shows the result of compiling.
A small set of checks on it covers what the source can't, for Word and LaTeX alike: page size,
text within the margins, fonts embedded and no Type 3 (bitmap) fonts, fonts of at least 6 pt in
figures, the page limit, and the title on the first page. They are cheap (a PDF library, no TeX).
The fonts-embedded finding of the Word checker belongs here. On hold (D3).

#### Does it compile

Compiling every LaTeX revision is the obvious check and the costly one. The plan is layers: each
runs only when the one before passed, and most problems are caught in the first, which costs
milliseconds.

| Layer | What | Catches | Cost |
|---|---|---|---|
| 0. Lint | Read the source: the file checks of [Files and compile](#files-and-compile-latex); figure formats the engine reads (no `.eps` with pdfLaTeX); the text is UTF-8 (checked by the worker, which reads the files) | The most common reasons an upload doesn't compile at the editor: a missing figure or `.bib`, a typo in a file name, a package that only exists on the author's machine | milliseconds, in the checker |
| 1. The author's PDF | Is there one, does its first page carry the title, page count, page size, fonts; the PDF's producer tells which engine made it | Wrong PDF uploaded, layout problems | under a second, no TeX |
| 2. Compile | In a sandbox: one engine run with `-interaction=nonstopmode -draftmode` (no PDF written, every error counted), Biber only when the paper uses `biblatex`, restricted shell escape (EPS figures), no network, time and memory limits | Errors only a compile shows: undefined commands, package clashes, a `.bib` that Biber can't read, characters the font lacks, damaged figures | 7 to 10 s per paper in the pilot, 43 s at most |

**Keeping layer 2 lean:**

- **Not on every upload.** Compile only papers that passed layers 0 and 1, only the latest
  revision, and only once per set of files (a hash of all the files: a re-upload of the same files
  isn't compiled again).
- **Or on request.** Alternatively a custom action for the editor in OpenReferee ("Check
  compile"), so only papers an editor is about to work on are compiled.
- **One pass.** A single run in draft mode finds fatal errors; undefined references are warnings
  that don't need the second run and the PDF.
- **One small image.** TeX Live with the packages JACoW papers actually use (from a count of
  `\usepackage` over a past conference's papers) rather than the full distribution (about 5 GB);
  layer 0 has already reported anything outside it.
- **Self-hosted.** It runs as a container next to `catscan-latex`, with one or two compiles at a
  time, not as a DigitalOcean Function (which can't hold TeX Live).
- **Estimate.** A conference with 1 500 papers, a third in LaTeX and three revisions each is about
  1 500 compiles. At 20 s each that is around 8 hours of one CPU, spread over the weeks of
  submission: small next to the editors' own compiles. The cost is in the image size and in
  running untrusted input safely, not in CPU.

**Not recommended:** Tectonic (a single binary that fetches packages on demand) is lean, but it
is based on XeTeX: a paper that compiles there may not with pdfLaTeX or LuaLaTeX, and the other
way round. Overleaf has no API for this.

**The pilot (D4), 2026-11-19.** Every revision of the 300 IPAC'26 LaTeX papers (596 revisions),
compiled with `catscan-latex/tools/compile_samples.py` on staging:

- **Setup.**
  - **TeX:** TeX Live 2026 medium with the packages the papers load (a 3.7 GB image).
  - **Class:** fetched from the `JACoW_Templates` repository, since `jacow` isn't in TeX Live.
    It is v3.01, the commit the Indico plugin bundles.
  - **Engine:** the one the paper's magic comment names, LuaLaTeX by default.
  - **Limits:** no network, 2 GB of memory, one CPU and 120 s.
  - **Shell escape:** restricted only, enough to convert EPS figures.
  - **Files:** all of the revision's files from Indico, figures included.
- **Editors' `.bib` from the web.** Some editors' revisions load `jacow-events.bib` from GitHub.
  Without a network, the compile uses a local copy.
- **No `-halt-on-error`.** In non-stop mode, LaTeX reports an error and carries on to the end.
  Only 9 of the 140 revisions with errors stopped. The rest would still give a PDF, possibly with
  something missing. A check should count those that stop as failures and report the other
  errors as findings.
- **Time:** median 7.2 s for an author's revision and 10.4 s for an editor's, 43 s at most, no
  timeouts. The whole set took 22 minutes with four compiles at a time.

| Revisions | Compiled without errors | With errors | Stopped |
|---|---|---|---|
| Authors' first | 227 of 343 | 116 | 7 |
| Editors' | 229 of 253 | 24 | 2 |

- **The authors' errors:**
  - **Files (40):** files that weren't uploaded or are named differently, often figures in a
    folder (`figures/…`). The lint and the upload page find these.
  - **Characters the font lacks:** 17.
  - **LaTeX errors:** 7 undefined commands, 6 option clashes and a few misplaced `&` and missing
    `$`.
  - **Bibliography:** 8 biblatex errors.
  - **Damaged PDF figures (2):** LuaLaTeX can't read them, while pdfLaTeX repairs them with a
    warning.
  - **`minted` (1):** it needs shell escape, which the compile doesn't allow.
- **The editors' errors (the control).** 22 of the 24 are in the paper or its upload in Indico,
  not in the pilot:
  - **Characters the font lacks (11; 13 revisions have them, 2 with other errors too).**
    Examples are 𝜎, 𝛥, ⟨, ✓, a narrow space (U+202F) and a combining overbar. The class sets
    `\tracinglostchars=3`, which makes them errors, and LaTeX leaves the character out. Most of
    them aren't typed in: a Greek letter in an upright font (`$Z_0=120\mathrm{\pi}$`,
    `{\rm \sigma_z}`) prints with pdfLaTeX but asks LuaLaTeX's text font (TeX Gyre Termes) for a
    math letter it doesn't have. Checked against the PDF in each editors' revision: the 5 the
    editors compiled with LuaTeX lack the characters (MOP1098's ⟨ is in its `.tex` twice and in
    its PDF never; TUP7720's 14 narrow spaces are all gone); the 8 they compiled with pdfTeX
    don't. The finding names the engine and this cause.
  - **Figures missing from the revision in Indico (5).** The editors must have had them locally.
  - **A file named differently (1).** The `.tex` uses `THP4307_13MHz_Circuit_Diagram_V2.jpg`, but
    the uploaded file has spaces instead of underscores.
  - **Package clashes (3):** newtxmath and `\arrowvert`, amssymb and `\eth`, algorithm2e and
    `\algorithm`.
  - **`\DeclareUnicodeCharacter` under LuaLaTeX (1).** It only exists in pdfLaTeX, which the paper
    doesn't name.
  - **A damaged PDF figure (1).** It is the same file as in the author's revision.
  - **The pilot (2):** Greek fonts missing from the image, and a `.tikz` file the download
    missed. Both are closed: TUV2601 and MOO1T01 compile.
- **Which engine made the PDFs.** The producer of the PDF in each revision:

  | PDFs | pdfTeX | LuaTeX | Other |
  |---|---|---|---|
  | Authors' | 279 | 56 | 5 |
  | Editors' | 60 | 190 | 3 |

  215 authors' sources ask for LuaLaTeX in their magic comment, but their PDF comes from pdfTeX:
  most likely Overleaf, which ignores the comment and compiles with pdfLaTeX unless told
  otherwise. The editors mostly follow the comment. So the authors mostly don't see what LuaLaTeX
  does to their paper, and the editors do.
- **What the editors did with the authors' errors.** Leaving out the missing files, which the lint
  finds, these are the errors only a compile shows, in papers with an editor's revision:

  | Error in the author's first revision | Fixed by the editors | Left |
  |---|---|---|
  | biblatex errors | 6 of 7 | 1 |
  | Misplaced `&`, missing `$`, not allowed in LR mode | 5 of 5 | 0 |
  | Option clashes | 4 of 5 | 1 |
  | Font errors | 3 of 4 | 1 |
  | Undefined commands | 3 of 5 | 2 |
  | Characters the font lacks | 5 of 10 | 5 |
  | A damaged PDF figure | 0 of 1 | 1 |

  The editors fix most of them by hand, and each takes a compile, the log and the line. About one
  LaTeX paper in ten has such an error. Characters the font lacks are the exception: the editors
  leave half of them, so they may reach the proceedings.

**The plan for phase D (proposed 2026-11-19; on staging since 2026-11-19).** Turn the compile on as
a report, not a gate:

1. **When.** Only after the lint has found no missing files. With missing files, the report lists
   those and says the paper wasn't compiled. A set of files already compiled isn't compiled again
   (a hash of the files; not built yet).
   - **Revisions from Indico: always.** The worker compiles the new revision in the same job as
     the other checks, and the compile's findings go into the one report comment. Nobody waits
     for this report, so the compile's 10 to 40 s don't matter.
   - **The web page: on demand, in two steps.** The report shows the other checks as soon as they
     are done. Below the things to fix and to check comes a "Does it compile" part with a button,
     "Compile the paper", enabled only when every file the `.tex` uses was chosen, figures
     included. It runs the quick compile (draft mode, a few seconds), and its findings are shown in
     that part, not counted in the summary at the top. When LaTeX got to the end, the result offers
     "Compile the PDF": the paper is compiled in full, as the editors would (LaTeX, Biber, LaTeX
     twice, so that references and cross-references are resolved; 10 to 20 s), and the button
     becomes "Download the PDF". The page says the PDF was made by Cat Scan and isn't the editors'
     version. Cat Scan keeps it for half an hour under an address no one can guess, then deletes
     it, like the uploads.
2. **How.** As in the pilot: the class from `JACoW_Templates` at the commit the Indico plugin
   bundles, the engine from the magic comment (LuaLaTeX by default), one run in draft mode
   without `-halt-on-error`, Biber when the paper uses `biblatex`, the local `jacow-events.bib`
   for the web copy. No network, restricted shell escape, 2 GB, one CPU, 120 s.
3. **What it reports.**
   - **The compile stopped:** a fix, with the error, its file and its line, and that no PDF
     could be made.
   - **Errors it recovered from:** a fix for the first error, with its file and line ("Line 74:
     Undefined control sequence"), and how many more errors there are. The PDF may differ from
     what the author intended.
   - **Characters the font lacks:** a finding of its own, listing the characters and their lines.
   - **Our side:** the report says the paper "didn't compile with Cat Scan". It doesn't say the
     paper is broken, since a missing package or a wrong engine can be ours.
4. **Not a gate.** A paper with compile errors isn't held back from editing. Whether it should
   be is decided after a conference's measurement (see [Open questions](#open-questions)).
5. **Where.** A container of its own (`catscan-latex`'s `compile/`, a TeX Live image of 4 GB with
   the class, `jacow-events.bib` and the Greek fonts), one compile at a time. It has no network
   at all, a read-only file system but for its own folder, no capabilities and no secrets. It takes
   the papers from a folder it shares with Cat Scan, which hands them over one by one: LuaTeX's
   Lua can read any file in the container, so no other paper may be there. For a conference of
   1 500 papers that is a few CPU-hours.
6. **Figures.** Unlike the lint (D2: figures by name only), the compile needs the figures
   themselves. For Indico, the worker downloads all of a revision's files. On the web page, the
   figures the author chose are uploaded only when they press the button. A `.zip` is flattened
   (see [What the LaTeX class sets](#what-the-latex-class-sets)), and the author's PDF of the paper
   isn't compiled with it.

**The staging run (2026-11-20).** All 596 revisions of the pilot went through the worker's LaTeX
comment on staging as an Indico push would (the lint, the missing-files skip, the compile through
Cat Scan's gateway), with the files from the pilot instead of Indico's and without the checks
against Indico.

| Revisions | Compiled, no errors | Errors | Stopped | Not compiled: files missing |
|---|---|---|---|---|
| Authors' (343) | 227 | 34 | 5 | 77 |
| Editors' (253) | 231 | 14 | 1 | 7 |

- **Time.** The quick compile took 3.9 s (median), 41 s at most; the whole comment about the same.
  No timeouts and no errors of the compile service; the 30 MB limit per file was never reached.
- **Findings.** 39 authors' and 15 editors' revisions have a compile finding: errors (24 and 4),
  characters the font lacks (17 and 13), Biber (2 and 0).
- **Skipped wrongly, then fixed.** The first run skipped 22 revisions that compile (in the pilot
  too), because the lint saw files as missing that weren't:
  - figures in an uploaded `.zip` (14): the lint had the `.zip`'s name only; the worker now sends
    it the files in the `.zip`;
  - `jacow-events.bib`, by name or from GitHub: the editors' (and the compile's) file, no longer
    asked for; any other `.bib` from the web is a check;
  - source LaTeX doesn't read: `\begin{comment}`, `\iffalse` and `\if 10` blocks, `\verb`, and the
    template's sample text after the paper's `\end{document}`;
  - figure names with spaces or quotes around them (`{ MOP1003_f1.png}`, `{"WEP6087_f1.png"}`).

  After the fixes every revision the pilot compiled is compiled, with the pilot's result. The 84
  still skipped miss files the paper uses (a figure under another name, `figure3a` for
  `figure3(a).png`; a `.bib` not uploaded, without which biblatex goes on but the references are
  missing).
- **Many at once.** 40 revisions sent 8 at a time all got their comment; the compiles queue at the
  gateway and run one at a time. From sending to the compile's result took 35 s (median), 138 s at
  most, well within the worker's 660 s: about 10 papers a minute, so a rush before a deadline
  delays the comments by minutes.

**Before it is turned on:**

- ~~Check the characters the font lacks against the published PDFs of a few editors' revisions, to
  confirm the PDFs lack them.~~ Done: the PDFs the editors made with LuaTeX lack them (see the
  pilot).
- ~~Add the Greek fonts to the image.~~ Done: TUV2601 compiles.
- Measure on staging, as for the other checks: the share of reports with a compile finding, and
  which of them the editors fix. Done for the pilot's revisions (see the staging run); still to do
  with authors' uploads on staging.

#### Phases and decisions

| Phase | What | Needs | State |
|---|---|---|---|
| A | Layer 0 lint and the `.bib` checks: the worker sends all of a revision's files, the checker reads them | D1, D2 | on the local branches |
| B | The LaTeX source checks (overrides, abstract, headings, figures, tables, citations, `thebibliography`), in three steps: patterns with few false alarms; the `thebibliography` checks; the rest as checks first | A | on the local branches, measured |
| C | Checks on the author's PDF (layer 1), for LaTeX and Word | D3 | on hold |
| D | The compile (layer 2): a pilot measured on a past conference's papers, then a report on the latest revision (see [the plan](#does-it-compile)) | D4 | pilot run on IPAC'26; on staging |

Taken 2026-11-17:

- **D1. Where the LaTeX checks live:** extend `catscan-latex` (Go), with findings in the Word
  checker's form, so the worker and the report treat both the same.
- **D2. Several files:** the worker sends all the files of a revision (text files with their
  text, figures by name only, never downloaded); the web page takes several files for a LaTeX
  paper (a Word paper stays one `.docx`).
- **D3. Reading the author's PDF:** on hold.
- **D4. Compiling at all:** wait until the lint (layer 0) has been tried. The pilot has run
  (2026-11-19), and the compile runs on staging as the plan proposes (2026-11-19). Turning it on in
  production is to be decided after the checks listed under the plan.

## External services and personal data

| Service | Used for | Note |
|---|---|---|
| refdb's MySQL database | The title and author comparison; the list of conferences; Cat Scan's queue tables | Replaced by Indico for papers in Indico; refdb is parked |
| Indico | Fetching paper revisions, posting the report comment; the paper data (title, authors as printed, affiliations with ROR IDs, whether each author has an ORCID iD, the event's templates) | No email addresses or ORCID iDs |
| doi.org | Whether DOIs resolve (LaTeX) | One request per DOI |
| Google Gemini | A summary of the issues found in a LaTeX paper's references, when there are more than three | Sends the list of issues (reference keys and fixed descriptions), not the paper's text; off in staging until the AI policy is decided (general rule 7) |
| DigitalOcean Spaces | The uploaded paper and the stored report | |
| Sentry | Error reports from the worker, finder and notifications | Configured to send personal data (`send_default_pii`) |
| Mixpanel | Usage tracking in the web page | Sends file names, scores and errors; off in staging |

**How long Cat Scan keeps what it gets** (as built, 2026-11-20; in production the Spaces bucket
`catstore` is the store, in staging a folder of the gateway's):

| What | Kept | How |
|---|---|---|
| A Word upload (`.docx`) | Until it is scanned, seconds | The Word check deletes it after reading it. One never scanned is deleted by the cleanup: in production after 5 minutes, when the cleanup function runs (its schedule is set in DigitalOcean); in staging after 30 minutes, checked every 5 |
| A Word report (`<sha1>.json`) | **No limit** | The cleanup leaves the `.json` files, as the comments in Indico link to them. It has the title, the authors and the text around each finding |
| A LaTeX paper's files on the web page | Not stored | Sent to the LaTeX checker in the request, read in memory |
| A LaTeX report on the web page | Not stored | Only in the author's browser |
| A `.zip` on the web page | Not uploaded | Unpacked in the browser; its files go to the checker, and to the compile when the author asks for it |
| The files of a compile (web page and Indico) | Seconds, the compile | Moved out of the jobs folder before the compile, in a temporary folder during it, deleted after it and when the service restarts |
| A compiled PDF (web page) | 30 minutes | Under an address no one can guess, then deleted by the cleanup |
| An Indico revision's files (worker) | Not stored | Downloaded into memory for the checks and the compile |
| The report on an Indico revision | As long as Indico keeps it | A comment on the revision, in Indico |
| Cat Scan's tables (`scan_queue`, `notify_log`, `scan_paper_type_cache`) | No limit | Event, contribution and revision numbers and times; no paper content |
| Logs | As long as the platform keeps them | Upload names (with the paper code), compile job ids and times |

## Open questions

- **A4 and US Letter pages.** Cat Scan accepts Word papers on A4 and US Letter pages, with
  margins for each, but the guides define only the JACoW page. Are A4 and Letter still accepted
  (and then written into the guides), or reported?
- **Errors and warnings.** Which checks are fixes and which checks is set in Cat Scan's code,
  check by check, and the score has no pass mark. Should a rule's severity be part of the rule
  set, and should a paper with fixes be held back from editing?
- **The rule set's format.** This inventory is its first draft. Is the rule set a file in this
  repository (YAML or JSON, versioned like the reference templates), from which Cat Scan, the
  template documentation and the guides' tables are generated?
- **Links on URLs.** Decided (2026-11-17): the rule is kept, as the Word guide states it three
  times ("its hyperlink should NOT be added", "Hyperlinks are permitted for DOIs only",
  "hyperlinks to non-DOI URLs are prohibited"), and Cat Scan reports a link on anything but a DOI
  as a fix. The template and the guide still break it (see [The guides themselves](#the-guides-themselves)).
- **Checks the editors mostly leave.** Decided (2026-11-19): paragraphs in non-JACoW styles, text
  formatted correctly in another style and fonts not embedded are report only; fonts embedded is
  a check on the PDF.
- **Which engine.** The template asks for LuaLaTeX; the class supports all three. Does the
  compile check use the engine the PDF's producer shows, or always one? Proposed: the engine the
  magic comment names, LuaLaTeX by default, as in the pilot, because that is what the editors
  compile with (190 of 253 editors' PDFs). Most authors compile with pdfLaTeX (279 of 340), so
  the findings say which engine they come from ("With LuaLaTeX, …"). One paper in the pilot
  needed pdfLaTeX and didn't say so. Should the template or the guide tell Overleaf users to set
  the compiler to LuaLaTeX?
- **Severity of a failed compile.** Is a paper that doesn't compile from its upload held back from
  editing, or reported as a fix? Proposed: reported as a fix, not held back, until a conference
  has been measured (see [the plan](#does-it-compile)).
- **Journal abbreviations.** Is a short list of common journals enough, or should Cat Scan use the
  ISO 4 word list (LTWA) that the guide links?
- **Personal data.** Sentry is set to send personal data and Mixpanel tracks file names in
  production; both are for the planned policy on author data, with the AI policy for Gemini.
- **How long reports are kept.** The Word reports are kept without a limit (see
  [How long Cat Scan keeps what it gets](#external-services-and-personal-data)), as the Indico
  comments link to them, and they hold parts of the paper. Should they expire, for example when
  the conference's proceedings are published, with the comment saying until when its link works?
  And how long should logs with paper codes be kept? For the policy on author data.

## Changes

The LaTeX checks had their own plan, "LaTeX paper checks", until version 0.2; its changes are
marked *LaTeX plan*.

| Version | Date | Change |
|---|---|---|
| 0.2 | 2026-11-24 | The guides themselves: the Word guide's references [5] and [25] write "et al." upright |
| 0.2 | 2026-11-24 | Word: the checks LaTeX has, measured on IPAC'26; et al. in italics, Figure/Fig., JACoW papers without a DOI, units in capitals in the title, skipped heading levels and links in the text built |
| 0.2 | 2026-11-24 | LaTeX: an abstract (fix) and a reference list (check), as in Word |
| 0.2 | 2026-11-24 | The reports and the Indico comment in that structure: a finding's section is its part, each finding shows its rule, linked to its row here |
| 0.2 | 2026-11-24 | One structure for the reports and the rules: the rule tables in the reports' groups, with each rule's part and an anchor; rule IDs for every finding the code makes; the Word column brought up to date with the code |
| 0.2 | 2026-11-24 | The authors' order checked in Word too, one rule for both; an author list grouped by affiliation accepted in its own order |
| 0.2 | 2026-11-22 | LaTeX against Indico: the title and authors compared (also on the web page), the authors' order by the style guide, the paper code as for Word |
| 0.2 | 2026-11-20 | How long Cat Scan keeps uploads, reports, compiles and logs; an open question on how long reports are kept |
| 0.2 | 2026-11-20 | The compile's staging run on the pilot's 596 revisions: results, times, many at once; files wrongly missing fixed; `.zip` files flattened everywhere, on the web page too |
| 0.2 | 2026-11-19 | The compile pilot: the missing characters checked against the editors' PDFs, and which engines authors and editors use |
| 0.2 | 2026-11-19 | The compile on staging: for every Indico revision, and on the web page in two steps, the quick compile and then the PDF |
| 0.2 | 2026-11-19 | The compile pilot on IPAC'26, with the real figures: results, what the editors did with the errors, and the plan for phase D |
| 0.2 | 2026-11-19 | A LaTeX paper scanned without its `.bib` or figures: the upload page and the report say what isn't checked |
| 0.2 | 2026-11-19 | One paper spec: the LaTeX plan merged in, each rule with its Word and LaTeX check; findings, measurements and the guides' problems in one place |
| 0.2 | 2026-11-19 | Non-JACoW styles, other-style formatting and fonts embedded are report only |
| 0.1 | 2026-11-18 | Measured on 300 IPAC'26 Word papers: what the editors fix, three defects fixed, DOI checks kept |
| 0.1 | 2026-11-18 | *LaTeX plan*: one Title Case rule for Word and LaTeX |
| 0.1 | 2026-11-18 | *LaTeX plan*: step 3 implemented and measured on 300 IPAC'26 papers |
| 0.1 | 2026-11-18 | *LaTeX plan*: the italic µ and a too-narrow `thebibliography` label stay fixes |
| 0.1 | 2026-11-17 | *LaTeX plan*: measured on IPAC'26 papers: confirmed findings, noise removed, open questions |
| 0.1 | 2026-11-17 | *LaTeX plan*: steps 1 and 2 of the source checks on the local branches |
| 0.1 | 2026-11-17 | *LaTeX plan*: the source checks from the LaTeX style guide (v2026-02-23), their order, the guide's own problems |
| 0.1 | 2026-11-17 | *LaTeX plan*: decisions D1 to D4; production's file types; phase A on the local branches |
| 0.1 | 2026-11-17 | *LaTeX plan*: first draft: BibTeX checks, the Word checks for LaTeX, compile checks in layers |
| 0.1 | 2026-11-17 | Papers checked on the web page compared with the contribution their file names |
| 0.1 | 2026-11-17 | The paper in Indico: the file's contribution and template, ORCID and ROR |
| 0.1 | 2026-11-17 | The wording of findings and of the style guide texts; one message for the same problem |
| 0.1 | 2026-11-17 | Checked against the style guide of February 2026: eight false positives and two defects fixed, nine checks added |
| 0.1 | 2026-11-17 | Links on anything but a DOI are errors, as the Word guide says |
| 0.1 | 2026-11-17 | The Paper in Indico checks for LaTeX papers uploaded to Indico; the LaTeX comment's links |
| 0.1 | 2026-11-17 | Hyperlinks in references, run fonts, captions of 40 to 80 characters, dead help links; the What to fix list and the report page; two IPAC'26 papers |
| 0.1 | 2026-11-16 | Title and authors against Indico, on the local branches; full first names in author lists |
| 0.1 | 2026-11-16 | The fixes on the local branch; four defects found by running the checker on the template and the style guide |
| 0.1 | 2026-11-16 | First draft: the inventory of Cat Scan's checks, their sources and the conflicts |
