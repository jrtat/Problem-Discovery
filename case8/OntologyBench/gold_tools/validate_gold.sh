#!/usr/bin/env bash
# Validate every gold ontology unit with the official Apache Ossie validator (3 layers) and check_eob.py.
#
# Usage:
#   bash gold_tools/validate_gold.sh [dataset ...]   # defaults to all 4 datasets
#
# Environment variables:
#   EOB_GOLD_DIR   gold-ontology root holding <dataset>/<unit>/*.yaml (default: ../data/gold-ontology)
#   OSSIE          path to Apache Ossie validator dir (default: <repo>/harness/guide/ossie)
#   PY             python executable with jsonschema + pyyaml (default: python3)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/.." && pwd)
GOLD_ROOT=${EOB_GOLD_DIR:-"$REPO/../data/gold-ontology"}
OSSIE_DIR=${OSSIE:-"$REPO/harness/guide/ossie"}
PY=${PY:-python3}
CK=${CHECK_EOB:-"$HERE/check_eob.py"}

if [ "$#" -gt 0 ]; then
  DATASETS=("$@")
else
  DATASETS=(bi-bench fdabench relbench kramabench)
fi

TOTAL_PASS=0
TOTAL_UNITS=0
for DS in "${DATASETS[@]}"; do
  G="$GOLD_ROOT/$DS"
  [ -d "$G" ] || { echo "Missing dataset dir: $G" >&2; exit 1; }
  PASS=0
  COUNT=0
  for d in "$G"/*/; do
    [ -d "$d" ] || continue
    u=$(basename "$d")
    [ -f "$d/$u.ontology.yaml" ] || continue
    COUNT=$((COUNT + 1))
    a=$("$PY" "$OSSIE_DIR/validation/validate.py" "$d/$u.semantic_model.yaml" 2>&1 | grep -c 'Validation PASSED' || true)
    b=$("$PY" "$OSSIE_DIR/validation/validate.py" "$d/$u.ontology.yaml" --schema "$OSSIE_DIR/ontology/ontology.json" 2>&1 | grep -c 'Validation PASSED' || true)
    c=$("$PY" "$OSSIE_DIR/validation/validate.py" "$d/$u.mapping.yaml" --schema "$OSSIE_DIR/ontology/mapping.json" 2>&1 | grep -c 'Validation PASSED' || true)
    e=$("$PY" "$CK" "$d" "$u" 2>&1 | tail -1)
    if [ "$a" -eq 1 ] && [ "$b" -eq 1 ] && [ "$c" -eq 1 ] && echo "$e" | grep -q ' 0 errors$'; then
      PASS=$((PASS + 1))
    else
      echo "FAIL $DS/$u: sm=$a on=$b mp=$c | $e" >&2
    fi
  done
  echo "$DS: $PASS/$COUNT pass"
  TOTAL_PASS=$((TOTAL_PASS + PASS))
  TOTAL_UNITS=$((TOTAL_UNITS + COUNT))
done
echo "TOTAL: $TOTAL_PASS/$TOTAL_UNITS pass"
[ "$TOTAL_PASS" -eq "$TOTAL_UNITS" ]
