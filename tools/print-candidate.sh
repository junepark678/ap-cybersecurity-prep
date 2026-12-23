#!/usr/bin/env bash
# Offline, external-output print proof runner. Run from a prepared candidate root.
set -uo pipefail
export PYTHONPATH="$PWD/tools:$PWD/.venv/lib/python3.12/site-packages"
repo=$PWD
out=${1:?usage: print-candidate.sh FRESH_OUTPUT_DIR}
image=${APCY_PRINT_IMAGE:-localhost/apcy-pdf}

if [[ ! -x .venv/bin/python || ! -f uv.lock ]]; then
  echo 'candidate root must have .venv prepared by uv sync --locked --offline' >&2
  exit 2
fi
case "$out" in /*) ;; *) out="$repo/$out" ;; esac
out=$(realpath -m "$out")
case "$out/" in "$repo/"*) echo 'output directory must be outside candidate root' >&2; exit 2;; esac
if [[ -e "$out" ]]; then echo "output already exists: $out" >&2; exit 2; fi
mkdir -p "$out/logs" "$out/status" || exit 1

container() {
  podman run --rm --network=none --pull=never \
    -v "$repo:/src:ro" -v "$out:/out:rw" \
    -e PYTHONPATH=/src/tools:/src/.venv/lib/python3.12/site-packages \
    "$image" bash -eu -c "$1"
}

legacy_job() {
  local n=$1 d="$out/exam-$1"
  mkdir -p "$d"
  uv run --locked --offline apcy compile "exams/exam-$n" -o "$d/compiled"
  container "for paper in a4 letter; do
    python -m apcy.cli render exams/exam-$n -o /out/exam-$n/pdf-\$paper --paper \$paper
    python -m apcy.cli render exams/exam-$n -o /out/exam-$n/pdf-\$paper --paper \$paper --check
  done"
  # The default paper is A4. Retain its requested legacy page map and answer key CSV.
  cp "$d/pdf-a4/pages.json" "$d/pages.json"
  cp "$d/pdf-a4/key.csv" "$d/key.csv"
}

bc_job() {
  local n=$1 form="bc-$1" d="$out/bc-$1"
  mkdir -p "$d"
  uv run --locked --offline apcy blueprint bc items plan "$form" -o "$d/src"
  uv run --locked --offline apcy compile-plan "$d/src" -o "$d/compiled"
  container "for paper in a4 letter; do
    python -m apcy.cli render /out/bc-$n/src -o /out/bc-$n/pdf-\$paper --paper \$paper
    python -m apcy.cli render /out/bc-$n/src -o /out/bc-$n/pdf-\$paper --paper \$paper --check
  done"
}

sat_job() {
  local n=$1 form="sat-$1" d="$out/sat-$1"
  mkdir -p "$d"
  uv run --locked --offline apcy blueprint sat items plan "$form" --complete -o "$d/source"
  uv run --locked --offline apcy compile-plan "$d/source" -o "$d/package"
  uv run --locked --offline apcy blueprint sat conform --package "$d/package"
  container "for paper in a4 letter; do
    python -m apcy.cli render /out/sat-$n/source -o /out/sat-$n/pdf-\$paper --paper \$paper
    python -m apcy.cli render /out/sat-$n/source -o /out/sat-$n/pdf-\$paper --paper \$paper --check
  done"
}

bc_study_job() {
  container 'for paper in a4 letter; do
    python -m apcy.cli study-bc render -o "/out/bc-study/pdf-$paper" --paper "$paper"
    python -m apcy.cli study-bc render -o "/out/bc-study/pdf-$paper" --paper "$paper" --check
  done'
}

sat_study_job() {
  container 'for paper in a4 letter; do
    python -m apcy.cli study-sat render --paper "$paper" -o "/out/sat-study/proof-$paper"
    python -m apcy.cli study-sat render --paper "$paper" -o "/out/sat-study/proof-$paper" --check
  done'
}

# Each job has its own complete log/status. Run in waves of four and wait for
# every PID in a wave so failures cannot be hidden by a later successful job.
legacy_study_job() {
  container 'for paper in a4 letter; do
    python -m apcy.cli render study -o "/out/study/pdf-$paper" --paper "$paper"
    python -m apcy.cli render study -o "/out/study/pdf-$paper" --paper "$paper" --check
  done'
}

run_wave() {
  local spec fn arg failed=0 i
  local -a pids=() names=()
  for spec in "$@"; do
    fn=${spec%%:*}; arg=${spec#*:}
    (
      set -e
      "$fn" "$arg" >"$out/logs/$spec.log" 2>&1
      echo PASS >"$out/status/$spec"
    ) &
    pids+=("$!"); names+=("$spec")
  done
  for i in "${!pids[@]}"; do
    if wait "${pids[$i]}"; then
      [[ -f "$out/status/${names[$i]}" ]] || echo PASS >"$out/status/${names[$i]}"
    else
      echo FAIL >"$out/status/${names[$i]}"; failed=1
      echo "FAILED ${names[$i]} (see logs/${names[$i]}.log)" >&2
    fi
  done
  return "$failed"
}

overall=0
run_wave legacy_job:1 legacy_job:2 legacy_job:3 legacy_job:4
if (( $? != 0 )); then overall=1; fi
run_wave legacy_job:5 bc_job:1 bc_job:2 bc_job:3
if (( $? != 0 )); then overall=1; fi
run_wave bc_job:4 bc_job:5 sat_job:1 sat_job:2
if (( $? != 0 )); then overall=1; fi
run_wave sat_job:3 sat_job:4 sat_job:5 bc_study_job:all
if (( $? != 0 )); then overall=1; fi
mkdir -p "$out/sat-study"
run_wave legacy_study_job:all sat_study_job:all
if (( $? != 0 )); then overall=1; fi

# Record all available committed proof inventory results. sha256sum reports
# missing, changed and matching entries; logs are retained because TeX logs vary.
check_inventory() {
  local inv=$1 root=$2 label=$3 stable
  if [[ ! -f "$inv" ]]; then echo "UNAVAILABLE $label: $inv"; overall=1; return; fi
  if [[ ! -d "$root" ]]; then echo "UNAVAILABLE $label: output root $root"; overall=1; return; fi
  stable="$out/logs/$label.stable.sha256"
  awk '$2 !~ /\.log$/ { print }' "$inv" > "$stable"
  (cd "$root" && sha256sum -c "$stable") >"$out/logs/inventory-$label.log" 2>&1 || {
    echo "DIFFERENCE $label (details in logs/inventory-$label.log)" >&2
    overall=1
  }
  awk '$2 ~ /\.log$/ { print $2 }' "$inv" > "$out/logs/$label.non-reproducible-logs.txt"
}
for n in {1..5}; do check_inventory "reviews/sat/sat-$n/proof.sha256" "$out/sat-$n" "sat-$n"; done
check_inventory reviews/calculus-bc/batch/bank.sha256 "$out" bc-bank
check_inventory reviews/sat/study/drills/print.sha256 "$out/sat-study" sat-drills-print
(cd "$repo" && sha256sum -c reviews/sat/study/drills/sources.sha256) >"$out/logs/sat-drills-sources.log" 2>&1
if (( $? != 0 )); then overall=1; fi

# Build a sorted stable-artifact inventory per tree, excluding TeX logs. This
# makes changed, missing and additional artifacts visible next to committed proofs.
while IFS= read -r -d '' file; do
  [[ "$file" == *.log ]] && continue
  (cd "$out" && sha256sum "${file#"$out"/}")
done < <(find "$out" -type f \( -name '*.pdf' -o -name '*.json' -o -name '*.csv' -o -name '*.js' -o -name '*.svg' \) -print0 | LC_ALL=C sort -z) > "$out/stable.sha256"
(cd "$out" && sha256sum --quiet -c stable.sha256) || overall=1
python3 tools/verify_papers.py "$out" > "$out/logs/answer-check.log" 2>&1 || {
  echo "Answer inventory failed (see logs/answer-check.log)" >&2
  overall=1
}
echo "output: $out"
echo "status: $([[ $overall == 0 ]] && echo PASS || echo FAIL)"
exit "$overall"
