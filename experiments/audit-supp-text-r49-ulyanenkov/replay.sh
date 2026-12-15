#!/usr/bin/env bash
# Read-only. The third directory holds publicly accessible source bytes in sources-added.tsv.
set -euo pipefail
BASE=$(realpath "${1:?path to voynich-decipherment}")
RAW=$(realpath "${2:?path to frozen round49 original raw inputs}")
ADDED=$(realpath "${3:?path to the additional primary source and its controls}")
SELF=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$BASE/round49-ulyanenkov"
printf '%s  SHA256SUMS\n' 835b8e708a400fb979b2d94f8f708e3c6d75cb6b24d4e240616fb973e0ef6e10 | sha256sum -c -
sha256sum -c SHA256SUMS
sha256sum -c PLAN.sha256
sha256sum -c CROPPED-CROSSWALK.sha256
python3 -B probe_words.py . .. "$RAW" | cmp - words.json
echo words.byte-identical
OPENBLAS_NUM_THREADS=1 python3 -B probe_images.py "$RAW" | cmp - align.json
echo align.byte-identical
python3 -B "$SELF/verify.py" "$BASE" "$RAW" "$ADDED" | cmp - "$SELF/checks.json"
echo more-source-hashes-p0-sensitivity-and-overlap.byte-identical
python3 -B - <<'PY'
import sys,PIL,scipy,numpy,fitz,lxml.etree
print(f'Python {sys.version.split()[0]} Pillow {PIL.__version__} NumPy {numpy.__version__} SciPy {scipy.__version__} PyMuPDF {fitz.VersionBind} lxml {lxml.etree.LXML_VERSION}')
PY
