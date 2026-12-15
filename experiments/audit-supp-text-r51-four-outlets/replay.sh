#!/usr/bin/env bash
set -euo pipefail
BASE=$(realpath "${1:?path to voynich-decipherment}")
IMG=$(realpath "${2:?path to six checked image bytes}")
SELF=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$BASE/round51-four-outlets"
printf '%s  SHA256SUMS\n' 48021c633d5393c370bcbd7908448b9e678c2b7c7ed7d1844549bc54f439bd7c | sha256sum -c -
sha256sum -c SHA256SUMS
sha256sum -c PLAN-LOCK
python3 -B compare.py | cmp - results.json
echo base-table.byte-identical
python3 -B compare.py --images "$IMG" | cmp - results.json
echo six-images-byte-and-raster-check
python3 -B "$SELF/verify.py" "$BASE" | cmp - "$SELF/checks.json"
echo independently-calculated-distance-and-controls.byte-identical
