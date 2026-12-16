#!/bin/sh
set -eu
if [ "$#" -ne 7 ]; then echo 'usage: run.sh <repo> <author-cache> <marginal> <photo-root> <Yale1006234.jpg> <Yale1006235.jpg> <new-output-dir>' >&2; exit 64; fi
P=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
R=$(realpath "$1")
C=$(realpath "$2")
D=$(realpath "$3")
F=$(realpath "$4")
I1=$(realpath "$5")
I2=$(realpath "$6")
T=$(realpath -m "$7")
test ! -e "$T"
mkdir -p "$T/"
(cd "$P"; sha256sum -c SHA256SUMS)
(cd "$R/round54-visual-twins"; printf '%s  SHA256SUMS\n' 5bed402220c381e99da47666ee5a1f98e573a99da4c8765ce8fba36a4d949c8c | sha256sum -c -; sha256sum --quiet -c SHA256SUMS)
python3 -B "$P/independent.py" "$R" "$C" "$D" "$F" "$T"
g++ -std=c++20 -O3 -Wall -Wextra "$P/census.cpp" -o "$T/census"
python3 -B "$P/rank_input.py" "$T/matrix-variants.json" > "$T/rank-input.tsv"
"$T/census" < "$T/rank-input.tsv" > "$T/direct-ranks.tsv"
python3 -B "$P/verify_audit.py" "$R" "$F" "$I1" "$I2" "$T"
for q in "$P"/tables/*; do cmp "$q" "$T/$(basename "$q")"; done
echo 'R54 complete independent reproduction'
