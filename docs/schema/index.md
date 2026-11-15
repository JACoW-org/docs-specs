# Schemas

The machine-readable files of the [specifications](../specs/index.md): JSON Schemas for the
metadata records, and later the JACoW style rule set.

## URLs

Each file is served at a stable, versioned URL:

```
https://specs.jacow.org/schema/<name>/<version>.json
```

for example `https://specs.jacow.org/schema/paper/1.0.json`. A JSON Schema's `$id` is its URL,
so a record can say which version it follows, and a validator can fetch the schema from it.

Once a version is *Accepted*, its file never changes: a fix is a new version (see
[Versions](../process.md#versions)).

## Files

None yet. The first will be the schema of the paper metadata record.
