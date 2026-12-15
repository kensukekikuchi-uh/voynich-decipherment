#!/usr/bin/env bash
# Re-run the original without writing into it, then run the audit additions.
set -euo pipefail
BASE=$(realpath "${1:?path to voynich-decipherment}")
DATA=$(realpath "${2:?path to frozen study inputs}")
SELF=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
W=$(mktemp -d)
trap 'rm -rf -- "$W"' EXIT
mkdir "$W"/{input,round40-hartlieb,round5-f1r,round3-repeat-transfer}
for f in m40cg48.jpg m40cgm.md m40ring.jpg ma-UV7.tif; do ln -s "$DATA/$f" "$W/input/$f"; done
cp "$BASE/round40-hartlieb/"* "$W/round40-hartlieb/"
cp "$BASE/round5-f1r/"{readerC.txt,editorial.txt} "$W/round5-f1r/"
cp "$BASE/round3-repeat-transfer/"{image_repeat.py,training.json,held-centers.json} "$W/round3-repeat-transfer/"
ln -s "$BASE/ZL3b-n.txt" "$W/ZL3b-n.txt"
export VOY_MARG_DATA="$W/input"
cd "$W/round40-hartlieb"
printf '%s  SHA256SUMS\n' aabe25da30fe16cfe1af857558a538d287f0fc0bed9a5252f1ef63a277bdc9d1 | sha256sum -c -
sha256sum -c SHA256SUMS
python -B check_inputs.py
python -B strip.py | cmp - strips.sha
echo strips.byte-identical
python -B audit.py | cmp - audit.json
echo audit.byte-identical
python -B ring.py | cmp - ring.json
echo ring.byte-identical
python -B - <<'PY'
import PIL,numpy,scipy,sys
print(f'Python {sys.version.split()[0]} Pillow {PIL.__version__} NumPy {numpy.__version__} SciPy {scipy.__version__}')
PY
sha256sum audit.json ring.json strips.sha
python -B "$SELF/verify.py" "$BASE" "$DATA" | cmp - "$SELF/checks.json"
echo audit-additions.byte-identical
