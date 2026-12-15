#!/usr/bin/env bash
# Re-run using the originals read-only. --images expects all locked rasters and tiles.
set -euo pipefail
BASE=$(realpath "${1:?path to voynich-decipherment}")
RAW=$(realpath "${2:?directory of locked images and BnF tiles}")
SELF=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$BASE/round50-mouth-caption"
printf '%s  SHA256SUMS\n' a790adf877e01e48252a746dff0da611505c98a3e42a5217d7ab86c8f19917c5 | sha256sum -c -
sha256sum -c SHA256SUMS
sha256sum -c PLAN-LOCK
python -B recheck.py | cmp - result.json
echo decision.byte-identical
python -B recheck.py --images "$RAW" | cmp - result.json
echo original-rasters-tiles-and-mosaic-verified
python -B "$SELF/verify.py" "$BASE" | cmp - "$SELF/checks.json"
echo detail-slots-and-two-stage-gate.byte-identical
python -B - <<'PY'
import sys,PIL
print(f'Python {sys.version.split()[0]} Pillow {PIL.__version__}')
PY
