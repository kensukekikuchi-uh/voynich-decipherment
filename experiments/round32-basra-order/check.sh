#!/bin/sh
# Run inside this directory; consult METHODS.md before enabling the optional scan pass.
set -eu
export PYTHONDONTWRITEBYTECODE=1
for label in LOCK BIBLIOLOCK CONTROLLOCK EXTRA SHA256SUMS; do sha256sum -c "$label" --quiet; done
python3 -B verify.py
if [ "${1:-}" = --with-sources ]; then
 : "${VOY_MARG_DATA:?set VOY_MARG_DATA to the directory of the seven primary files}"
 for step in openers versions titles positive provenance order; do
  printf 'recompute %s\n' "$step"
  out=$(python3 -B "$step.py")
  printf '%s\n' "$out" | cmp - "$step.json"
 done
 if [ -n "${BM_PUBLIC:-}" ]; then python3 -B images.py; fi
fi
echo OK

