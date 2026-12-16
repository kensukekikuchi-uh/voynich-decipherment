#!/bin/sh
set -eu
if [ "$#" -ne 5 ]; then echo 'usage: run.sh <project directory> <ZL_ivtff_2b.txt> <archives-dir> <image-dir> <new-output-dir>' >&2; exit 64; fi
HERE=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(realpath "$1")
OLD=$(realpath "$2")
ARCHIVES=$(realpath "$3")
IMAGES=$(realpath "$4")
DEST=$(realpath -m "$5")
FROZEN="$ROOT/round77-baratz-junction-forms"
test ! -e "$DEST"
mkdir -p "$DEST/original" "$DEST/check"
(cd "$HERE"; sha256sum -c SHA256SUMS)
(cd "$FROZEN"; printf '%s  SHA256SUMS\n' 7817d08b51bfddd56691ebcdb5b2839d1ffa3e6549954c7b420e2cdde282d0e0 | sha256sum -c -; sha256sum -c SHA256SUMS)
python3 -B "$FROZEN/study.py" "$ROOT" "$DEST/original"
python3 -B "$FROZEN/sensitivity.py" "$ROOT" "$OLD" "$DEST/original"
python3 -B "$FROZEN/agreement.py" "$DEST/original" > "$DEST/original/agreement.tsv"
diff -r "$FROZEN/tables" "$DEST/original"
python3 -B "$FROZEN/plate.py" "$FROZEN/coordinates.tsv" "$DEST/photo-map.tsv" "$DEST/plates" --image-dir "$IMAGES"
cmp "$FROZEN/photo-map.tsv" "$DEST/photo-map.tsv"
(cd "$DEST/plates"; printf '%s  anon-1.png\n%s  anon-2.png\n' 9ca35165d9d0e93818b550759d050d7cc5cc4beb38e8d32608ead70f760825af b47868b3d44c603d0c6d5be3be8f88168606c1ae4bba9e1842a66375cc1bd568 | sha256sum -c -)
python3 -B "$HERE/independent.py" "$ROOT" "$OLD" "$DEST/check"
python3 -B "$HERE/secondary.py" "$ROOT" "$ARCHIVES" "$DEST/check"
for t in "$HERE"/tables/*.tsv; do cmp "$t" "$DEST/check/$(basename "$t")"; done
printf 'R77: frozen original, full original replay, and independent audit tables verified.\n'
