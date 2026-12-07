# How this site works

## Statuses

| Status | Meaning |
|---|---|
| **Planned** | Listed so that people know it is coming; no text yet. |
| **Draft** | Being written; anyone may comment, nothing is binding. |
| **Proposed** | Complete and submitted for approval. |
| **Accepted** | Approved and binding. Tools and conferences follow it. |
| **Superseded** | Replaced by a newer version or another page, which it links to. |
| **Withdrawn** | Dropped without replacement. |

## Proposing a change

1. Copy [the policy template](https://github.com/JACoW-org/docs-specs/blob/main/templates/policy.md)
   or [the specification template](https://github.com/JACoW-org/docs-specs/blob/main/templates/spec.md)
   into `docs/policy/` or `docs/specs/`, set the status to *Draft* and add it to the section index.
2. Open a pull request. Discussion happens on the pull request; the page records the outcome.
3. When the text is complete, set the status to *Proposed* and ask for approval:
    - **Policies** are approved by the JACoW board.
    - **Specifications** are approved by the maintainers of the tools that implement them, with at
      least one editor in chief or proceedings editor for anything authors or editors see.
4. On approval, set the status to *Accepted*, fill in the accepted date and merge.

Small corrections that don't change a rule (typos, broken links, clearer wording) need one review
and no new version.

## Versions

Specifications are versioned as *major.minor*:

- **minor** (1.0 → 1.1): additions that existing implementations can ignore, such as a new optional
  field.
- **major** (1.1 → 2.0): changes that existing implementations must follow, such as a renamed or
  newly required field, or a changed rule.

Versions before 1.0 are drafts and may change in any way.

Policies carry the date they were accepted instead of a version.

## Schemas and stable URLs

The machine-readable files of a specification live in `docs/schema/<name>/<version>.json` and are
served at `https://specs-docs.jacow.org/schema/<name>/<version>.json`. Once a version is *Accepted*, its
file **never changes**: a fix is a new version. Tools refer to the exact version they implement, so
a change to the specification never silently changes their behaviour. See [Schemas](schema/index.md).

## When changes take effect

Changes to tools and templates go live only in the change windows between conference seasons
(December–January). A specification accepted during a season is implemented in the next window,
unless it fixes an error that affects publications already going out.
