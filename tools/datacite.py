#!/usr/bin/env python3
"""Generate DataCite metadata from JACoW records, and check DataCite records against the mapping.

    python tools/datacite.py conference.json [paper.json ...]       # print the DataCite payloads
    python tools/datacite.py --out DIR conference.json paper.json   # write <DOI suffix>.json files
    python tools/datacite.py --lint datacite.json ...               # check DataCite records

The payloads are what the DataCite REST API takes (POST /dois, PUT /dois/<doi>), without the
`event` that sets the state (see docs/specs/datacite.md). The records are validated first with
tools/validate.py. --lint takes records as returned by https://api.datacite.org/dois/<doi>, so
the DOIs registered so far can be checked against the same rules as generated ones.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import kind, validate  # noqa: E402

SCHEMA_VERSION = 'http://datacite.org/schema/kernel-4'
ORCID = {'nameIdentifierScheme': 'ORCID', 'schemeUri': 'https://orcid.org'}
JACOW_ID = {'nameIdentifierScheme': 'JACoW-ID', 'schemeUri': 'http://jacow.org/'}
ROR = {'affiliationIdentifierScheme': 'ROR', 'schemeUri': 'https://ror.org'}
LICENSES = {
    'CC-BY-3.0': 'Creative Commons Attribution 3.0 Unported',
    'CC-BY-4.0': 'Creative Commons Attribution 4.0 International',
}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
          'October', 'November', 'December']


# ---------------------------------------------------------------------------------------------
# Generation

def person(p, affiliations):
    """A creator or contributor from an author or editor of a record."""
    identifiers = []
    if 'orcid' in p:
        identifiers.append({'nameIdentifier': p['orcid'], **ORCID})
    if 'spms' in p.get('ids', {}):
        identifiers.append({'nameIdentifier': f'http://jacow.org/JACoW-{int(p["ids"]["spms"]):08d}', **JACOW_ID})
    affiliation = []
    for ref in p['affiliations']:
        a = affiliations[ref]
        affiliation.append({'name': a['name'], **({'affiliationIdentifier': a['ror'], **ROR} if 'ror' in a else {})})
    return {'name': f'{p["family_name"]}, {p["given_name"]}', 'nameType': 'Personal',
            'givenName': p['given_name'], 'familyName': p['family_name'],
            'nameIdentifiers': identifiers, 'affiliation': affiliation}


def date_range(start, end):
    """3–5 May 2027; 30 May – 2 June 2027; 30 December 2027 – 2 January 2028."""
    (y1, m1, d1), (y2, m2, d2) = ([int(x) for x in d.split('-')] for d in (start, end))
    if (y1, m1) == (y2, m2):
        return f'{d1}–{d2} {MONTHS[m2 - 1]} {y2}' if d1 != d2 else f'{d2} {MONTHS[m2 - 1]} {y2}'
    if y1 == y2:
        return f'{d1} {MONTHS[m1 - 1]} – {d2} {MONTHS[m2 - 1]} {y2}'
    return f'{d1} {MONTHS[m1 - 1]} {y1} – {d2} {MONTHS[m2 - 1]} {y2}'


def rights(license):
    return [{'rights': LICENSES.get(license['id'], license['id']), 'rightsUri': license['url'],
             'rightsIdentifier': license['id'].lower(), 'rightsIdentifierScheme': 'SPDX',
             'schemeUri': 'https://spdx.org/licenses/'}]


def shared(conference_record):
    """The attributes paper DOIs and the conference DOI take from the conference record."""
    c, p = conference_record['conference'], conference_record['proceedings']
    lang = c.get('language', 'en')
    return {
        'publisher': {'name': p['publishers'][0]['name']},
        'subjects': [{'subject': 'Accelerator Physics', 'lang': lang}],
        'conference_dates': {'date': f'{c["dates"]["start"]}/{c["dates"]["end"]}', 'dateType': 'Other',
                             'dateInformation': 'Conference dates'},
        'series_information': {'description': f'{c["title"]} ({c["acronym"]}), {c["venue"]["as_printed"]}, '
                                              f'{date_range(c["dates"]["start"], c["dates"]["end"])}',
                               'descriptionType': 'SeriesInformation', 'lang': lang},
        'geoLocations': [{'geoLocationPlace': c['venue']['as_printed']}],
        'issued': p['dates']['issued'],
        'lang': lang,
    }


def conference_doi(conference_record, paper_records=()):
    c, p = conference_record['conference'], conference_record['proceedings']
    s = shared(conference_record)
    affiliations = {a['id']: a for a in conference_record.get('affiliations', [])}
    editors = [person(e, affiliations) for e in p['editors']]
    hosts = []
    for ref in c.get('hosts', []):
        a = affiliations[ref]
        hosts.append({'name': a['name'], 'nameType': 'Organizational', 'contributorType': 'HostingInstitution',
                      'nameIdentifiers': [{'nameIdentifier': a['ror'], 'nameIdentifierScheme': 'ROR',
                                           'schemeUri': 'https://ror.org'}] if 'ror' in a else []})
    related = [{'relatedIdentifier': p['issn'], 'relatedIdentifierType': 'ISSN', 'relationType': 'IsPartOf'}] \
        if 'issn' in p else []
    related += [{'relatedIdentifier': r['publication']['doi'], 'relatedIdentifierType': 'DOI', 'relationType': 'HasPart'}
                for r in paper_records if r['publication']['status'] == 'published' and 'doi' in r['publication']]
    attributes = {
        'doi': p['doi'],
        'url': p['landing_page'],
        'types': {'resourceTypeGeneral': 'ConferenceProceeding', 'resourceType': 'Conference proceedings'},
        'creators': editors,
        'titles': [{'title': p['title'], 'lang': s['lang']}],
        'publisher': s['publisher'],
        'publicationYear': s['issued'][:4],
        'subjects': s['subjects'],
        'contributors': [{**e, 'contributorType': 'Editor'} for e in editors] + hosts,
        'dates': [{'date': s['issued'], 'dateType': 'Issued'}, s['conference_dates']],
        'language': s['lang'],
        'identifiers': [{'identifier': p['isbn'], 'identifierType': 'ISBN'}] if 'isbn' in p else [],
        'relatedIdentifiers': related,
        'relatedItems': [],
        'sizes': [f'{p["pages"]} pages'] if 'pages' in p else [],
        'formats': sorted({f['media_type'] for f in p.get('files', []) if f['role'] == 'volume'}),
        'rightsList': rights(p['license']),
        'descriptions': [s['series_information']],
        'geoLocations': s['geoLocations'],
        'fundingReferences': [],
        'schemaVersion': SCHEMA_VERSION,
    }
    return payload(attributes)


def paper_doi(record, conference_record):
    c, p, pub = conference_record['conference'], conference_record['proceedings'], record['publication']
    s = shared(conference_record)
    lang = record.get('language', s['lang'])
    affiliations = {a['id']: a for a in record['affiliations']}
    dates = [{'date': pub['dates']['issued'], 'dateType': 'Issued'}]
    dates += [{'date': pub['dates'][k], 'dateType': t} for k, t in
              (('received', 'Submitted'), ('accepted', 'Accepted'), ('revised', 'Updated')) if k in pub['dates']]
    dates.append(s['conference_dates'])
    related = []
    if 'doi' in p:
        related.append({'relatedIdentifier': p['doi'], 'relatedIdentifierType': 'DOI', 'relationType': 'IsPartOf'})
    if 'isbn' in p:
        related.append({'relatedIdentifier': p['isbn'], 'relatedIdentifierType': 'ISBN', 'relationType': 'IsPartOf'})
    if 'issn' in p:
        related.append({'relatedIdentifier': p['issn'], 'relatedIdentifierType': 'ISSN', 'relationType': 'IsPartOf'})
    related += [{'relatedIdentifier': r['doi'], 'relatedIdentifierType': 'DOI', 'relationType': 'Cites'}
                for r in record.get('cites', []) if 'doi' in r]
    item = {
        'relationType': 'IsPublishedIn',
        'relatedItemType': 'ConferenceProceeding',
        'titles': [{'title': p['title']}],
        'publicationYear': p['dates']['issued'][:4],
        'publisher': s['publisher']['name'],
        'contributors': [{'name': f'{e["family_name"]}, {e["given_name"]}', 'nameType': 'Personal',
                          'givenName': e['given_name'], 'familyName': e['family_name'], 'contributorType': 'Editor'}
                         for e in p['editors']],
    }
    if 'doi' in p or 'isbn' in p:
        item['relatedItemIdentifier'] = {'relatedItemIdentifier': p.get('doi', p.get('isbn')),
                                         'relatedItemIdentifierType': 'DOI' if 'doi' in p else 'ISBN'}
    if 'pages' in pub:
        item['firstPage'], item['lastPage'] = str(pub['pages']['first']), str(pub['pages']['last'])
    subjects = list(s['subjects'])
    subjects += [{'subject': k, 'lang': lang} for k in record.get('keywords', [])]
    subjects += [{'subject': record['classification'][k], 'lang': lang}
                 for k in ('track', 'subtrack') if k in record.get('classification', {})]
    attributes = {
        'doi': pub['doi'],
        'url': pub['landing_page'],
        'types': {'resourceTypeGeneral': 'ConferencePaper', 'resourceType': 'Conference paper'},
        'creators': [person(a, affiliations) for a in record['authors']],
        'titles': [{'title': record['title'], 'lang': lang}],
        'publisher': s['publisher'],
        'publicationYear': pub['dates']['issued'][:4],
        'subjects': subjects,
        'contributors': [],
        'dates': dates,
        'language': lang,
        'identifiers': [],
        'relatedIdentifiers': related,
        'relatedItems': [item],
        'sizes': [f'{pub["pages"]["last"] - pub["pages"]["first"] + 1} pages'] if 'pages' in pub else [],
        'formats': sorted({f['media_type'] for f in pub.get('files', []) if f['role'] == 'paper'}),
        'rightsList': rights(pub['license']),
        'descriptions': ([{'description': record['abstract'], 'descriptionType': 'Abstract', 'lang': lang}]
                         if 'abstract' in record else []) + [s['series_information']],
        'geoLocations': s['geoLocations'],
        'fundingReferences': [funding_reference(f) for f in record.get('funders', [])],
        'schemaVersion': SCHEMA_VERSION,
    }
    return payload(attributes)


def funding_reference(f):
    ref = {'funderName': f['name']}
    if 'ror' in f:
        ref.update(funderIdentifier=f['ror'], funderIdentifierType='ROR')
    elif 'crossref_funder_id' in f:
        ref.update(funderIdentifier=f['crossref_funder_id'], funderIdentifierType='Crossref Funder ID')
    if 'award_number' in f:
        ref['awardNumber'] = f['award_number']
    if 'award_title' in f:
        ref['awardTitle'] = f['award_title']
    return ref


def payload(attributes):
    return {'data': {'type': 'dois', 'id': attributes['doi'], 'attributes': attributes}}


# ---------------------------------------------------------------------------------------------
# Checks, for generated payloads and for records downloaded from DataCite

ISO_DATE = re.compile(r'^\d{4}(-\d{2}(-\d{2})?)?(/\d{4}(-\d{2}(-\d{2})?)?)?$')
JACOW_ID_VALUE = re.compile(r'^http://jacow\.org/JACoW-\d{8}$')
ORCID_VALUE = re.compile(r'^https://orcid\.org/\d{4}-\d{4}-\d{4}-\d{3}[\dX]$')


def lint(attributes):
    """The rules of docs/specs/datacite.md that can be checked on the DataCite record alone."""
    a = attributes
    general = (a.get('types') or {}).get('resourceTypeGeneral')
    # JPSP and MEOW until 2024 wrote the type the other way round (Text, ConferencePaper)
    paper = 'ConferencePaper' in (general, (a.get('types') or {}).get('resourceType'))
    for name in ('doi', 'creators', 'titles', 'publisher', 'publicationYear', 'url'):
        if not a.get(name):
            yield f'{name} is missing'
    if general not in ('ConferencePaper', 'ConferenceProceeding'):
        yield f'types.resourceTypeGeneral is {general!r}, not ConferencePaper or ConferenceProceeding'
    if (a.get('types') or {}).get('resourceType') in ('Text', 'ConferencePaper', 'ConferenceProceeding', None):
        yield 'types.resourceType must name the type in words ("Conference paper", "Conference proceedings")'
    publisher = a.get('publisher')
    if (publisher.get('name') if isinstance(publisher, dict) else publisher) != 'JACoW Publishing':
        yield f'publisher is {publisher!r}, not JACoW Publishing'
    for role, people in (('creators', a.get('creators') or []), ('contributors', a.get('contributors') or [])):
        for i, c in enumerate(people):
            where = f'{role}/{i}'
            if c.get('nameType') == 'Organizational':
                continue
            if c.get('nameType') != 'Personal' or not c.get('givenName') or not c.get('familyName'):
                yield f'{where}: nameType Personal, givenName and familyName are needed'
            elif c.get('name') != f'{c["familyName"]}, {c["givenName"]}':
                yield f'{where}: name {c.get("name")!r} must be "Family, Given"'
            if role == 'creators' and not c.get('affiliation'):
                yield f'{where}: no affiliation'
            for n in c.get('nameIdentifiers') or []:
                value, scheme = str(n.get('nameIdentifier') or ''), n.get('nameIdentifierScheme')
                if scheme == 'JACoW-ID' and not JACOW_ID_VALUE.match(value):
                    yield f'{where}: JACoW-ID {value!r} is not an SPMS ID (http://jacow.org/JACoW-<8 digits>)'
                elif scheme == 'ORCID' and not ORCID_VALUE.match(value):
                    yield f'{where}: ORCID {value!r} is not an ORCID iD URL'
            if paper and role == 'contributors' and c.get('contributorType') == 'Editor':
                yield f'{where}: the proceedings editors belong in relatedItems, not in the paper\'s contributors'
    issued = [d for d in a.get('dates') or [] if d.get('dateType') == 'Issued']
    for d in a.get('dates') or []:
        if not ISO_DATE.match(str(d.get('date'))):
            yield f'dates: {d.get("dateType")} {d.get("date")!r} is not an ISO 8601 date'
        if d.get('dateType') == 'Valid':
            yield 'dates: Valid is a validity period; the revision date is Updated'
    if not issued:
        yield 'dates: no Issued date'
    elif str(a.get('publicationYear')) != str(issued[0].get('date'))[:4]:
        yield f'publicationYear {a.get("publicationYear")} is not the year of the Issued date {issued[0].get("date")}'
    if not any(d.get('dateInformation') == 'Conference dates' for d in a.get('dates') or []):
        yield 'dates: no conference dates'
    if not a.get('geoLocations'):
        yield 'geoLocations: no venue'
    for s in a.get('sizes') or []:
        if re.match(r'^\d+-\d+ pages$', s):
            yield f'sizes: {s!r} is a page range, not a number of pages'
    for f in a.get('formats') or []:
        if '/' not in f:
            yield f'formats: {f!r} is not a media type'
    for r in a.get('rightsList') or []:
        if not r.get('rightsIdentifier') or r.get('rightsIdentifierScheme') != 'SPDX':
            yield f'rightsList: {r.get("rights")!r} has no SPDX identifier'
    if not a.get('rightsList'):
        yield 'rightsList is empty'
    for i in a.get('identifiers') or []:
        if i.get('identifierType') == 'DOI':
            yield 'identifiers: the DOI is repeated as an alternate identifier'
    related = a.get('relatedIdentifiers') or []
    for r in related:
        if not str(r.get('relatedIdentifier') or '').strip('"'):
            yield f'relatedIdentifiers: empty {r.get("relatedIdentifierType")}'
    if paper:
        if not any(i.get('relationType') == 'IsPublishedIn' for i in a.get('relatedItems') or []):
            yield 'relatedItems: no IsPublishedIn item for the proceedings'
    elif any(r.get('relatedIdentifierType') == 'ISBN' for r in related):
        yield 'relatedIdentifiers: the ISBN identifies the volume itself, so it is an alternate identifier'


# ---------------------------------------------------------------------------------------------

def generate(paths):
    records = [json.loads(Path(p).read_text()) for p in paths]
    for path, record in zip(paths, records):
        if errors := validate(record):
            raise SystemExit(f'{path}: not a valid record:\n  ' + '\n  '.join(errors))
    conferences = [r for r in records if kind(r) == 'conference']
    papers = [r for r in records if kind(r) == 'paper']
    if len(conferences) != 1:
        raise SystemExit('give exactly one conference record')
    conference = conferences[0]
    if not conference['proceedings'].get('dates', {}).get('issued'):
        raise SystemExit('the proceedings have no issue date: DOIs are generated for published proceedings')
    out = []
    if 'doi' in conference['proceedings']:
        out.append(conference_doi(conference, papers))
    for paper in papers:
        if paper['conference']['id'] != conference['record']['id']:
            raise SystemExit(f'{paper["record"]["id"]} is not a paper of {conference["record"]["id"]}')
        if paper['publication']['status'] == 'published' and 'doi' in paper['publication']:
            out.append(paper_doi(paper, conference))
    for p in out:
        for problem in lint(p['data']['attributes']):
            raise SystemExit(f'{p["data"]["id"]}: generated metadata breaks a rule: {problem}')
    return out


def main(argv):
    if argv[:1] == ['--lint']:
        failed = 0
        for path in argv[1:]:
            data = json.loads(Path(path).read_text())
            data = data.get('data', data)
            problems = list(lint(data['attributes']))
            print(f'{"FAIL" if problems else "ok  "} {data.get("id", path)}')
            for problem in problems:
                print(f'     {problem}')
            failed += bool(problems)
        return 1 if failed else 0
    out_dir = None
    if argv[:1] == ['--out']:
        out_dir, argv = Path(argv[1]), argv[2:]
    payloads = generate(argv)
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        for p in payloads:
            (out_dir / f'{p["data"]["id"].split("/", 1)[1]}.json').write_text(
                json.dumps(p, indent=2, ensure_ascii=False) + '\n')
    else:
        print(json.dumps(payloads, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
