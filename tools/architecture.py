#!/usr/bin/env python3
"""The architecture diagram of docs/architecture.md, as SVG.

    python tools/architecture.py > docs/assets/architecture.svg

The layout is by hand: each box has its column and y position, each arrow its path. A line or
arrow belongs to both views, or only to 'today' or 'target'; boxes flagged 'new' don't exist
today and are faded in that view. docs/assets/architecture.css styles it and switches the views.
tools/check.sh checks that the SVG is up to date.
"""
import sys
from html import escape

COLS = {1: 10, 2: 230, 2.5: 242, 3: 450, 4: 670, 5: 890}
W = 200
HEADERS = ["Where it's entered", 'What builds it', 'The records', "What's generated", 'Who reads it']

# id, col, y, h, kind, title, lines [(text, cls, mode)], href, flags
# mode: both | today | target.  flags: 'new' = doesn't exist today (faded in the Today view)
NODES = [
    ('ext', 1, 40, 44, 'ext', 'ORCID · ROR · funder IDs', [('external registries', 's', 'both')], None, ''),
    ('plugin', 1, 104, 64, 'src', 'Indico JACoW plugin', [
        ('ORCID iDs, ROR affiliations', 's', 'both'),
        ('+ own initials, funders', 's', 'target'),
        ('no initials or funder fields', 'd', 'today')], None, ''),
    ('indico', 1, 188, 64, 'src', 'Indico', [
        ('events, papers, authors', 's', 'both'),
        ('typed once, by who knows it', 's', 'both')], None, ''),
    ('jict', 1, 272, 64, 'src', 'JICT', [
        ('poster police: who presented', 's', 'both'),
        ('attendance in its own field', 's', 'target'),
        ('only as CAT_publish = No', 'd', 'today')], None, ''),
    ('spms', 1, 440, 54, 'src', 'SPMS exports (JPSP)', [('conferences until 2022', 's', 'both')], None, ''),

    ('purr', 2.5, 198, 56, 'build', 'PURR', [
        ('structured settings', 's', 'target'),
        ('free-text settings', 'd', 'today')], None, ''),
    ('meow', 2.5, 300, 90, 'build', 'MEOW', [
        ('writes the records, then', 's', 'target'),
        ('the site and DOIs from them', 's', 'target'),
        ('builds site and DOIs', 's', 'today'),
        ('straight from PURR’s data', 's', 'today')], None, ''),
    ('conv', 2, 440, 54, 'build', 'SPMS converter', [('records for past conferences', 's', 'both')], None, 'new'),

    ('conf', 3, 104, 64, 'rec', 'Conference record', [
        ('meta/conference.json', 'm', 'both'),
        ('✓ validate.py', 'c', 'target')], 'specs/conference-record.md', 'new'),
    ('paper', 3, 184, 64, 'rec', 'Paper records', [
        ('meta/<code>.json', 'm', 'both'),
        ('✓ validate.py', 'c', 'target')], 'specs/paper-record.md', 'new'),
    ('archive', 3, 264, 46, 'rec', 'Archive', [('object storage, every version', 's', 'both')],
     'specs/paper-record.md#storage', 'new'),
    ('tpl', 3, 362, 64, 'rec', 'Shared XSLT templates', [
        ('versioned on this site', 's', 'both'),
        ('✓ references.py --check', 'c', 'target'),
        ('not used by MEOW yet', 'd', 'today')], 'specs/reference-exports.md#shared-templates', ''),
    ('backfill', 3, 440, 54, 'build', 'DOI back-fill', [('corrects registered DOIs', 's', 'both')],
     'specs/datacite.md', 'new'),

    ('datacite', 4, 104, 72, 'out', 'DataCite metadata', [
        ('conference DOI and paper DOIs', 's', 'both'),
        ('✓ datacite.py --lint', 'c', 'target'),
        ('email-derived author IDs', 'd', 'today')], 'specs/datacite.md', ''),
    ('landing', 4, 196, 72, 'out', 'Landing pages', [
        ('Highwire and Dublin Core tags', 's', 'both'),
        ('✓ landing.py --lint', 'c', 'target'),
        ('no tags; an email address', 'd', 'today')], 'specs/landing-metadata.md', ''),
    ('refs', 4, 288, 88, 'out', 'Reference exports', [
        ('Word, LaTeX, BibTeX, RIS,', 's', 'both'),
        ('EndNote, CSL-JSON', 's', 'target'),
        ('EndNote', 's', 'today'),
        ('MEOW’s own templates', 'd', 'today')], 'specs/reference-exports.md', ''),

    ('doi', 5, 108, 64, 'use', 'DataCite, doi.org', [
        ('DOI resolution', 's', 'both'),
        ('and discovery services', 's', 'both')], None, ''),
    ('scholar', 5, 200, 64, 'use', 'Google Scholar, Zotero', [
        ('index and import papers', 's', 'both'),
        ('from the landing pages', 's', 'both')], None, ''),
    ('authors', 5, 292, 64, 'use', 'Authors', [
        ('cite JACoW papers', 's', 'both'),
        ('in the JACoW reference style', 's', 'both')], None, ''),
    ('refdb', 5, 380, 54, 'use', 'Reference Search Tool', [('would share the templates', 's', 'both')],
     None, 'new'),
]

# d, mode, arrowhead?
EDGES = [
    ('M110,84 V100', 'both', True),
    ('M110,168 V184', 'both', True),
    ('M110,272 V256', 'both', True),
    ('M210,226 H240', 'both', True),
    ('M330,254 V296', 'both', True),
    # MEOW and the converter write the records
    ('M418,345 H440 V136 H446', 'target', True),
    ('M440,216 H446', 'target', True),
    ('M210,467 H226', 'target', True),
    ('M430,467 H440 V345', 'target', False),
    ('M550,248 V260', 'target', True),
    # records -> outputs, through one lane
    ('M650,136 H660 M650,216 H660', 'target', False),
    ('M660,136 V324', 'both', False),
    ('M418,338 H660 V324', 'today', False),
    ('M660,140 H666', 'both', True),
    ('M660,232 H666', 'both', True),
    ('M660,324 H666', 'both', True),
    ('M650,394 H770 V378', 'target', True),
    # back-fill corrects registered DOIs at DataCite
    ('M650,467 H880 V140 H886', 'target', True),
    # outputs -> readers
    ('M870,140 H886', 'both', True),
    ('M870,232 H886', 'both', True),
    ('M870,324 H886', 'both', True),
]


def node(n):
    nid, col, y, h, kind, title, lines, href, flags = n
    x = COLS[col]
    w = 176 if col == 2.5 else W
    cls = f'n {kind}' + (' new' if flags == 'new' else '') + (' link' if href else '')
    out = [f'<g class="{cls}" id="arch-{nid}">']
    if href:
        # to the Markdown file, from docs/: Zensical turns it into the page's URL (and checks it)
        out[0] = f'<a href="{href}" class="{cls}" id="arch-{nid}">'
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>')
    out.append(f'<text class="t" x="{x + 12}" y="{y + 21}">{escape(title)}</text>')
    row = {'both': 0, 'today': 0, 'target': 0}
    for text, tcls, mode in lines:
        # lines of both views come first; each view then stacks its own lines below them
        i = row['both'] + (row[mode] if mode != 'both' else 0)
        ty = y + 38 + 16 * i
        modecls = '' if mode == 'both' else f' {mode}-only'
        out.append(f'<text class="{tcls}{modecls}" x="{x + 12}" y="{ty}">{escape(text)}</text>')
        row[mode] += 1
    out.append('</a>' if href else '</g>')
    return ''.join(out)


def main():
    parts = [
        '<svg class="arch-svg" viewBox="0 0 1100 510" xmlns="http://www.w3.org/2000/svg" role="img" '
        'aria-labelledby="arch-title arch-desc">',
        '<title id="arch-title">JACoW metadata architecture</title>',
        '<desc id="arch-desc">Data entered in Indico (with the JACoW plugin and JICT) or exported from SPMS '
        'is turned into paper and conference records by MEOW or the SPMS converter. DataCite metadata, '
        'landing page tags and reference exports are generated from the records and read by DataCite, '
        'Google Scholar, Zotero and authors. The text below the diagram describes each part.</desc>',
        '<defs><marker id="arch-head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="head"/></marker></defs>',
    ]
    for i, label in enumerate(HEADERS):
        parts.append(f'<text class="h" x="{COLS[i + 1]}" y="22">{escape(label)}</text>')
    parts.append('<rect class="group" x="236" y="180" width="188" height="218" rx="10"/>')
    parts.append('<text class="g" x="246" y="194">CAT</text>')
    for d, mode, head in EDGES:
        cls = 'e' + ('' if mode == 'both' else f' {mode}-only')
        marker = ' marker-end="url(#arch-head)"' if head else ''
        parts.append(f'<path class="{cls}" d="{d}"{marker}/>')
    parts += [node(n) for n in NODES]
    parts.append('</svg>')
    sys.stdout.write('\n'.join(parts) + '\n')


main()
