# JACoW Policies and Specifications

This site holds the rules JACoW has agreed on, in one place, each with a version and a status:

- **[Policies](policy/index.md)** are decisions of the JACoW board: what JACoW does and who is
  responsible, for example who owns each tool, how AI may be used in paper processing, or when
  the metadata of published DOIs may be changed.
- **[Specifications](specs/index.md)** are technical standards that JACoW's tools, templates and
  exports implement, for example the metadata record of a paper, the machine-readable JACoW style
  rules or the reference export formats.
- **[Schemas](schema/index.md)** are the machine-readable files of the specifications, served at
  stable, versioned URLs so that tools can point to the exact version they follow.

## How it relates to the other JACoW sites

[docs.JACoW.org](https://docs.JACoW.org) and the `docs-*` sites (CAT, IPAC, IT, ...) explain *how*
to do things: how to submit a paper, how to run Final Proceedings. This site says *what the rules
are*. The how-to pages link here instead of repeating the rules, so a rule changes in one place.

| | docs.JACoW.org and `docs-*` | specs-docs.JACoW.org |
|---|---|---|
| Says | how to do something | what the rule is |
| Readers | authors, editors, organisers | tool maintainers, editors in chief, the board |
| Changes | whenever a page is out of date | through a reviewed proposal, with a new version |
| Approved by | the site's maintainers | the board (policies), the tool maintainers (specifications) |

## Principles

Every policy and specification here follows the principles of the JACoW publishing roadmap
2027–2028:

1. **Enter it once, in Indico.** Titles, authors, affiliations, ORCID iDs and conference details
   are typed once, by the person who knows them.
2. **Generate, don't retype.** Paper templates, proceedings, reference exports and DOI records are
   produced from that data.
3. **One rule set.** The JACoW style rules live in one versioned, machine-readable file; guides,
   templates, checks and exports follow it.
4. **Standard before custom.** Use Indico core, CAT, maintained libraries and existing standards
   (DataCite, CSL, ORCID, ROR) before writing a new tool, script or format.
5. **Every tool has an owner and a home.** Each tool has a named maintainer, documentation and a
   clear place.

## Reading a page

Each policy and specification starts with a short table: its **status**, **version**, **owner**
and the date it was last accepted. The statuses and how a page moves between them are described in
[How this site works](process.md). Only *Accepted* pages are binding; *Draft* and *Proposed* pages
are open for comment.

In specifications, the key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT** and **MAY** are
used as described in [BCP 14](https://www.rfc-editor.org/info/bcp14) (RFC 2119 and RFC 8174):
only when they appear in capitals.
