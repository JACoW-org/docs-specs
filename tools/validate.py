#!/usr/bin/env python3
"""Validate JACoW metadata records against their schema and the rules a JSON Schema can't express.

    python tools/validate.py [record.json ...]

Without arguments, every example under docs/schema/*/examples/ is checked. A record's "$schema"
URL (https://specs.jacow.org/schema/...) is resolved to the file in this repository, so records
can be checked against a schema before it is published. Needs the jsonschema package.
"""

import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = ROOT / 'docs' / 'schema'
SCHEMA_URL = 'https://specs.jacow.org/schema/'
# a given name written as an initial: "J.", "J", "J.-P."
INITIAL = re.compile(r'(^|[\s-])\w\.?(?=$|[\s-])')


def load_schema(url):
    if not url.startswith(SCHEMA_URL):
        raise ValueError(f'$schema {url!r} is not a JACoW schema URL')
    path = SCHEMA_DIR / url.removeprefix(SCHEMA_URL)
    schema = json.loads(path.read_text())
    Draft202012Validator.check_schema(schema)
    return schema


def published_name(given_name, family_name, given='initials', initials='spaced'):
    """The name as printed, by the rule of the paper record specification (the same as the Indico
    JACoW plugin's format_author_name): every given name becomes an initial, hyphenated given
    names keep their hyphen (Jean-Pierre: J.-P.), and separate given names are joined by a space
    or, if hyphenated, by a hyphen (N. J. or N.-J.); or the given names in full."""
    if given == 'full':
        first = ' '.join(given_name.split())
    else:
        first = ('-' if initials == 'hyphenated' else ' ').join(
            '-'.join(f'{part[0].upper()}.' for part in name.split('-') if part) for name in given_name.split())
    return f'{first} {" ".join(family_name.split())}'.strip()


def paper_rules(record):
    """The paper record rules beyond the schema (see docs/specs/paper-record.md)."""
    conference, code = record['conference']['id'], record['code']
    if record['record']['id'] != f'{conference}-{code}':
        yield f'record.id must be "{conference}-{code}"'
    ids = [a['id'] for a in record['affiliations']]
    if len(ids) != len(set(ids)):
        yield 'affiliation ids must be unique'
    used = set()
    for i, author in enumerate(record['authors']):
        choice = author['published_name']
        # Records from Indico: full given names, and the printed name follows the rule. Records
        # from SPMS keep what SPMS has: its own printed initials, occasionally no full name.
        if record['record']['source']['system'] == 'indico':
            if INITIAL.search(author['given_name']):
                yield f'authors/{i}/given_name must be the full given names, not initials'
            expected = published_name(author['given_name'], author['family_name'], choice['given'],
                                      choice.get('initials', 'spaced'))
            if choice['as_printed'] != expected:
                yield f'authors/{i}/published_name/as_printed must be "{expected}"'
        elif not choice['as_printed'].endswith(author['family_name']):
            yield f'authors/{i}/published_name/as_printed must end with the family name'
        for ref in author['affiliations']:
            used.add(ref)
            if ref not in ids:
                yield f'authors/{i} refers to unknown affiliation {ref}'
    for unused in sorted(set(ids) - used):
        yield f'affiliation {unused} is not used by any author'
    if not any(a['role'] == 'primary' for a in record['authors']):
        yield 'at least one author must be a primary author'
    publication = record['publication']
    if doi := publication.get('doi'):
        if doi.upper() != f'10.18429/JACOW-{conference}-{code}'.upper():
            yield f'doi must be 10.18429/JACoW-{conference}-{code}'
    if (pages := publication.get('pages')) and pages['last'] < pages['first']:
        yield 'pages.last must not be before pages.first'
    dates = publication.get('dates', {})
    order = [d for d in ('received', 'revised', 'accepted', 'issued') if d in dates]
    for earlier, later in zip(order, order[1:]):
        n = min(len(dates[earlier]), len(dates[later]))  # partial dates compare as far as both go
        if dates[later][:n] < dates[earlier][:n]:
            yield f'publication date {later} is before {earlier}'
    version, changes = record['record']['version'], record.get('changes', [])
    if [c['version'] for c in changes] != list(range(2, version + 1)):
        yield f'changes must have one entry for each version from 2 to {version}, in order'


RULES = {'paper': paper_rules}


def validate(path):
    record = json.loads(Path(path).read_text())
    schema = load_schema(record.get('$schema', ''))
    validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    errors = [f'{"/".join(map(str, e.absolute_path)) or "(record)"}: {e.message}'
              for e in validator.iter_errors(record)]
    if not errors:
        kind = record['$schema'].removeprefix(SCHEMA_URL).split('/')[0]
        errors = list(RULES.get(kind, lambda r: [])(record))
    return errors


def main(paths):
    paths = paths or sorted(SCHEMA_DIR.glob('*/examples/*.json'))
    failed = 0
    for path in paths:
        errors = validate(path)
        shown = Path(path).resolve()
        shown = shown.relative_to(ROOT) if ROOT in shown.parents else shown
        print(f'{"FAIL" if errors else "ok  "} {shown}')
        for error in errors:
            print(f'     {error}')
        failed += bool(errors)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
