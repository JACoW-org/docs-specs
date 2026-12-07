#!/bin/sh
# Every check of this repository, as the pull request check and the deploy run them:
#   uv sync --locked && uv run tools/check.sh
# The site is built in site/, which the deploy publishes.
# Set PYTHON to use another interpreter (default: python3).
set -eu
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
ex=docs/schema

echo '== Schemas are valid JSON'
find docs/schema -name '*.json' -print0 | xargs -0 -n1 "$PY" -m json.tool > /dev/null

echo '== Records: the examples, and the test records against their conference'
"$PY" tools/validate.py
"$PY" tools/validate.py $ex/conference/examples/TAC2027.json tests/records/*.json

echo '== DataCite: the published examples are current and pass the lint'
"$PY" tools/datacite.py --out "$tmp/datacite" $ex/conference/examples/TAC2027.json $ex/paper/examples/TAC2027-MOXD01.json
"$PY" tools/datacite.py --out "$tmp/datacite" $ex/conference/examples/IPAC2019.json $ex/paper/examples/IPAC2019-WEPGW034.json
diff -r "$tmp/datacite" docs/examples/datacite \
  || { echo 'docs/examples/datacite is out of date: regenerate it with tools/datacite.py --out'; exit 1; }
"$PY" tools/datacite.py --lint docs/examples/datacite/*.json

echo '== Reference exports: the current templates against the reference text; released ones unchanged'
latest=$(ls -d docs/reference-templates/*/xslt | sort -V | tail -n 1)
echo "-- $latest"
"$PY" tools/references.py --check "$latest" $ex/conference/examples/TAC2027.json $ex/paper/examples/TAC2027-MOXD01.json tests/records/*.json
"$PY" tools/references.py --check "$latest" $ex/conference/examples/IPAC2019.json $ex/paper/examples/IPAC2019-WEPGW034.json
"$PY" tools/references.py --verify docs/reference-templates/*/xslt

echo '== Landing pages: the published examples are current and match their records'
for pair in TAC2027:TAC2027-MOXD01 IPAC2019:IPAC2019-WEPGW034; do
  conf=${pair%%:*}; paper=${pair#*:}
  "$PY" tools/landing.py $ex/conference/examples/$conf.json $ex/paper/examples/$paper.json > "$tmp/$paper.html"
  diff "$tmp/$paper.html" docs/examples/landing/$paper.html \
    || { echo "docs/examples/landing/$paper.html is out of date: regenerate it with tools/landing.py"; exit 1; }
  "$PY" tools/landing.py --lint docs/examples/landing/$paper.html --records $ex/conference/examples/$conf.json $ex/paper/examples/$paper.json
done

echo '== Architecture: the diagram is current'
"$PY" tools/architecture.py | diff - docs/assets/architecture.svg \
  || { echo 'docs/assets/architecture.svg is out of date: regenerate it with tools/architecture.py'; exit 1; }

echo '== Site: builds without warnings'
zensical build --strict --clean > "$tmp/site.log" 2>&1 || { cat "$tmp/site.log"; exit 1; }

echo 'All checks passed.'
