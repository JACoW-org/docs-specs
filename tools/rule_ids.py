"""The rule IDs of the paper checks specification against Cat Scan's code.

    python3 tools/rule_ids.py [--code DIR ...]

The specification (docs/specs/paper-checks.md) gives every rule an ID and an anchor
(#rule-<ID>); every finding Cat Scan makes names its rule. This lists the IDs the code uses
that the specification doesn't have (an error: exit 1), and the specification's rules that no
code names (for information: rules the class or the template sets, or not checked yet).

The code is read from the checkouts next to this repository unless --code says otherwise:
catscan-checker (Word, the worker, LaTeX against Indico), catscan-latex (the LaTeX checks and the
compile) and catscan-interface (the reports).
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SPEC = HERE / 'docs' / 'specs' / 'paper-checks.md'
CODE = ['catscan-checker', 'catscan-latex', 'catscan-interface']

RE_ANCHOR = re.compile(r'id="rule-([a-z0-9-]+)"')
# where the code names a rule: rule='x', 'rule': 'x', Rule: "x", fix("x", check("x", _fix('x',
# _finding('fix', 'x', finding('x', and the values of the rule tables (… 'x'} or : "x",)
RE_USE = [
    re.compile(r'''\brule\s*[=:]\s*['"]([a-z][a-z0-9-]*)['"]'''),
    re.compile(r'''['"]rule['"]\s*:\s*['"]([a-z][a-z0-9-]*)['"]'''),
    re.compile(r'''\bRule:\s*"([a-z][a-z0-9-]*)"'''),
    re.compile(r'''(?<![A-Za-z_.])(?:fix|check|_fix|finding)\(\s*['"]([a-z][a-z0-9-]*)['"],'''),
    re.compile(r'''_finding\(\s*['"](?:fix|check)['"],\s*['"]([a-z][a-z0-9-]*)['"]'''),
    re.compile(r'''return\s+"([a-z]+-[a-z0-9-]+)"'''),
]
RE_TABLE = re.compile(r'''(?:RULES|Rules)\b[^=]*=\s*(?:map\[string\]string)?\{(.*?)\n\}''', re.S)
RE_VALUE = re.compile(r''':\s*['"]([a-z][a-z0-9]*-[a-z0-9-]+)['"]''')
SOURCES = ('.py', '.go', '.ts', '.tsx')
RE_LITERAL = re.compile(r'''['"]([a-z][a-z0-9-]*)['"]''')


def _is_test(path):
    return path.stem.startswith('test_') or path.stem.endswith('_test') or '.test' in path.name


def spec_ids():
    return set(RE_ANCHOR.findall(SPEC.read_text()))


def code_ids(roots, known=()):
    """{id: [file:line, ...]} of the rules the code names: where it makes a finding with one (an
    unknown ID is an error), and any quoted string that is a known ID (in a table, a tuple, a
    condition), outside the tests."""
    used = {}
    for root in roots:
        for path in sorted(root.rglob('*')):
            if path.suffix not in SOURCES or any(p in path.parts for p in ('node_modules', 'dist', '.git')):
                continue
            text = path.read_text(errors='replace')
            if _is_test(path):
                continue
            for m in RE_LITERAL.finditer(text):
                if m.group(1) in known:
                    line = text.count('\n', 0, m.start()) + 1
                    used.setdefault(m.group(1), []).append(f'{path.relative_to(root.parent)}:{line}')
            for pattern in RE_USE:
                for m in pattern.finditer(text):
                    line = text.count('\n', 0, m.start()) + 1
                    used.setdefault(m.group(1), []).append(f'{path.relative_to(root.parent)}:{line}')
            for table in RE_TABLE.finditer(text):
                for m in RE_VALUE.finditer(table.group(1)):
                    line = text.count('\n', 0, table.start(1) + m.start()) + 1
                    used.setdefault(m.group(1), []).append(f'{path.relative_to(root.parent)}:{line}')
    return used


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--code', nargs='*', type=Path, default=[HERE.parent / c for c in CODE],
                        help='the code checkouts (default: catscan-checker, catscan-latex, catscan-interface '
                             'next to this repository)')
    args = parser.parse_args()
    roots = [r for r in args.code if r.is_dir()]
    for r in args.code:
        if not r.is_dir():
            print(f'(no {r})')
    spec = spec_ids()
    used = code_ids(roots, spec)
    unknown = {i: w for i, w in used.items() if i not in spec}
    unused = sorted(spec - set(used))
    print(f'{len(spec)} rules in the specification, {len(set(used) & spec)} named by the code')
    if unused:
        print(f'\nIn the specification, named by no code ({len(unused)}):\n  ' + ', '.join(unused))
    if unknown:
        print(f'\nNamed by the code, not in the specification ({len(unknown)}):')
        for i, where in sorted(unknown.items()):
            print(f'  {i}: {", ".join(where[:3])}{" …" if len(where) > 3 else ""}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
