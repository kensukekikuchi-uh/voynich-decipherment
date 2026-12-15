#!/bin/sh
# Inputs: archived/replay A149 directory, new empty work directory. Never write to source.
# Set VM_ROOT to the research tree with fixed IVTFF and verified sibling code,
# VM_EDITION to the local ReF editions, VM_VIENNA to the fixed HTR ZIP,
# VM_LATIN to the corpus root with udante, ittb and input/examples; see donors.py.
set -eu
src=$1
dst=$2
: "VM_ROOT=${VM_ROOT:?}" "VM_EDITION=${VM_EDITION:?}" "VM_VIENNA=${VM_VIENNA:?}" "VM_LATIN=${VM_LATIN:?}"
mkdir -p "$dst"
[ -z "$(ls -A "$dst")" ]
find "$src" -maxdepth 1 -type f ! -name factors.gz -exec cp '{}' "$dst/" ';'
cd "$dst"
test ! -e factors.gz
sha256sum -c FLOCK.sha256
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python -B factors.py
printf '%s  %s\n' '8a5e1ad67f2930ffb6142909708fbacb0e9e8cc414ed79f57663caa5ee61d67d' factors.gz | sha256sum -c -
[ "$(wc -c < factors.gz)" -eq 54618 ]
python - <<'PY'
import gzip,hashlib
from pathlib import Path
out=gzip.decompress(Path('factors.gz').read_bytes())
assert len(out)==1006553
assert hashlib.sha256(out).hexdigest()=='476a7a70bb2159a7b524ade8df17d135c4da5b65471ea44c06f27217d059ac69'
print('uncompressed deterministic factor certificate exact')
PY
python -B summary.py --check
python -B proof-audit.py --check
