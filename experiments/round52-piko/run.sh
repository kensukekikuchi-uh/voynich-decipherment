#!/bin/bash
# In a COPY of the packet. Supplied public files only; no downloads.
set -euo pipefail
: "$VM_ASC" "$VM_ROOT" "$VM_PHOTO" "$LEAF_CACHE"
if [ -e SHA256SUMS ]; then sha256sum -c SHA256SUMS --quiet; fi
for f in PRE FORECAST ALIGN EXTERNAL PARENS BOUND CORE; do sha256sum -c "$f" --quiet; done
for f in common sources forecast pairing alignment_input locate native crowns external parentheses bound project certify confirm
do
  printf 'checking %s\n' "$f"
  python3 -B "$f.py"
done
if [ -e SHA256SUMS ]; then sha256sum -c SHA256SUMS --quiet; fi
