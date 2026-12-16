#!/bin/bash
set -euo pipefail
: "$VM_ROOT" "$VM_ASC" "$LEAF_CACHE" "$VOY_SOURCE_DATA"
cd "$(dirname "$0")"
if test -f SHA256SUMS; then sha256sum --quiet -c SHA256SUMS; fi
sha256sum --quiet -c LOCK SECOND THIRD FOURTH FIFTH
(
 cd "$VM_ROOT/round52-piko"
 sha256sum --quiet -c SHA256SUMS
 python3 -B hooks.py
)
python3 -B baseline.py
python3 -B exact.py
python3 -B strict.py
python3 -B strict.py --full
python3 -B intervals.py
python3 -B conflicts.py
python3 -B cross.py
python3 -B rollup.py
if test -f SHA256SUMS; then sha256sum --quiet -c SHA256SUMS; fi
echo VERIFIED
