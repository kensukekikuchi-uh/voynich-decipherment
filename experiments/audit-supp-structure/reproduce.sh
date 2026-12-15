#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 5 ]]; then
  echo 'usage: bash reproduce.sh RESEARCH SAFAR_SOURCE ALCORPUS_ZIP BASRA_SOURCE SLOVENE_SOURCE' >&2
  exit 2
fi
R=$(realpath "$1"); sa=$(realpath "$2"); alc=$(realpath "$3"); ba=$(realpath "$4"); slo=$(realpath "$5")
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
S="$R/round25-safar"; B="$R/round30-basra"; U="$R/round21-slovene"
for d in "$S" "$B" "$U"; do (cd "$d" && sha256sum -c SHA256SUMS); done
python -B recheck.py "$R" "$sa" "$ba" "$slo" | cmp - RECHECKS.json
(cd "$S"
  for l in LOCK LOCK2; do sha256sum -c "$l"; done
  python -B checks.py | cmp - checked.json
  VM_SAFAR="$sa" python -B study.py | cmp - study.json
  VM_ALC="$alc" python -B historical.py | cmp - historical.json
)
if [[ -n ${SAFAR_GLYPH:-} && -n ${SAFAR_IMAGE:-} ]]; then
  gp=$(realpath "$SAFAR_GLYPH"); ip=$(realpath "$SAFAR_IMAGE")
  (cd "$work" && python -B "$S/plate.py" "$gp" "$ip" | cmp - "$S/boxes.json")
  echo 'Sáfár: 4 JSON outputs bytewise'
else
  echo 'Sáfár: 3 JSON outputs bytewise (optional visual grid skipped)'
fi
(cd "$B"; for l in LOCK ADDENDUM.sha256 REGISTER2.sha256; do sha256sum -c "$l"; done)
mkdir "$work/basra" "$work/slovene"
(cd "$work/basra"; cp "$B/sources.txt" .
  export VOY_MARG_DATA="$ba" VOY_IVTFF="$R"
  for n in audit comparison order; do
    python -B "$B/$n.py" > "$n.log"
    cmp "$n.json" "$B/$n.json"
  done
)
echo 'Basra: 3 JSON outputs bytewise'
(cd "$U"
  for l in LOCK1 LOCK2 LOCK3 LOCK4; do sha256sum -c "$l"; done
  flag=(); [[ ${VERIFY_PLATES:-0} != 1 ]] || flag+=(--plates)
  python -B audit.py "$slo" "${flag[@]}" --output "$work/slovene" > "$work/slovene/audit.log"
  python -B sensitivity.py "$slo" "${flag[@]}" --output "$work/slovene" > "$work/slovene/sensitivity.log"
  for f in *.json; do cmp "$f" "$work/slovene/$f"; done
)
echo 'Kocjančič: 6 JSON outputs bytewise'
