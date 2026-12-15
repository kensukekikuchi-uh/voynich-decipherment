#!/usr/bin/env bash
set -euo pipefail
p="$(cd "$(dirname "$0")" && pwd)"
i="${1:?Input directory with local source copies as in SOURCES.tsv}"
o="${2:?New output directory}"
mkdir -p "$o"
for f in Y70.jpg Y71.jpg Y70R.jpg R70-FLU.jpg R70-FLB.jpg A70-IR.jpg A71-UV.jpg A71-CMP.jpg D-Pair.jpg; do
  sum="$(awk -F '\t' -v f="$f" '$1==f{print$2}' "$p/SOURCES.tsv")"
  (cd "$i"; printf '%s  %s\n' "$sum" "$f" | sha256sum -c -)
done
python -B "$p/registration.py" 70 "$i/Y70.jpg" "$i/R70-FLU.jpg" "$o/reg70-flu.json" --skip-phase
python -B "$p/registration.py" 70 "$i/Y70.jpg" "$i/R70-FLB.jpg" "$o/reg70-flb.json" --skip-phase
python -B "$p/registration.py" 70 "$i/Y70.jpg" "$i/A70-IR.jpg" "$o/reg70-ir.json" --relative-seed
python -B "$p/registration.py" 71 "$i/Y71.jpg" "$i/A71-UV.jpg" "$o/reg71-uv.json" --relative-seed
python -B "$p/registration.py" 71 "$i/Y71.jpg" "$i/A71-CMP.jpg" "$o/reg71-cmp.json" --relative-seed
python -B "$p/plate.py" 70 "$i/Y70.jpg" "$o/anon70.png" "$i/R70-FLU.jpg::$o/reg70-flu.json" "$i/R70-FLB.jpg::$o/reg70-flb.json"
python -B "$p/plate.py" 71 "$i/Y71.jpg" "$o/anon71.png" "$i/A71-UV.jpg::$o/reg71-uv.json" "$i/A71-CMP.jpg::$o/reg71-cmp.json"
python -B "$p/ghost_control.py" "$i/D-Pair.jpg" "$i/Y70R.jpg" "$i/R70-FLB.jpg" > "$o/ghost.json"
python -B "$p/ghostmatch.py" "$i/Y70R.jpg" "$i/R70-FLB.jpg" "$o/ghost.json" > "$o/ghostmatch-flb.json"
python -B "$p/details.py" "$i" "$o"
(cd "$o"; awk -F '\t' 'NR>1 {print $2"  "$1}' "$p/EVIDENCE.tsv" | sha256sum -c -)
