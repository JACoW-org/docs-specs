# Schemas

The machine-readable files of the [specifications](../specs/index.md): JSON Schemas for the
metadata records, and later the JACoW style rule set.

## URLs

Each file is served at a stable, versioned URL:

```
https://specs-docs.jacow.org/schema/<name>/<version>.json
```

for example `https://specs-docs.jacow.org/schema/paper/1.0.json`. A JSON Schema's `$id` is its URL,
so a record can say which version it follows, and a validator can fetch the schema from it.

Once a version is *Accepted*, its file never changes: a fix is a new version (see
[Versions](../process.md#versions)).

## Files

| Schema | Version | Status | Specification |
|---|---|---|---|
| [`paper/0.1.json`](paper/0.1.json) | 0.1 | Draft | [Paper metadata record](../specs/paper-record.md) |
| [`conference/0.1.json`](conference/0.1.json) | 0.1 | Draft | [Conference metadata record](../specs/conference-record.md) |

Example records are under `<name>/examples/`, for example
[`paper/examples/TAC2027-MOXD01.json`](paper/examples/TAC2027-MOXD01.json) and
[`conference/examples/TAC2027.json`](conference/examples/TAC2027.json).

## Validating records

`tools/validate.py` in the [repository](https://github.com/JACoW-org/docs-specs) checks records against
their schema (resolved from `$schema` to the file in the repository) and the rules a schema can't
express, and paper records against their conference record:

```sh
pip install jsonschema
python tools/validate.py record.json ...
```
