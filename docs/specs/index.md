# Specifications

Technical standards that JACoW's tools, templates and exports implement. Specifications are
approved by the maintainers of the tools that implement them (see
[How this site works](../process.md)).

## All specifications

| Specification | Covers | Implemented by | Status |
|---|---|---|---|
| [Paper metadata record](paper-record.md) | One persistent record per paper: title, authors with ORCID iDs, ROR-linked affiliations, pages, status, files, DOI. Every output is generated from it, and a proceedings site can be rebuilt from the stored records | MEOW (from Indico), SPMS converter (past conferences) | Draft 0.1 |
| [Conference metadata record](conference-record.md) | One record per conference: acronym, title, series, dates, venue, hosts, and the proceedings' title, DOI, ISBN, ISSN, publishers, editors, issue date and license | MEOW (from Indico), SPMS converter (past conferences) | Draft 0.1 |
| [DataCite mapping](datacite.md) | How the records map to DataCite metadata (creators, related item for the proceedings, dates, geo-location), for new DOIs and corrections of registered ones | MEOW, DOI back-fill tool | Draft 0.1 |
| [Landing page metadata](landing-metadata.md) | The Highwire Press (`citation_*`) and Dublin Core tags on DOI landing pages, generated from the paper and conference records | MEOW | Draft 0.1 |
| [Reference exports](reference-exports.md) | The JACoW reference text, and the Word, LaTeX, BibTeX, RIS and EndNote exports on proceedings sites and CSL-JSON, generated from the records | MEOW `xslt/`, JACoW CSL style, Reference Search Tool | Draft 0.1 |
| [Paper checks](paper-checks.md) | What Cat Scan checks in Word and LaTeX papers, the source of each rule in the templates and style guides, and where they disagree: the first draft of the style rule set | Cat Scan | Draft 0.1 |
| [LaTeX paper checks (plan)](latex-checks.md) | A plan for LaTeX papers: BibTeX reference checks, the Word checks translated to LaTeX, and checking that an upload compiles, in layers from cheap to costly | Cat Scan | Draft 0.1 |
| JACoW style rule set | The machine-readable form of the JACoW Unique Style Guide (JUStG): the rules that templates, Cat Scan, exports and the CSL style follow | Templates, Cat Scan, MEOW, CSL style | Planned |
| Programme codes | The format and assignment of programme codes | Indico JACoW plugin | Planned |
