# JACoW Policies and Specifications

The agreed rules that JACoW's tools, templates and conferences follow, published at
[specs-docs.JACoW.org](https://specs-docs.JACoW.org):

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

The site is generated from Markdown files using [Zensical](https://zensical.org/), the
successor of [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) by the same
team. It reads the MkDocs configuration, `mkdocs.yml`, as it is. The site and the checks are
installed with [uv](https://docs.astral.sh/uv/) (Python 3.11 or later), from `pyproject.toml` and
its lock file `uv.lock`.

```sh
$ uv sync

# if you want to run it locally
$ uv run zensical serve

# in order to generate HTML files in site/ (as the checks do)
$ uv run zensical build --strict --clean
```

Zensical runs no MkDocs plugins; what the site used them for is built in (search, privacy, the
date a page last changed) or in `docs/assets/` (`new-tab.js`: links to other sites and to files
open in a new tab).

The tools in `tools/` check records (`validate.py`), generate and check DataCite metadata
(`datacite.py`), the reference exports (`references.py`) and the landing page tags
(`landing.py`), and draw the architecture diagram (`architecture.py`). All checks, as pull
requests and the deploy run them:

```sh
$ uv run tools/check.sh
```

To run only a tool, `pip install -r tools/requirements.txt` is enough.

The shared XSLT templates for the reference exports are in `docs/reference-templates/`; test
records for edge cases in `tests/records/`.

Pushes to `main` are published by GitHub Pages (`.github/workflows/deploy-page.yml`), once
`tools/check.sh` passes.
