#!/usr/bin/env python3
"""Reference exports from JACoW records: the reference text, the reference XML for the XSLT
templates, CSL-JSON, and a check of a set of templates against them.

    python tools/references.py conference.json paper.json ...            # text and CSL-JSON
    python tools/references.py --status unpublished conference.json paper.json
    python tools/references.py --xslt DIR conference.json paper.json      # run the templates in DIR
    python tools/references.py --check DIR conference.json paper.json ... # check them
    python tools/references.py --verify DIR                               # only their SHA256SUMS

The shared templates are in docs/reference-templates/<version>/xslt/ (published on the specs site
at /reference-templates/<version>/xslt/); --check also verifies their SHA256SUMS file.

The reference text is the JACoW style for a paper in JACoW proceedings (docs/specs/reference-exports.md);
reference_text() is its definition in code. --xslt and --check need lxml. --check renders every
paper in every status that applies, and checks that the Word and LaTeX outputs read as the
reference text, that the RIS, EndNote and BibTeX outputs are well formed, and that BibTeX and
LaTeX use the same key, folded as the rule says for every letter it folds; and that the forms
that aren't in the proceedings carry nothing of the proceedings (title, ISBN, publisher, pages,
DOI, editors).
"""

import html
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import load, published_name  # noqa: E402

MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
STATUSES = ('in_proceedings', 'unpublished', 'to_be_published', 'conference')
ENDINGS = {'unpublished': 'unpublished', 'to_be_published': 'to be published', 'conference': 'this conference'}
FORMATS = ('word', 'latex', 'bibtex', 'ris', 'endnote')


# ---------------------------------------------------------------------------------------------
# From the records

def status_of(paper):
    """The reference status for the proceedings site the record belongs to."""
    return {'published': 'in_proceedings', 'withdrawn': 'in_proceedings', 'unpublished': 'unpublished',
            'in_preparation': 'to_be_published'}[paper['publication']['status']]


def in_proceedings(paper):
    return paper['publication']['status'] in ('published', 'withdrawn')


def reference_initials(author):
    """The initials in the reference: those printed on the paper where the author chose initials
    (the rule, hyphenated, the author's own, or SPMS's curated ones); the author's own initials
    where they chose the full name but set them; by the rule otherwise."""
    name = author['published_name']
    family = ' '.join(author['family_name'].split())
    if name['given'] == 'initials' and name['as_printed'].endswith(family):
        return name['as_printed'][:-len(family)].strip()
    if 'custom_initials' in name:
        return name['custom_initials']
    return published_name(author['given_name'], '', 'initials').strip()


def month(conference):
    return MONTHS[int(conference['conference']['dates']['start'][5:7]) - 1]


def acronym(conference, typographic=True):
    a = conference['conference']['acronym']
    return a.replace("'", '’') if typographic else a


# Folding the citation key to ASCII. Letters written as two (ß -> ss) first, then every Latin
# letter with diacritics to its base letter (its Unicode decomposition without the marks), and
# the letters that have none (ø, ł, đ, ...). The templates carry the same tables, as literals:
# --check runs every letter of them through the templates.
EXPAND = {'ß': 'ss', 'ẞ': 'SS', 'æ': 'ae', 'Æ': 'AE', 'œ': 'oe', 'Œ': 'OE', 'þ': 'th', 'Þ': 'TH',
          'ĳ': 'ij', 'Ĳ': 'IJ'}
STROKES = {'ø': 'o', 'Ø': 'O', 'ł': 'l', 'Ł': 'L', 'đ': 'd', 'Đ': 'D', 'ð': 'd', 'Ð': 'D', 'ı': 'i',
           'ħ': 'h', 'Ħ': 'H', 'ŋ': 'n', 'Ŋ': 'N', 'ŧ': 't', 'Ŧ': 'T', 'ƀ': 'b', 'ɨ': 'i', 'Ɨ': 'I'}


def _fold_table():
    pairs = dict(STROKES)
    for cp in [*range(0xC0, 0x250), *range(0x1E00, 0x1F00)]:
        ch = chr(cp)
        if ch in EXPAND or ch in pairs:
            continue
        base = ''.join(c for c in unicodedata.normalize('NFD', ch) if not unicodedata.combining(c))
        if len(base) == 1 and base.isascii() and base.isalpha():
            pairs[ch] = base
    return ''.join(pairs), ''.join(pairs.values())


FOLD_FROM, FOLD_TO = _fold_table()
FOLD = str.maketrans(FOLD_FROM, FOLD_TO)
KEY_CHARS = 'abcdefghijklmnopqrstuvwxyz0123456789-'


def key_name(family):
    """A family name as it is in the citation key."""
    for a, b in EXPAND.items():
        family = family.replace(a, b)
    family = '-'.join(family.translate(FOLD).lower().split())
    return ''.join(c for c in family if c in KEY_CHARS)


def bibtex_key(paper, conference, family=None):
    """First author's family name, folded to ASCII (other characters dropped), a colon, the
    conference ID and a hyphen and the paper code, all in lower case; without the name and the
    colon where nothing of the name is left (a name in another script)."""
    name = key_name(paper['authors'][0]['family_name'] if family is None else family)
    code = f'{conference["record"]["id"].lower()}-{paper["code"].lower()}'
    return f'{name}:{code}' if name else code


# ---------------------------------------------------------------------------------------------
# The reference text

def reference_text(paper, conference, status=None):
    """The JACoW reference to a paper, as plain Unicode text."""
    status = status or status_of(paper)
    names = [f'{reference_initials(a)} {" ".join(a["family_name"].split())}'.strip() for a in paper['authors']]
    if len(names) > 6:
        authors = f'{names[0]} et al.'
    elif len(names) == 2:
        authors = f'{names[0]} and {names[1]}'
    else:
        authors = ', '.join(names[:-1]) + (', and ' if len(names) > 2 else '') + names[-1]
    c = conference['conference']
    m = month(conference)
    text = f'{authors}, “{" ".join(paper["title"].split())}”, '
    text += f'in Proc. {acronym(conference)}' if status == 'in_proceedings' else f'presented at {acronym(conference)}'
    text += f', {c["venue"]["as_printed"]}, {m}{"" if m == "May" else "."} {c["dates"]["start"][:4]}'
    pub = paper['publication']
    doi = pub.get('doi') if status == 'in_proceedings' else None
    if status == 'in_proceedings':
        if 'pages' in pub:
            first, last = pub['pages']['first'], pub['pages']['last']
            text += f', pp. {first}–{last}' if last > first else f', p. {first}'
        if not doi:
            text += f', paper {paper["code"]}'
        text += '.'
    else:
        text += f', paper {paper["code"]}, {ENDINGS[status]}.'
    if doi:
        text += f' doi:{doi}'
    return text


# ---------------------------------------------------------------------------------------------
# The reference XML (the input of the XSLT templates; MEOW's, extended)

def reference_xml(paper, conference, status=None):
    status = status or status_of(paper)
    c, p, pub = conference['conference'], conference['proceedings'], paper['publication']
    root = ET.Element('reference')

    def add(parent, tag, value=None, **attrs):
        e = ET.SubElement(parent, tag, {k: str(v) for k, v in attrs.items()})
        if value is not None:
            e.text = str(value)
        return e

    add(root, 'publisher', p['publishers'][0]['name'])
    add(root, 'publisher-venue', p['publishers'][0]['place'])
    publishers = add(root, 'publishers')
    for x in p['publishers']:
        add(publishers, 'publisher', name=x['name'], place=x['place'])
    add(root, 'language', {'en': 'English'}.get(paper.get('language', 'en'), paper.get('language')))
    conf = add(root, 'conference')
    add(conf, 'code', conference['record']['id'].lower())
    add(conf, 'booktitle-short', c['acronym'])
    add(conf, 'booktitle-long', p['title'])
    add(conf, 'series', c['series']['name'])
    add(conf, 'series-number', c['series'].get('number', ''))
    add(conf, 'venue', c['venue']['as_printed'])
    add(conf, 'start-date', c['dates']['start'])
    add(conf, 'end-date', c['dates']['end'])
    add(conf, 'year', c['dates']['start'][:4])
    add(conf, 'month', month(conference))
    if 'issn' in p:
        add(conf, 'issn', p['issn'])
    add(conf, 'isbn', p.get('isbn', ''))
    if 'doi' in p:
        add(conf, 'doi', p['doi'])
    contribution = add(root, 'contribution')
    add(contribution, 'status', status)
    add(contribution, 'paper-code', paper['code'])
    authors = add(contribution, 'authors-list')
    for a in paper['authors']:
        e = add(authors, 'author')
        add(e, 'first-name', a['given_name'])
        add(e, 'last-name', a['family_name'])
        add(e, 'initials', reference_initials(a))
    editors = add(contribution, 'editors-list')
    for ed in p['editors']:
        e = add(editors, 'editor')
        add(e, 'first-name', ed['given_name'])
        add(e, 'last-name', ed['family_name'])
        add(e, 'initials', published_name(ed['given_name'], '', 'initials').strip())
    add(contribution, 'title', ' '.join(paper['title'].split()))
    add(contribution, 'abstract', paper.get('abstract', ''))
    pages = add(contribution, 'pages')
    if status == 'in_proceedings' and 'pages' in pub:
        add(pages, 'start-page', pub['pages']['first'])
        add(pages, 'end-page', pub['pages']['last'])
        add(pages, 'number', pub['pages']['last'] - pub['pages']['first'] + 1)
    else:
        add(pages, 'start-page', 0)
        add(pages, 'number', 0)
    add(contribution, 'url', pub.get('landing_page', ''))
    add(contribution, 'doi', pub.get('doi', '') if status == 'in_proceedings' else '')
    keywords = add(contribution, 'keywords')
    for k in paper.get('keywords', []):
        add(keywords, 'keyword', k)
    return ET.tostring(root, encoding='unicode')


# ---------------------------------------------------------------------------------------------
# CSL-JSON

def csl_json(paper, conference, status=None):
    status = status or status_of(paper)
    c, p, pub = conference['conference'], conference['proceedings'], paper['publication']
    item = {
        'id': f'{conference["record"]["id"]}-{paper["code"]}',
        'type': 'paper-conference' if status == 'in_proceedings' else 'speech',
        'title': ' '.join(paper['title'].split()),
        'author': [{'given': a['given_name'], 'family': a['family_name']} for a in paper['authors']],
        'event-title': acronym(conference),
        'event-place': c['venue']['as_printed'],
        'event-date': {'date-parts': [[int(x) for x in c['dates']['start'].split('-')],
                                      [int(x) for x in c['dates']['end'].split('-')]]},
        'number': paper['code'],
        'language': paper.get('language', 'en'),
    }
    if 'abstract' in paper:
        item['abstract'] = paper['abstract']
    if paper.get('keywords'):
        item['keyword'] = ', '.join(paper['keywords'])
    if status == 'in_proceedings':
        item.update({
            'container-title': p['title'],
            'container-title-short': f'Proc. {acronym(conference)}',
            'collection-title': c['series']['name'],
            'editor': [{'given': e['given_name'], 'family': e['family_name']} for e in p['editors']],
            # one publisher only: JACoW Publishing, the first
            'publisher': p['publishers'][0]['name'],
            'publisher-place': p['publishers'][0]['place'],
            'issued': {'date-parts': [[int(x) for x in pub['dates']['issued'].split('-')]]},
        })
        if 'number' in c['series']:
            item['collection-number'] = c['series']['number']
        if 'pages' in pub:
            first, last = pub['pages']['first'], pub['pages']['last']
            item['page'] = f'{first}-{last}' if last > first else str(first)
        for key, value in (('DOI', pub.get('doi')), ('URL', pub.get('landing_page')),
                           ('ISBN', p.get('isbn')), ('ISSN', p.get('issn'))):
            if value:
                item[key] = value
    else:
        item['status'] = ENDINGS[status]
    return item


# ---------------------------------------------------------------------------------------------
# Running and checking XSLT templates

def checksums(directory):
    """Problems with the SHA256SUMS file of a published template set, if it has one."""
    import hashlib
    sums = Path(directory) / 'SHA256SUMS'
    if not sums.exists():
        return []
    listed = dict(reversed(line.split(maxsplit=1)) for line in sums.read_text().splitlines() if line.strip())
    problems = []
    for f in FORMATS:
        name = f'{f}.xml'
        actual = hashlib.sha256((Path(directory) / name).read_bytes()).hexdigest()
        if listed.get(name) != actual:
            problems.append(f'SHA256SUMS: {name} is not listed with its current checksum ({actual})')
    return problems


def transforms(directory):
    from lxml import etree
    return {f: etree.XSLT(etree.parse(str(Path(directory) / f'{f}.xml'))) for f in FORMATS}


def render(templates, xml):
    from lxml import etree
    doc = etree.fromstring(xml.encode())
    return {f: str(t(doc)) for f, t in templates.items()}


def plain_word(out):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', '', out)).split())


def plain_latex(out):
    body = re.sub(r'^%\\cite\{[^}]*\}\s*\\bibitem\{[^}]*\}', '', out.strip())
    body = body.replace('``', '“').replace("''", '”').replace('--', '–')
    body = re.sub(r'\\doi\{([^}]*)\}', r'doi:\1', body)
    body = re.sub(r'\\emph\{([^}]*)\}', r'\1', body)
    for macro, char in (('textasciicircum', '^'), ('textasciitilde', '~'), ('textbackslash', '\\')):
        body = body.replace(f'\\{macro}{{}}', char)
    body = re.sub(r'\\([&%$#_{}])', r'\1', body)
    return ' '.join(body.split()).replace("'", '’')


# What the forms that aren't in the proceedings must not carry
NOT_PUBLISHED = {
    'bibtex': re.compile(r'^\s*(booktitle|pages|publisher|address|isbn|issn|doi|series|number) =', re.M),
    'ris': re.compile(r'^(T2|J2|SN|PB|ED|SP|EP|DO)  - ', re.M),
    'endnote': re.compile(r'<(isbn|issn|publisher|pub-location|pages|electronic-resource-num)>|>Proc\. '),
}


def check_keys(templates, paper, conference):
    """The citation key of every letter the rule folds, and of a name in another script."""
    problems = []
    for family in (FOLD_FROM, ''.join(EXPAND), 'Ştefănescu Nguyễn', '王'):
        xml = reference_xml(paper, conference, 'unpublished')
        xml = xml.replace(f'<last-name>{html.escape(paper["authors"][0]["family_name"], quote=False)}</last-name>',
                          f'<last-name>{family}</last-name>', 1)
        out = render({f: templates[f] for f in ('bibtex', 'latex')}, xml)
        key = bibtex_key(paper, conference, family)
        if not out['bibtex'].split('{', 1)[1].startswith(key + ','):
            problems.append(f'bibtex: the key of {family[:20]!r}... is {out["bibtex"].split("{", 1)[1].split(",")[0]!r}, not {key!r}')
        if f'\\bibitem{{{key}}}' not in out['latex']:
            problems.append(f'latex: the \\bibitem key of {family[:20]!r}... is not {key!r}')
    return problems


def check(templates, paper, conference):
    statuses = ['in_proceedings'] if in_proceedings(paper) else []
    statuses += ['unpublished', 'to_be_published', 'conference']
    problems = []
    for status in statuses:
        expected = reference_text(paper, conference, status)
        out = render(templates, reference_xml(paper, conference, status))
        where = f'{paper["record"]["id"]} ({status})'
        if (got := plain_word(out['word'])) != expected:
            problems.append(f'{where} word:\n       got      {got}\n       expected {expected}')
        if (got := plain_latex(out['latex'])) != expected:
            problems.append(f'{where} latex:\n       got      {got}\n       expected {expected}')
        bad = [line for line in out['ris'].splitlines()
               if line and not re.match(r'^[A-Z][A-Z0-9]  - \S', line) and line.rstrip() != 'ER  -']
        if bad or not out['ris'].rstrip().endswith('ER  -'):
            problems.append(f'{where} ris: malformed lines {bad[:3]}')
        initials = {f'{reference_initials(a)}' for a in paper['authors']}
        for line in out['ris'].splitlines():
            if line.startswith('AU  - ') and line.split(', ', 1)[-1] not in initials:
                problems.append(f'{where} ris: {line!r} has other initials than the reference')
        try:
            ET.fromstring(out['endnote'])
        except ET.ParseError as e:
            problems.append(f'{where} endnote: not well-formed XML ({e})')
        depth = 0
        for ch in out['bibtex']:
            depth += {'{': 1, '}': -1}.get(ch, 0)
            if depth < 0:
                break
        if depth:
            problems.append(f'{where} bibtex: unbalanced braces')
        key = bibtex_key(paper, conference)
        if not out['bibtex'].split('{', 1)[1].startswith(key + ','):
            problems.append(f'{where} bibtex: key is not {key}')
        if f'\\bibitem{{{key}}}' not in out['latex']:
            problems.append(f'{where} latex: \\bibitem key is not {key}')
        if status != 'in_proceedings':
            for f, pattern in NOT_PUBLISHED.items():
                if m := pattern.search(out[f]):
                    problems.append(f'{where} {f}: {m.group(0).strip()!r} in a reference that isn\'t in the proceedings')
        elif (pages := paper['publication'].get('pages')) and pages['first'] == pages['last'] \
                and f'{pages["first"]}-{pages["last"]}' in out['endnote']:
            problems.append(f'{where} endnote: one page given as a range')
    return problems


# ---------------------------------------------------------------------------------------------

def main(argv):
    if argv[:1] == ['--verify']:
        problems = [p for d in argv[1:] for p in checksums(d)]
        for d in argv[1:]:
            if not (Path(d) / 'SHA256SUMS').exists():
                problems.append(f'{d}: no SHA256SUMS')
        for problem in problems:
            print(f'FAIL {problem}')
        return 1 if problems else 0
    status = xslt = check_dir = None
    while argv and argv[0].startswith('--'):
        opt, value, argv = argv[0], argv[1], argv[2:]
        if opt == '--status':
            if value not in STATUSES:
                raise SystemExit(f'--status is one of {", ".join(STATUSES)}')
            status = value
        elif opt == '--xslt':
            xslt = value
        elif opt == '--check':
            check_dir = value
        else:
            raise SystemExit(f'unknown option {opt}')
    conference, papers = load(argv)
    if check_dir:
        templates = transforms(check_dir)
        failed = 0
        for problem in checksums(check_dir) + (check_keys(templates, papers[0], conference) if papers else []):
            print(f'FAIL {problem}')
            failed += 1
        for paper in papers:
            problems = check(templates, paper, conference)
            print(f'{"FAIL" if problems else "ok  "} {paper["record"]["id"]}')
            for problem in problems:
                print(f'     {problem}')
            failed += bool(problems)
        return 1 if failed else 0
    templates = transforms(xslt) if xslt else None
    for paper in papers:
        print(f'== {paper["record"]["id"]} ({status or status_of(paper)})')
        print(reference_text(paper, conference, status))
        if templates:
            for f, out in render(templates, reference_xml(paper, conference, status)).items():
                print(f'-- {f}\n{out.strip()}')
        else:
            print(json.dumps(csl_json(paper, conference, status), indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
