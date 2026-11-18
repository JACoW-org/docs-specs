# LaTeX paper checks (plan)

| | |
|---|---|
| Status | Draft: a plan, for discussion |
| Version | 0.1 |
| Owner | Johan Olander |
| Implemented by | Cat Scan: `catscan-latex` (Go) and the worker in `catscan-checker` |
| Builds on | [Paper checks](paper-checks.md), the JACoW LaTeX class and style guide (`JACoW_Templates/LaTeX`) |
| Accepted | not yet |

## Summary

Cat Scan checks a Word paper in detail: page, styles, title, authors, abstract, headings,
figures, tables, references, the document as a whole and the paper in Indico. A LaTeX paper gets
far less: a few regular expressions over its `\bibitem` entries, DOIs that resolve, and (since
November 2026) the Paper in Indico checks. A paper whose references are in a `.bib` file gets no
reference check at all, and nothing tells the editor whether the files uploaded compile.

This plan covers three things:

1. **BibTeX references**: checks of the `.bib` files used with `biblatex`, which the LaTeX style
   guide calls "the preferred solution".
2. **The Word checks for LaTeX**: each Word check translated into what makes sense in LaTeX,
   where much of what Word papers get wrong is set by `jacow.cls` and can only go wrong by
   overriding it.
3. **Does it compile**: making sure the files uploaded produce the paper, without compiling every
   upload: checks in layers, from cheap to costly, where each layer runs only when the one before
   it passed.

## Today

- **The checker.** `catscan-latex` (Go, from IPAC'25) receives one `.tex` file's text, finds the
  `\bibitem` entries outside comments, and reports: "et al." not in italics, `doi: 10` with a
  space, a DOI without `doi:`, a DOI as a `https://doi.org/` URL, "Vol. N, Issue N", APS-style
  references, and DOIs that don't resolve (one request per DOI to doi.org). Its summary of more
  than three issues uses Gemini (off in staging, see Paper checks, general rule 5).
- **The worker** downloads the revision's `.tex` only. With a `.bib` it now skips the reference
  check and says so; it never fetches figures or other files.
- **The web page** takes one `.docx` or `.tex` file.
- **The class** (`jacow.cls` v3) sets page size, margins, columns, fonts, sizes, spacing and the
  look of headings, captions and references; uppercase section headings come from the class
  (`textcase`). It supports `pdfLaTeX`, `XeLaTeX` and `LuaLaTeX`; the template's first line asks for
  LuaLaTeX.
- **Bibliographies.** The guide allows `thebibliography` (hand-formatted `\bibitem`s) or, preferred,
  the class option `biblatex` with Biber and JACoW's own style (`jacow.bbx`, `jacow.cbx`,
  `jacow.dbx`). The style formats the entries, so a `.bib` paper's references are only as good as
  their data. Two details matter for checks: the style puts titles in sentence case
  (`\MakeSentenceCase*`), so a capital that must stay (an acronym, a name) needs braces, `{LHC}`;
  and it prints the journal name as given, so the abbreviation is the author's.
- **Submission.** The guide asks for "the PDF file and all source files (text, figures,
  bibliographic references)". Production's Indico has three paper file types
  ([configuring the file types](https://ipac-docs.jacow.org/PaperEditing/EIC/config/#configuring-the-file-types)):
  PDF and Source Files (`tex`, `doc`, `docx`, `odt`), both named `{code}`, and "Supporting files"
  (any extension, several, named `{code}_*`), which take the `.bib` files and figures (mostly SVG,
  PNG, PDF and JPG). So a figure uploaded as `MOPA001_fig1.png` must be used under that name in the
  `.tex`. Staging has the same file types since 2026-11-17.

## 1. BibTeX references

The checks run on the `.bib` files the `.tex` loads (`\addbibresource{…}`), with the keys the
paper cites. Each finding names the entry key and field, in the wording of Paper checks ("Currently
…; should be …" for a fix, "Seems … Please check." for a check).

### Setup (from the `.tex`)

| Check | Result |
|---|---|
| The class option `biblatex` is set when `\addbibresource` or `\printbibliography` is used | fix |
| Classic BibTeX (`\bibliography{…}` with `\bibliographystyle{…}`) isn't used: the guide offers `thebibliography` or `biblatex` | check |
| Each `\addbibresource` file was uploaded | fix (also a compile check, layer 0) |
| Each cited key is in a `.bib` file | fix |
| No key is defined twice | fix |
| A `\cite` sits before the sentence's period and after a `~` ("Reference numbers belong inside the sentence") | check |

Entries that aren't cited are not reported: `biblatex` prints only cited entries.

### Entries

| Check | Result | Note |
|---|---|---|
| A DOI is in the `doi` field, bare: no `https://doi.org/`, no `doi:` | fix | |
| The DOI resolves | fix | the doi.org check `catscan-latex` already has |
| No `url` field that only repeats the DOI | check | |
| JACoW proceedings papers (`10.18429/JACoW-…`) have their DOI | fix | recognisable from `booktitle`/`eventtitle`; the DOI pattern is fixed |
| Required fields for the entry type are present (e.g. `article`: author, title, journal, volume, year) | fix | the list from `jacow.dbx` and the guide's Appendix B, not invented here |
| `pages` holds a page or range; an article number goes in `eid` | check | JACoW_Templates #14; its display is still to be agreed |
| `author` has no literal "et al."; more authors are `and others` | fix | |
| Capitals that must stay in a title are braced (`{LHC}`, `{Gaussian}`) | check | the style lowercases the rest |
| The journal name is abbreviated (ISO 4) | check | against a short list of the journals accelerator papers cite most, not all of ISO 4 |

**Not planned:** checking that an entry's data is *correct* (title, authors, year against
Crossref or refdb). It needs an external lookup per entry and refdb is parked; it can come later,
under Paper checks' external services.

**Tool.** Biber can validate `.bib` data against a data model without compiling anything
(`biber --tool --validate-datamodel` with `jacow.dbx`): fast, and exactly the class's own rules.
The rest are a parser and rules. Where they live is decision D1.

## 2. The Word checks for LaTeX

Most of what the Word checker looks for is formatting that a Word paper sets paragraph by
paragraph. In LaTeX, `jacow.cls` sets it once, so the LaTeX check is whether the paper *overrides*
the class. The result is a much shorter list, and checks a Word paper can't have (files, labels,
citation order from the source).

| Word section | What it checks in Word | In LaTeX | How |
|---|---|---|---|
| Page and margins | Page size, margins, columns, column gap | Set by the class. Check: `\documentclass{jacow}`; the conference's paper size option; no `geometry`, `\newgeometry`, `\setlength{\textwidth}`, `\columnsep`, `\oddsidemargin`…; the `boxit` option off | source (fix); page size also from the PDF |
| Styles | Font, size, spacing of each paragraph | Set by the class. Check: no `\linespread`, `\baselinestretch`, `\fontsize`, `\selectfont` sizes or font packages in the preamble; many negative `\vspace` (squeezing to fit the page limit) | source (fix for overrides, check for `\vspace`) |
| Title | Font, case | Case is set by the class. The title against Indico (as Word's Title and Authors in Indico) | `\title{…}` with LaTeX markup removed; a generated paper's title is in a known form |
| Authors | Format, against Indico | Against Indico, as for Word | generated papers: the `\author` block Indico wrote, in a known form; others: best effort, as a check |
| Abstract | Heading, no citations | No `\cite`, `\ref` or `\footnote` in the abstract: the guide says it stands alone, "without numbered reference citations, references to pictures, nor footnotes" | source (fix) |
| Headings | Case, spacing, style | Section case is set by the class. Subsections in Title Case (the Word check's `title_case_ok`); no `\subsubsection` right after a `\section` (guide) | source |
| Figures | Caption form, citation order, "Fig." | Each figure has a `\caption` and a `\label` that is referenced; first referenced in order; "Figure" at the start of a sentence, "Fig." elsewhere; `\includegraphics` files uploaded | source |
| Tables | Caption above, Title Case, citations | `\caption` before the `tabular` in a `table`; Title Case; referenced | source |
| References | Order, all cited, format, DOIs | `thebibliography`: `\bibitem` order is first-citation order, each item cited, no compound items; `biblatex`: part 1 | source |
| Document | Page numbers, footnotes, fonts embedded, figures in line, abstract citations | No `\pagestyle` that adds page numbers. Footnotes: allowed in LaTeX (bottom of the column), so no check. Fonts embedded: from the PDF. Floating figures: not applicable | source; PDF |
| Paper in Indico | Code, template, ORCID, ROR | Done (November 2026) | `%%` header and Indico |

### The source checks from the LaTeX style guide

From a reading of the JACoW LaTeX style guide (v2026-02-23), 2026-11-17. Only what the guide
states as a rule, and only what the source shows reliably. Results follow the Word checker: fix
when the paper is wrong, check when Cat Scan can't be sure.

**1. What the class would print wrong**

| Guide | Check | Result |
|---|---|---|
| Title and section headings are uppercased; mixed-case units and acronyms go in `\NoCaseChange{…}` | `\title` and `\section` hold a unit (keV, GHz, µs) or a mixed-case word (SwissFEL) outside `\NoCaseChange` | fix for units, check for other words |
| "`\NoCaseChange{mW}` instead of `\NoCaseChange{m}W`" | `\NoCaseChange` wraps part of a word | check |
| Plurals of acronyms and numbers have no apostrophe (LINACs, 1980s) | `LINAC's`, `1980's` | check |
| `\mu` is an italic µ, not the upright one of units | `$\mu$m`, `\mu` before a unit, outside siunitx | fix |
| `\SI`, `\si`, `\SIrange`, `\SIlist` are deprecated | the old siunitx commands | check |
| `~` is used by mistake for `\sim` | a space, `~` and a digit (`distance ~5 m`), outside siunitx | check |

**2. Structure**

| Guide | Check | Result |
|---|---|---|
| The abstract has no citations, references to pictures or footnotes | `\cite`, `\ref`, `\eqref`, `\footnote` in `abstract` | fix |
| No `\subsubsection` without a `\subsection` before it, no `\paragraph` without a `\subsubsection` | the levels of the headings in order | fix |
| Subsections in Title Case | the Word checker's Title Case test | check |
| Conclusion before Acknowledgements, Appendix, References, in that order | the order of the `\section` titles | check |
| Hyperlinks only in the references (and the author's email) | `\url`, `\href` in the body, outside `\thanks` and the bibliography | fix (as for Word) |
| A source or URL belongs in the references with a `\cite`, not in a footnote | `\url` in a `\footnote` | check |
| The class sets the layout | the overrides of the table above | fix |

**3. Figures, tables and equations**

| Guide | Check | Result |
|---|---|---|
| Figure captions below, table captions above | `\caption` after `\includegraphics` in a `figure`, before the `tabular` in a `table` | fix |
| Numbered in order and referred to | each float has a `\label` that is `\ref`'d; first references in order | check |
| "Fig." in the text, "Figure" at the start of a sentence; "Table" never abbreviated | `Figure~\ref` mid-sentence, `Fig.` after a period, `Tab.` | check (`Tab.`: fix) |
| `Eq.~\eqref`, "Equation" at the start of a sentence | `Eq.~\ref` (no parentheses), `Eq.` at a sentence start | check |
| "in Fig. 2 of Ref. [1]" becomes "[1, Fig. 2]" | `of Ref.~\cite` | check |
| Vertical lines in tables "strongly discouraged" | `\|` in a `tabular` column specification | check |
| Table captions in Title Case, no period unless a sentence | the Word caption check | check |

**4. Citations and `thebibliography`**

| Guide | Check | Result |
|---|---|---|
| `~\cite`, inside the sentence | a space before `\cite`; `\cite` after the sentence's period | check |
| Several citations in one bracket | `\cite{a}\cite{b}` side by side | check |
| With `thebibliography` the numbering is the author's | `\bibitem` order is first-citation order; each `\bibitem` cited | fix |
| One reference per number (no compound references) | two DOIs in one `\bibitem` | check |
| The `{9}`/`{99}` argument fits the number of items | fewer digits than the item count needs | fix |
| JACoW DOIs are `10.18429/JACoW-<CONF><YEAR>-<ID>` | the pattern, in `.bib` and `\bibitem` | fix |

**Not checked**, though the guide mentions them: the page size option (no effect, says the
guide), `\,` against siunitx (both allowed), `mhchem`, dashes in running text, acronyms defined at
first use, sentences starting with a number, booktabs rules. Fonts of 6 pt and embedded fonts in
figures need the PDF (D3).

**Order.** (1) Part 1 and the abstract, heading level and hyperlink checks of part 2: patterns
with few false alarms. (2) The `thebibliography` checks of part 4, which replace the weakest part
of the old `\bibitem` checker. (3) Part 3 and the rest, as checks first, measured on a past
conference's papers before any becomes a fix.

*Implemented on the local branches*: steps 1 to 3 (2026-11-17/18). Step 1 (`catscan-latex` package `source`;
measured on the templates and one real paper only) and step 2 (`bib/thebibliography.go`; the JACoW
DOI form is also checked in `.bib` entries). Step 3 is measured below.

**Measured on IPAC'26 papers** (2026-11-17): 11 papers, 20 revisions, 7 papers with both the
author's first revision and the editors' revision after editing, so a finding that goes away
was fixed by the editors and one that stays is likely noise. Indico's download has a folder per
file type, flattened as the editors do; IPAC'26 had a "BibTeX file only for LaTeX papers" type.

- *Confirmed by the editors' edits:* `doi: 10.…` with a space (28 in one paper), figures named
  `Fig1` but uploaded as `MOYD2_f1.png` (now reported as such), a `\cite` in the abstract,
  "et al." typed into `author`, a JACoW DOI for a conference before DOIs (DIPAC2011), a DOI
  with soft hyphens copied from a PDF, \bibitem "et al." upright.
- *Confirmed in the edited PDF but missed by the editors:* a title capital lost to sentence case
  ("snakes for rhic").
- *Removed as noise:* a `url` next to the `doi` (the style prints the DOI only:
  `\printfirst{doi,url}`), deprecated `\SI` (the editors write it themselves), hyphenated
  title-case words in `.bib` titles (sentence case lowercases them correctly).
- *Fixed false alarms:* the template's `\ifboolexpr{bool{jacowbiblatex}}{…}{…}` (used by 9 of
  11 revisions) is resolved by the class option; `\jobname`; a `.bib` uploaded twice under two
  names; a year in `venue` counts as the date; JACoW DOIs in capitals resolve; a Typst paper is
  named as such.
- *Kept by the editors:* `$\mu$A` (italic µ) and `{9}` with 10 or 11 references stayed in the
  edited revisions. Decided 2026-11-18: both stay fixes, as the guide is explicit about them.
- *A crash:* more than three \bibitem issues without a Gemini key stopped the LaTeX service
  (`log.Fatal`); it now reports the full text.

**Step 3, measured on 300 IPAC'26 papers** (2026-11-18; downloaded with
`catscan-latex/tools/fetch_papers.py`, checked with `samples_test.go`; 296 with an edited
revision). "Fixed" is the share of findings in authors' revisions that are gone after editing.

| Check | Papers | Fixed | Result |
|---|---|---|---|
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

Changed by the measurement: no check on a space before `\cite` (152 papers; `cite.sty` and
`jacow.cbx` already keep the number from starting a line); heading levels a check, not a fix
(the editors left most); in Title Case, either case after a hyphen and for short prepositions
the editors write in lowercase ("with", "into", "during", "all"), numbers and math count as words.
Decided 2026-11-18: Word's check follows the same rule (`word/page.py` `not_title_case`), so
one rule covers both.

**In the guide itself** (for the JACoW_Templates issues):

- "Equations with number must not be referenced" contradicts the sentence before it; probably
  "must be referenced". Not checked until it is settled.
- Appendix B's examples: page ranges with a hyphen where the guide asks for an en dash;
  `Aug.-Sep`, `Aug 2024` (no period), `May. 1998` (period), `Beijing, China Dec.` (no comma);
  [12] "Optics Express", which Appendix C abbreviates as "Opt. Express".
- Appendix C has entries that aren't ISO 4: `App. Phys. Lett.` (`Appl. Phys. Lett.`), `Phys.
  Plasma` (`Phys. Plasmas`), `Opt. Communic.` (`Opt. Commun.`), and stray punctuation in `Comp.
  Sci. Rev..` and `Quantum Opt,`. Cat Scan follows ISO 4 there, and the guide where they agree
  (NIM A/B, `J. Phys.: Conf. Ser.`).
- Reference [9] links to `jacow.org/Authors/LaTeX`, not the Templates page.

The checks that read the source use the same parsing as `catscan-latex` (comments removed,
positions kept for the report). They report on the files as uploaded, before any compile.

**The author's PDF.** Every paper in Indico comes with the author's PDF, which already shows the
result of compiling. A small set of checks on it covers what the source can't: page size, text
within the margins, fonts embedded and no Type 3 (bitmap) fonts, the page limit, and the title on
the first page. These are cheap (a PDF library, no TeX) and are the same for Word papers, where
the Word checker can't see the PDF today either.

## 3. Does it compile

Compiling every revision is the obvious check and the costly one. The plan is layers: each runs
only when the one before passed, and most problems are caught in the first, which costs
milliseconds.

| Layer | What | Catches | Cost |
|---|---|---|---|
| 0. Lint | Read the source: every `\input`, `\include`, `\includegraphics`, `\addbibresource` file is in the upload (with the same case, without absolute paths); figure formats the engine reads (no `.eps` with pdfLaTeX); each `\usepackage` exists in TeX Live (from its package index, a static list) or was uploaded as `.sty`; no `--shell-escape` packages (`minted`, `tikz` externalize, `pythontex`); `jacow.cls` is the class and not an old copy uploaded with the paper; the text is UTF-8 | The most common reasons an upload doesn't compile at the editor: a missing figure or `.bib`, a typo in a file name, a package that only exists on the author's machine | milliseconds, in the checker |
| 1. The author's PDF | Is there one, does its first page carry the title, page count, page size, fonts (section 2); the PDF's producer tells which engine made it | Wrong PDF uploaded, layout problems | under a second, no TeX |
| 2. Compile | In a sandbox: one engine run with `-halt-on-error -interaction=nonstopmode -draftmode` (no PDF written), Biber only when the paper uses `biblatex`, no shell escape, no network, read-only files, time and memory limits | Errors only a compile shows: undefined commands, package clashes, a `.bib` that Biber can't read | about 5 to 30 s per paper |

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

## Phases

| Phase | What | Needs |
|---|---|---|
| A | Layer 0 lint and the `.bib` checks (part 1): the worker sends all of a revision's files, the checker reads them | D1, D2 |
| B | The source checks of part 2 (overrides, abstract, headings, figures, tables, citation order, title and authors against Indico), in the order of the style guide section | A |
| C | Checks on the author's PDF (layer 1), for LaTeX and Word | D3 |
| D | A compile pilot (layer 2) on staging, on the latest revision only, measured on a past conference's papers before it is turned on | D4 |

Each phase is measured first against real papers (as `catscan-latex`'s `stats` does, and as the
Word changes were with the IPAC'26 papers), so false positives are found before authors see them.

## Decisions

Taken 2026-11-17:

- **D1:** extend `catscan-latex`, with findings in the Word checker's form.
- **D2:** the web page takes several files for a LaTeX paper (a Word paper stays one `.docx`).
- **D3:** on hold.
- **D4:** wait until the lint (layer 0) has been tried.

Phase A is *implemented on the local branches* (`catscan-latex` `latex-checks`, the worker and
the web page): the request can carry all the files of an upload (text files with their text,
figures by name only, never downloaded), the lint of layer 0 except the UTF-8 check (made by the
worker, which reads the files), and the `.bib` checks of part 1. The TeX Live package list is
generated from TeX Live's package database (`tools/texlive_packages.py`). A `.tex` checked alone
on the web page gets no file checks, as its figures can't be there. The uploaded name rule adds a
lint finding: a file the source uses that was uploaded with the paper code in front ("uploaded as
`MOXD01_fig1.png`; the source should use the uploaded name").

As they were put:

- **D1. Where the LaTeX checks live.** Extending `catscan-latex` (Go) keeps one LaTeX checker that
  the web page and the worker already call, but the Word checks it should mirror are in Python
  (`title_case_ok`, the Indico comparison, the wording of findings). Recommended: extend
  `catscan-latex` for parsing and the source checks, and send its findings in the Word checker's
  form ({severity, section, where, detail, message}) so the worker and the report treat both the
  same.
- **D2. Several files.** The checker takes one file's text today. It needs all the files of a
  revision (or an archive): the worker downloads them, and the web page takes several files or a
  `.zip`.
- **D3. Reading the author's PDF** in Cat Scan, for both Word and LaTeX papers: a new input (the
  PDF from the revision) and a PDF library.
- **D4. Compiling at all**, and if so automatically for the latest revision or on the editor's
  request.

## Open questions

- **One paper spec.** This plan and [Paper checks](paper-checks.md) are to be consolidated into
  one spec for papers, with the checks per rule and how each is made in Word and in LaTeX, rather
  than one spec per format.

- **Which engine.** The template asks for LuaLaTeX; the class supports all three. Does the
  compile check use the engine the PDF's producer shows, or always one?
- **Severity of a failed compile.** Is a paper that doesn't compile from its upload held back from
  editing, or reported as a fix?
- **Journal abbreviations.** Is a short list of common journals enough, or should Cat Scan use the
  ISO 4 word list (LTWA) that the guide links?

## Changes

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-11-18 | One Title Case rule for Word and LaTeX |
| 0.1 | 2026-11-18 | Step 3 implemented and measured on 300 IPAC'26 papers |
| 0.1 | 2026-11-18 | The italic µ and a too-narrow `thebibliography` label stay fixes |
| 0.1 | 2026-11-17 | Measured on IPAC'26 papers: confirmed findings, noise removed, open questions |
| 0.1 | 2026-11-17 | Steps 1 and 2 of the source checks on the local branches |
| 0.1 | 2026-11-17 | The source checks from the LaTeX style guide (v2026-02-23), their order, the guide's own problems; one paper spec to come |
| 0.1 | 2026-11-17 | Decisions D1 to D4; production's file types; phase A on the local branches |
| 0.1 | 2026-11-17 | First draft: BibTeX checks, the Word checks for LaTeX, compile checks in layers |
