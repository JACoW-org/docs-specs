#!/usr/bin/env python3
"""Validate JACoW metadata records against their schema and the rules a JSON Schema can't express.

    python tools/validate.py [record.json ...]

Without arguments, every example under docs/schema/*/examples/ is checked. A record's "$schema"
URL (https://specs-docs.jacow.org/schema/...) is resolved to the file in this repository, so records
can be checked against a schema before it is published. Paper records are also checked against
the conference record of their conference, if it is among the records checked or stored next to
them as conference.json. Needs the jsonschema package with its format checkers
(pip install -r tools/requirements.txt).

Files that aren't records (meta/site.json) and archived versions (<name>.v<N>.json) are skipped,
so a site's whole meta/ directory can be given: tools/validate.py meta/*.json. The other tools
read their records the same way (read_records).
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = ROOT / 'docs' / 'schema'
SCHEMA_URL = 'https://specs-docs.jacow.org/schema/'
# a given name written as an initial: "J.", "J", "J.-P.", or as initials run together: "RW"
INITIAL = re.compile(r'(^|[\s-])(\w\.?|[A-Z]{2,3})(?=$|[\s-])')
EMAIL = re.compile(r'[\w.+-]+@[\w-]+(\.[\w-]+)+')
ARCHIVED = re.compile(r'\.v[0-9]+\.json$')
FULL_DATE = re.compile(r'^[0-9]{4}-[0-9]{2}-[0-9]{2}$')

# The format checks need jsonschema's optional packages; without them "date-time" and "uri"
# would silently pass anything.
for _format in ('date', 'date-time', 'uri'):
    if _format not in Draft202012Validator.FORMAT_CHECKER.checkers:
        raise SystemExit(f'jsonschema can\'t check the format "{_format}": pip install -r tools/requirements.txt')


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


def before(a, b):
    """Whether ISO date a is before b; partial dates (2019-06) compare as far as both go."""
    n = min(len(a), len(b))
    return a[:n] < b[:n]


def isbn_ok(isbn):
    digits = [int(c) for c in isbn.replace('-', '')]
    return len(digits) == 13 and sum(d * (3 if i % 2 else 1) for i, d in enumerate(digits)) % 10 == 0


def issn_ok(issn):
    chars = issn.replace('-', '')
    check = sum(int(c) * (8 - i) for i, c in enumerate(chars[:7])) + (10 if chars[7] == 'X' else int(chars[7]))
    return check % 11 == 0


def affiliation_rules(record, refs):
    """Affiliation ids are unique, every reference exists, every affiliation is used. refs is a list
    of (where, [ids])."""
    ids = [a['id'] for a in record.get('affiliations', [])]
    if len(ids) != len(set(ids)):
        yield 'affiliation ids must be unique'
    used = set()
    for where, references in refs:
        for ref in references:
            used.add(ref)
            if ref not in ids:
                yield f'{where} refers to unknown affiliation {ref}'
    for unused in sorted(set(ids) - used):
        yield f'affiliation {unused} is not used'


def orcid_ok(url):
    """ISO 7064 11,2 check digit of an ORCID iD."""
    digits = url.rsplit('/', 1)[-1].replace('-', '')
    total = 0
    for d in digits[:-1]:
        total = (total + int(d)) * 2
    check = (12 - total % 11) % 11
    return digits[-1] == ('X' if check == 10 else str(check))


def ror_ok(url):
    """The two check digits of a ROR ID (ISO 7064 Mod 97-10 of its Crockford Base32 number)."""
    ror = url.rsplit('/', 1)[-1]
    n = 0
    for c in ror[:7]:
        n = n * 32 + '0123456789abcdefghjkmnpqrstvwxyz'.index(c)
    return int(ror[7:]) == 98 - (n * 100) % 97


def strings(value, where=''):
    """Every string in a record, with its JSON Pointer."""
    if isinstance(value, str):
        yield where, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings(v, f'{where}/{k}')
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from strings(v, f'{where}/{i}')


def common_rules(record):
    """Rules for every record: no email addresses, text in NFC, https links."""
    for where, value in strings(record):
        if EMAIL.search(value):
            yield f'{where}: contains an email address'
        if unicodedata.normalize('NFC', value) != value:
            yield f'{where}: not in Unicode NFC'
        if where.endswith('/orcid') and not orcid_ok(value):
            yield f'{where}: {value} has a wrong check digit'
        if where.endswith('/ror') and not ror_ok(value):
            yield f'{where}: {value} has wrong check digits'
    for where, value in strings(record):
        if re.search(r'/(landing_page|url)$', where) and where != '/record/source/url' \
                and value.startswith('http://'):
            yield f'{where}: must be https'


def full_dates(record, dates, where):
    """Records from Indico have full dates."""
    if record['record']['source']['system'] == 'indico':
        for name, value in dates.items():
            if not FULL_DATE.match(value):
                yield f'{where}/{name}: records from Indico have full dates (YYYY-MM-DD)'


def change_rules(record):
    version, changes = record['record']['version'], record.get('changes', [])
    if [c['version'] for c in changes] != list(range(2, version + 1)):
        yield f'changes must have one entry for each version from 2 to {version}, in order'


def paper_rules(record):
    """The paper record rules beyond the schema (see docs/specs/paper-record.md)."""
    conference, code = record['conference']['id'], record['code']
    if record['record']['id'] != f'{conference}-{code}':
        yield f'record.id must be "{conference}-{code}"'
    others = [o['code'] for o in record.get('also_presented_as', [])]
    if code in others or len(others) != len(set(others)):
        yield 'also_presented_as must list other codes than code, each once'
    yield from affiliation_rules(record, [(f'authors/{i}', a['affiliations'])
                                          for i, a in enumerate(record['authors'])])
    for i, author in enumerate(record['authors']):
        choice = author['published_name']
        # Records from Indico: full given names, and the printed name follows the rule. Records
        # from SPMS keep what SPMS has: its own printed initials, occasionally no full name.
        if record['record']['source']['system'] == 'indico':
            if INITIAL.search(author['given_name']):
                yield f'authors/{i}/given_name must be the full given names, not initials'
            if choice['given'] == 'initials' and 'custom_initials' in choice:  # else only for references
                expected = f'{choice["custom_initials"]} {" ".join(author["family_name"].split())}'
            else:
                expected = published_name(author['given_name'], author['family_name'], choice['given'],
                                          choice.get('initials', 'spaced'))
            if choice['as_printed'] != expected:
                yield f'authors/{i}/published_name/as_printed must be "{expected}"'
        elif 'custom_initials' in choice:
            yield f'authors/{i}/published_name/custom_initials: only records from Indico have them'
        elif not choice['as_printed'].endswith(author['family_name']):
            yield f'authors/{i}/published_name/as_printed must end with the family name'
    if not any(a['role'] == 'primary' for a in record['authors']):
        yield 'at least one author must be a primary author'
    publication = record['publication']
    if doi := publication.get('doi'):
        if doi.upper() != f'10.18429/JACOW-{conference}-{code}'.upper():
            yield f'doi must be 10.18429/JACoW-{conference}-{code}'
    if (pages := publication.get('pages')) and pages['last'] < pages['first']:
        yield 'pages.last must not be before pages.first'
    dates = publication.get('dates', {})
    yield from full_dates(record, dates, 'publication/dates')
    order = [d for d in ('received', 'revised', 'accepted', 'issued') if d in dates]
    for earlier, later in zip(order, order[1:]):
        if before(dates[later], dates[earlier]):
            yield f'publication date {later} is before {earlier}'
    yield from change_rules(record)


def conference_rules(record):
    """The conference record rules beyond the schema (see docs/specs/conference-record.md)."""
    cid, conference, proceedings = record['record']['id'], record['conference'], record['proceedings']
    series, dates = conference['series'], conference['dates']
    year = dates['start'][:4]
    if cid != f'{series["acronym"]}{year}':
        yield f'record.id must be the series acronym and the year the conference starts: "{series["acronym"]}{year}"'
    if conference['acronym'] != f"{series['acronym']}'{year[2:]}":
        yield f"conference.acronym must be \"{series['acronym']}'{year[2:]}\""
    if before(dates['end'], dates['start']):
        yield 'conference.dates.end is before start'
    if not conference['venue']['as_printed'].startswith(conference['venue']['city']):
        yield 'conference.venue.as_printed must start with the city'
    if proceedings['title'] != f'Proceedings of the {conference["title"]}':
        yield f'proceedings.title must be "Proceedings of the {conference["title"]}"'
    if (doi := proceedings.get('doi')) and doi.upper() != f'10.18429/JACOW-{cid}'.upper():
        yield f'proceedings.doi must be 10.18429/JACoW-{cid}'
    if (isbn := proceedings.get('isbn')) and not isbn_ok(isbn):
        yield f'proceedings.isbn {isbn} has a wrong check digit'
    if proceedings.get('issn') == '0000-0000':
        yield 'proceedings.issn 0000-0000 is a placeholder: leave issn out where there is none'
    elif (issn := proceedings.get('issn')) and not issn_ok(issn):
        yield f'proceedings.issn {issn} has a wrong check digit'
    pdates = proceedings.get('dates', {})
    yield from full_dates(record, pdates, 'proceedings/dates')
    for name in ('pre_press', 'issued'):
        if name in pdates and before(pdates[name], dates['start']):
            yield f'proceedings.dates.{name} is before the conference starts'
    if 'pre_press' in pdates and 'issued' in pdates and before(pdates['issued'], pdates['pre_press']):
        yield 'proceedings.dates.issued is before pre_press'
    if proceedings['publishers'][0] != {'name': 'JACoW Publishing', 'place': 'Geneva, Switzerland'}:
        yield 'proceedings.publishers must start with JACoW Publishing, Geneva, Switzerland'
    editors = proceedings['editors']
    if record['record']['source']['system'] == 'indico':
        for i, editor in enumerate(editors):
            if INITIAL.search(editor['given_name']):
                yield f'proceedings/editors/{i}/given_name must be the full given names, not initials'
    yield from affiliation_rules(record, [(f'proceedings/editors/{i}', e['affiliations'])
                                          for i, e in enumerate(editors)]
                                 + [('conference/hosts', conference.get('hosts', []))])
    yield from change_rules(record)


def paper_in_conference(paper, conference):
    """A paper record against its conference record."""
    status = conference['proceedings']['status']
    publication = paper['publication']
    if publication['status'] in ('published', 'withdrawn') and status != 'published':
        yield f'{publication["status"]}, but the proceedings are not published ({status})'
    issued = publication.get('dates', {}).get('issued')
    conference_issued = conference['proceedings'].get('dates', {}).get('issued')
    if issued and conference_issued and before(issued, conference_issued):
        yield f'publication.dates.issued is before the proceedings were issued ({conference_issued})'
    if (pres := paper.get('presentation', {})).get('status') == 'scheduled' and status == 'published':
        yield 'presentation.status is still scheduled, but the proceedings are published'


RULES = {'paper': paper_rules, 'conference': conference_rules}


def kind(record):
    return record.get('$schema', '').removeprefix(SCHEMA_URL).split('/')[0]


def validate(record):
    schema = load_schema(record.get('$schema', ''))
    validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    errors = [f'{"/".join(map(str, e.absolute_path)) or "(record)"}: {e.message}'
              for e in validator.iter_errors(record)]
    if not errors:
        errors = list(common_rules(record)) + list(RULES.get(kind(record), lambda r: [])(record))
    return errors


def read_records(paths):
    """The records among paths, each once, as (path, record): files that aren't JACoW records
    (meta/site.json) and archived versions (<name>.v<N>.json) are left out."""
    seen, out = set(), []
    for path in map(Path, paths):
        if path.resolve() in seen or ARCHIVED.search(path.name):
            continue
        seen.add(path.resolve())
        record = json.loads(path.read_text())
        if isinstance(record, dict) and kind(record) in RULES:
            out.append((path, record))
    return out


def load(paths):
    """One conference record and its paper records, all valid, for the generators."""
    records = read_records(paths)
    for path, record in records:
        if errors := validate(record):
            raise SystemExit(f'{path}: not a valid record:\n  ' + '\n  '.join(errors))
    conferences = [r for _, r in records if kind(r) == 'conference']
    if len(conferences) != 1:
        raise SystemExit('give exactly one conference record')
    papers = [r for _, r in records if kind(r) == 'paper']
    for paper in papers:
        if paper['conference']['id'] != conferences[0]['record']['id']:
            raise SystemExit(f'{paper["record"]["id"]} is not a paper of {conferences[0]["record"]["id"]}')
    return conferences[0], papers


def main(paths):
    records = dict(read_records(paths or sorted(SCHEMA_DIR.glob('*/examples/*.json'))))
    paths = list(records)
    results = {path: validate(record) for path, record in records.items()}
    # the conference records among those checked, and conference.json next to the paper records
    conferences = {r['record']['id']: r for p, r in records.items()
                   if kind(r) == 'conference' and not results[p]}
    for path, record in records.items():
        if kind(record) != 'paper' or results[path]:
            continue
        cid = record['conference']['id']
        stored = path.parent / 'conference.json'
        if cid not in conferences and stored.exists() and stored not in records:
            conference = json.loads(stored.read_text())
            if not validate(conference):
                conferences[conference['record']['id']] = conference
        if cid in conferences:
            results[path] = [f'conference {cid}: {e}' for e in paper_in_conference(record, conferences[cid])]
    failed = 0
    for path in paths:
        errors = results[path]
        shown = Path(path).resolve()
        shown = shown.relative_to(ROOT) if ROOT in shown.parents else shown
        print(f'{"FAIL" if errors else "ok  "} {shown}')
        for error in errors:
            print(f'     {error}')
        failed += bool(errors)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
