#!/bin/sh
# Replays using preserved inputs, with no networking and no edits to source directories.
set -eu
test "$#" -eq 3 || { echo "usage: $0 FROZEN_ROOT BANASIK_CACHE BM_CACHE" >&2; exit 2; }
pack=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
root=$(CDPATH= cd -- "$1" && pwd)
b40=$(CDPATH= cd -- "$2" && pwd)
r31=$(CDPATH= cd -- "$3" && pwd)
py=${PYTHON:-python3}
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
(cd "$pack"; sha256sum -c SHA256SUMS)
(cd "$root/round40-banasik"; sha256sum -c SHA256SUMS; "$py" -B audit.py --cache "$b40" --out "$d/r40" > "$d/r40.log"; diff -ru results "$d/r40")
cp -a "$root/round31-BM" "$d/r31"
(cd "$d/r31"; sha256sum -c LOCK EXTENSION.sha256; export VOY_MARG_DATA="$r31" VOY_IVTFF="$r31";
 "$py" -B replica.py > "$d/replica.log"; "$py" -B extent.py > "$d/extent.log";
 "$py" -B independent.py > "$d/independent.log"; sha256sum -c SHA256SUMS;
 for x in replica extent independent; do cmp "$x.json" "$root/round31-BM/$x.json"; done)
"$py" -B "$pack/supplement_check.py" "$root" "$b40" "$r31" > "$d/checks.json"
cmp "$d/checks.json" "$pack/checks.json"
printf 'All frozen outputs and supplemental diagnostics match.\n'
