#!/usr/bin/env bash
# Give qualify-pdf.sh a fresh /out for each target so it rasterizes each PDF once.
set -euo pipefail
case "$MODE" in
  fixture) exams=(fx-full) ;;
  final) exams=(exam-{1..5}) ;;
  *) echo "Unknown release mode" >&2; exit 1 ;;
esac

mkdir "$PROOFS"
docker build -t apcy-pdf -f .github/pdf.Dockerfile .github
for name in "${exams[@]}" study; do
  target=exam
  if [[ "$name" == study ]]; then target=study; fi
  mkdir "$PROOFS/$name"
  docker run --rm -v "$PWD:/src:ro" -v "$PROOFS/$name:/out/$name" \
    -e TARGET="$target" -e EXAM="$name" apcy-pdf bash .github/qualify-pdf.sh
done
