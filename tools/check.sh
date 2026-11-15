#!/bin/sh
# Every check of this repository, as the pull request check runs them:
#   pip install -r requirements.txt -r tools/requirements.txt && tools/check.sh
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

echo '== Reference exports: every released template set against the reference text'
for dir in docs/reference-templates/*/xslt; do
  echo "-- $dir"
  "$PY" tools/references.py --check "$dir" $ex/conference/examples/TAC2027.json $ex/paper/examples/TAC2027-MOXD01.json tests/records/*.json
  "$PY" tools/references.py --check "$dir" $ex/conference/examples/IPAC2019.json $ex/paper/examples/IPAC2019-WEPGW034.json
done

echo '== Site: builds without warnings'
mkdocs build --strict --quiet -d "$tmp/site"

echo 'All checks passed.'
