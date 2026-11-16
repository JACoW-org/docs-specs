#!/usr/bin/env python3
"""Landing page metadata: the Highwire Press and Dublin Core tags of a paper's landing page.

    python tools/landing.py conference.json paper.json           # the <meta> tags of the paper
    python tools/landing.py --lint page.html|URL ...             # check pages against the rules
    python tools/landing.py --lint page.html|URL --records conference.json paper.json
                                                                 # ... and against the records

The tags are those of docs/specs/landing-metadata.md; tags() is their definition in code. --lint
checks what can be checked on a page alone; with --records it also checks that the page has
exactly the tags the records give, in order.
"""

import html
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import load as load_records  # noqa: E402


# ---------------------------------------------------------------------------------------------
# Generation

def scholar_date(date):
    """ISO 8601 (2027-08-16, or 2019-06 from SPMS) to Highwire's 2027/08/16 (2019/06)."""
    return date.replace('-', '/')


def tags(paper, conference):
    """The (name, content) pairs of a paper's landing page, in order."""
    c, p, pub = conference['conference'], conference['proceedings'], paper['publication']
    affiliations = {a['id']: a for a in paper['affiliations']}
    lang = paper.get('language', 'en')
    out = [('citation_title', ' '.join(paper['title'].split()))]
    for a in paper['authors']:
        out.append(('citation_author', f'{a["family_name"]}, {a["given_name"]}'))
        for ref in a['affiliations']:
            out.append(('citation_author_institution', affiliations[ref]['name']))
        if 'orcid' in a:
            out.append(('citation_author_orcid', a['orcid']))
    issued = pub['dates']['issued']
    out += [('citation_publication_date', scholar_date(issued)),
            ('citation_conference_title', p['title']),
            ('citation_publisher', p['publishers'][0]['name'])]
    if 'pages' in pub:
        out += [('citation_firstpage', str(pub['pages']['first'])), ('citation_lastpage', str(pub['pages']['last']))]
    out.append(('citation_doi', pub['doi']))
    for key in ('isbn', 'issn'):
        if key in p:
            out.append((f'citation_{key}', p[key]))
    out += [('citation_keywords', k) for k in paper.get('keywords', [])]
    out.append(('citation_language', lang))
    if 'abstract' in paper:
        out.append(('citation_abstract', ' '.join(paper['abstract'].split())))
    pdf = [f['url'] for f in pub.get('files', []) if f['role'] == 'paper']
    if pdf:
        out.append(('citation_pdf_url', pdf[0]))
    # Dublin Core
    out.append(('DC.title', ' '.join(paper['title'].split())))
    out += [('DC.creator', f'{a["family_name"]}, {a["given_name"]}') for a in paper['authors']]
    out.append(('DCTERMS.issued', issued))
    out += [('DC.publisher', x['name']) for x in p['publishers']]
    out.append(('DC.identifier', f'https://doi.org/{pub["doi"]}'))
    if 'isbn' in p:
        out.append(('DCTERMS.isPartOf', f'urn:ISBN:{p["isbn"]}'))
    out += [('DC.subject', k) for k in paper.get('keywords', [])]
    out.append(('DC.language', lang))
    out.append(('DC.rights', pub['license']['url']))
    if 'pages' in pub:
        out += [('DC.citation.spage', str(pub['pages']['first'])), ('DC.citation.epage', str(pub['pages']['last']))]
    return out


def render(pairs):
    return '\n'.join(f'<meta name="{n}" content="{html.escape(v, quote=True)}">' for n, v in pairs)


# ---------------------------------------------------------------------------------------------
# Checks

class Metas(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.metas, self.title, self._in_title, self.comments = [], '', False, []
        self._in_head, self.has_title = True, False

    def handle_comment(self, data):
        if self._in_head:
            self.comments.append(data)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta' and 'name' in a:
            self.metas.append((a['name'], a.get('content') or ''))
        self._in_title = tag == 'title'
        self.has_title |= tag == 'title'
        if tag == 'body':
            self._in_head = False

    def handle_endtag(self, tag):
        self._in_title = False
        if tag == 'head':
            self._in_head = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


SCHOLAR_DATE = re.compile(r'^\d{4}(/\d{2}(/\d{2})?)?$')
ISO_DATE = re.compile(r'^\d{4}(-\d{2}(-\d{2})?)?$')
EMAIL = re.compile(r'@')
METADATA = re.compile(r'^(citation_|DC\.|DCTERMS\.|DC:|dcterms[:.])')
SCHEMA_LINKS = ('<link rel="schema.DC" href="http://purl.org/dc/elements/1.1/">\n'
                '<link rel="schema.DCTERMS" href="http://purl.org/dc/terms/">')


def lint(page, records=None):
    """Problems with a landing page's metadata; records = (paper, conference) to compare with."""
    parser = Metas()
    parser.feed(page)
    metas = parser.metas
    names = [n for n, _ in metas]
    values = lambda name: [v for n, v in metas if n == name]  # noqa: E731
    problems = []
    for required in ('citation_title', 'citation_author', 'citation_publication_date', 'citation_conference_title',
                     'citation_doi', 'citation_pdf_url', 'DC.title', 'DC.creator', 'DCTERMS.issued', 'DC.identifier'):
        if required not in names:
            problems.append(f'no {required}')
    if 'citation_journal_title' in names:
        problems.append('citation_journal_title on a conference paper (Google Scholar then treats it as a journal article)')
    for n in names:
        if n.startswith('DC:') or n.lower().startswith('dcterms:') or n.startswith('dcterms.'):
            problems.append(f'{n}: Dublin Core names are written DC.<element> or DCTERMS.<term>')
    for n, v in metas:
        if 'meta_' in v or '{{' in v or '}}' in v:
            problems.append(f'{n}: unfilled placeholder {v!r}')
        if EMAIL.search(v) and n != 'citation_abstract':
            problems.append(f'{n}: looks like an email address ({v!r})')
    for comment in parser.comments:
        if EMAIL.search(comment):
            problems.append(f'a comment in the head looks like it has an email address ({comment.strip()[:60]!r})')
    for v in values('citation_publication_date') + values('citation_date'):
        if not SCHOLAR_DATE.match(v):
            problems.append(f'citation_publication_date {v!r} is not YYYY/MM/DD')
    for v in values('DCTERMS.issued') + values('DC.issued'):
        if not ISO_DATE.match(v):
            problems.append(f'DCTERMS.issued {v!r} is not an ISO 8601 date')
    if 'DC.issued' in names:
        problems.append('DC.issued: issued is a DCMI term, DCTERMS.issued, not a DC 1.1 element')
    if 'DC.relation.ispartof' in names:
        problems.append('DC.relation.ispartof: not a DC-HTML name; the volume is DCTERMS.isPartOf')
    for v in values('citation_pdf_url'):
        if not v.startswith('https://'):
            problems.append(f'citation_pdf_url {v!r} is not https')
    if len(values('citation_author')) != len(values('DC.creator')):
        problems.append('citation_author and DC.creator list different numbers of authors')
    if 'citation_author' in names and 'citation_author_institution' not in names:
        problems.append('no citation_author_institution')
    first, last = values('citation_firstpage'), values('citation_lastpage')
    if bool(first) != bool(last):
        problems.append('citation_firstpage without citation_lastpage, or the other way round')
    if records:
        expected = tags(*records)
        metas = [(n, v) for n, v in metas if METADATA.match(n)]
        if metas != expected:
            missing = [f'{n}={v!r}' for n, v in expected if (n, v) not in metas]
            extra = [f'{n}={v!r}' for n, v in metas if (n, v) not in expected]
            problems.append('the tags differ from the records' + (f'; missing {missing[:4]}' if missing else '')
                            + (f'; unexpected {extra[:4]}' if extra else '') + ('' if missing or extra else '; order'))
        if not parser.has_title:
            problems.append('no <title>')
        elif ' '.join(parser.title.split()) != ' '.join(records[0]['title'].split()):
            problems.append(f'<title> {parser.title.strip()!r} is not the paper title')
    return problems


def fetch(source):
    if re.match(r'^https?://', source):
        request = urllib.request.Request(source, headers={'User-Agent': 'jacow-specs landing.py'})
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode('utf-8', 'replace')
    return Path(source).read_text()


# ---------------------------------------------------------------------------------------------

def main(argv):
    if argv[:1] == ['--lint']:
        argv = argv[1:]
        records = None
        if '--records' in argv:
            i = argv.index('--records')
            conference, papers = load_records(argv[i + 1:])
            if len(papers) != 1:
                raise SystemExit('--records takes the conference record and one paper record')
            records, argv = (papers[0], conference), argv[:i]
        failed = 0
        for source in argv:
            problems = lint(fetch(source), records)
            print(f'{"FAIL" if problems else "ok  "} {source}')
            for problem in problems:
                print(f'     {problem}')
            failed += bool(problems)
        return 1 if failed else 0
    conference, papers = load_records(argv)
    for paper in papers:
        if paper['publication']['status'] not in ('published', 'withdrawn'):
            print(f'<!-- {paper["record"]["id"]}: not published, no landing page metadata -->')
            continue
        print(f'<title>{html.escape(" ".join(paper["title"].split()))}</title>')
        print(SCHEMA_LINKS)
        print(render(tags(paper, conference)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
