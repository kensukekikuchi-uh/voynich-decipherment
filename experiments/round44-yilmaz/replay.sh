#!/bin/sh
set -eu
# Work in a separate empty scratch copy, never overwrite frozen results.
d=$(pwd)
: "${VM_ROOT:=$d/..}"
: "${VM_ASC:=$d}"
: "${VOY_MARG_DATA:=$d}"
VM_ROOT=$(cd "$VM_ROOT" && pwd)
VM_ASC=$(cd "$VM_ASC" && pwd)
VOY_MARG_DATA=$(cd "$VOY_MARG_DATA" && pwd)
export VM_ROOT VM_ASC VOY_MARG_DATA
w=$(mktemp -d)
printf 'Isolated replay: %s\n' "$w"
cp *.py *.md SLOCK LOCK INPUTLOCK SHA256SUMS SOURCES.json replay.sh "$w"/
cd "$w"
python3 -B recover.py >input.json
sha256sum -c INPUTLOCK
python3 -B trace.py
python3 -B mapping.py
python3 -B burden.py
python3 -B cover.py
python3 -B repeat.py
python3 -B verify.py
sha256sum -c SHA256SUMS

