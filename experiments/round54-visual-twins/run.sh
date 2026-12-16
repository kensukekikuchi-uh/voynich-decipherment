#!/bin/bash
set -euo pipefail
: "$VM_ROOT" "$VM_ASC" "$VOY_MARG_DATA" "$VM_PHOTO"
cd "$(dirname "$0")"
if test -f SHA256SUMS; then sha256sum --quiet -c SHA256SUMS; fi
sha256sum --quiet -c LOCK
test "$(python3 -B -c 'print(__debug__)')" = True
python3 -B sources.py
python3 -B common.py
python3 -B primary.py
python3 -B assignment.py
python3 -B check.py
python3 -B registers.py
python3 -B sensitivity.py
out="$(python3 -B plates.py)"
test "$(echo "$out" | awk '{print $NF}')" = 'fa8604bb85220360d177547777d95abf2b1698b5328d3d79bf1a77bceb258933'
if test -f SHA256SUMS; then sha256sum --quiet -c SHA256SUMS; fi
echo 'R54 OK'
