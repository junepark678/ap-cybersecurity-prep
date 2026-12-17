#!/usr/bin/env bash
# Run at the repository root on Ubuntu. The release tool includes every form
# needed for the batch decision, even if only a subset appears on Home.
set -euo pipefail
renders=$(node app/scripts/released.ts --renders)
if [[ -n "$renders" ]]; then
  mkdir -p build
  docker build -t apcy-pdf -f .github/pdf.Dockerfile .github
  for exam in $renders; do
    docker run --rm -v "$PWD:/src:ro" -v "$PWD/build:/out" apcy-pdf \
      uv run --locked apcy render "exams/$exam" -o "/out/$exam/pdf"
    test -s "build/$exam/pdf/pages.json"
    test -s "build/$exam/pdf/key.csv"
  done
fi
