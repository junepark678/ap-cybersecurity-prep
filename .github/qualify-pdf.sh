#!/usr/bin/env bash
# Run in the PDF image with a fresh /out mount. Keep evidence from failed checks.
set -euo pipefail
shopt -s nullglob
status=0
exams=()
case "$TARGET" in
  fixtures|all)
    for record in exams/fixtures/*/{manifest.yaml,plan.json}; do exams+=("${record%/*}"); done
    if [[ "$TARGET" == all ]]; then
      for manifest in exams/*/manifest.yaml; do exams+=("${manifest%/*}"); done
    fi
    ;;
  exam)
    if [[ ! "$EXAM" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
      echo "Expected an exam directory name" >&2
      exit 1
    fi
    path="exams/$EXAM"
    if [[ -f "exams/fixtures/$EXAM/manifest.yaml" || -f "exams/fixtures/$EXAM/plan.json" ]]; then
      path="exams/fixtures/$EXAM"
    fi
    exams=("$path")
    ;;
  study) ;;
  *) echo "Unknown target $TARGET" >&2; exit 1 ;;
esac
uv sync --locked
if [[ "$TARGET" == study || "$TARGET" == all ]]; then
  uv run apcy render study -o /out/study/pdf || status=1
  uv run apcy render study -o /out/study/pdf --check || status=1
fi
for exam in "${exams[@]}"; do
  output="/out/${exam##*/}/pdf"
  if [[ "${exam##*/}" == study ]]; then output=/out/exam_study/pdf; fi
  uv run apcy render "$exam" -o "$output" || status=1
  uv run apcy render "$exam" -o "$output" --check || status=1
  if [[ "$exam" == exams/fixtures/fx-mini ]]; then
    uv run apcy render "$exam" --paper letter -o /out/fx-mini/letter || status=1
    uv run apcy render "$exam" --paper letter -o /out/fx-mini/letter --check || status=1
  fi
done
if [[ "$TARGET" == fixtures || "$TARGET" == all ]]; then
  APCY_PDF_PROOFS=/out uv run pytest -p no:cacheprovider -v tests/test_pdf.py tests/test_plan_pdf.py || status=1
fi

cd /out
for pdf in */*/*.pdf */*/failed/*.pdf; do
  pdfinfo "$pdf" || status=1
  pdffonts "$pdf" || status=1
  mkdir -p "${pdf%/*}/images"
  name=${pdf##*/}
  pdftoppm -png -r 150 "$pdf" "${pdf%/*}/images/${name%.pdf}" || status=1
done
find . -type f \( -name '*.pdf' -o -name '*.png' -o -name '*.json' \) -print0 \
  | sort -z | xargs -0 -r sha256sum > SHA256SUMS
if [[ "$TARGET" == study || "$TARGET" == all ]]; then
  cd /src
  APCY_PDF_PROOFS=/out uv run pytest -p no:cacheprovider -v tests/test_study_pdf.py || status=1
fi
exit "$status"
