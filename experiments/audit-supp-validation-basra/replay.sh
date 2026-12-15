#!/usr/bin/env bash
set -euo pipefail
[ "$#" = 5 ] || { echo 'usage: replay.sh FROZEN ARCHIVES HISTORICAL YALE GLYPH_MAP' >&2; exit 1; }
export VOY_MARG_DATA="$(realpath "$2")" VM_BS="$(realpath "$3")" VM_YALE="$(realpath "$4")" VM_GLYPH="$(realpath "$5")"
cd "$(realpath "$1")"
export VM_ROOT="$(realpath ..)"
unset VM_PLATE
expected=19280cfb59e98c145ecba2b6f3e1008cd16bb84a7d2f8c18ec20990568ba4952
test "$(sha256sum SHA256SUMS | cut -d' ' -f1)" = "$expected"
sha256sum -c SHA256SUMS
for lock in LOCK ILOCK DLOCK BLOck ELOCK FLOCK GLOCK HLOCK; do sha256sum -c "$lock"; done
for m in counts lexical divide excerpt prefix selector address; do
    python3 -B "$m.py" | cmp - "$m.json"
    printf '%s.json byte-identical\n' "$m"
done
python3 -B plate.py --build
test "$(python3 -B plate.py)" = '90734ff4675d6838db0e9571c6559d0373b4d404633a0d10bbf01981f319f1dd (720, 796)'
printf '%s\n' 'plate PNG byte hash agrees'
