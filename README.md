# JACoW Policies and Specifications

The agreed rules that JACoW's tools, templates and conferences follow, published at
[specs.JACoW.org](https://specs.JACoW.org):

- **Policies** (`docs/policy/`): decisions of the JACoW board, such as who owns each tool, the use
  of AI in paper processing, or when published DOI metadata may be changed.
- **Specifications** (`docs/specs/`): technical standards that tools implement, such as the paper
  metadata record, the JACoW style rule set and the reference export formats.
- **Schemas** (`docs/schema/`): the machine-readable files of the specifications (JSON Schema,
  rule sets), served at stable, versioned URLs.

The how-to documentation for authors, editors and organisers stays on
[docs.JACoW.org](https://docs.JACoW.org) and the `docs-*` sites; they link here for the rules.

How a policy or specification is proposed, reviewed and versioned:
[docs/process.md](docs/process.md). Start a new one from [templates/](templates/).

## Basic Usage

The site is generated from Markdown files using [MkDocs](http://www.mkdocs.org/) and
[Material for MkDocs](http://squidfunk.github.io/mkdocs-material/), like the other JACoW
documentation sites.

```sh
$ pip install -r requirements.txt

# if you want to run it locally
$ mkdocs serve

# in order to generate HTML files (as the pull request check does)
$ mkdocs build --strict
```

The tools in `tools/` check records (`validate.py`), generate and check DataCite metadata
(`datacite.py`), the reference exports (`references.py`) and the landing page tags
(`landing.py`), and draw the architecture diagram (`architecture.py`). All checks, as pull
requests run them:

```sh
$ pip install -r requirements.txt -r tools/requirements.txt
$ tools/check.sh
```

The shared XSLT templates for the reference exports are in `docs/reference-templates/`; test
records for edge cases in `tests/records/`.

Pushes to `main` are published by GitHub Pages (`.github/workflows/deploy-page.yml`).
