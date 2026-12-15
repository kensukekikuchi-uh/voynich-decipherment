#!/usr/bin/env bash
# Read-only reproduction.
set -euo pipefail
RAW=$(realpath "${1:?path to source JSON and Yale crop JPEGs}")
BASE=$(realpath "${2:?path to repository with transcription editions}")
SELF=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$SELF"
sha256sum -c PLAN.sha256
sha256sum -c AMENDMENT.sha256
python3 -B probe.py "$RAW" "$BASE" | cmp - result.json
printf '%s  %s\n' 8460bfe6df92a976fbb11b18ecb3d7489f94ed2569c4d3d33249a580e2e64791 "$RAW/yale-f18r-text.jpg" 196ed98e28d498d89031116f3641698f16527325806fc18fb635029fa3f061ec "$RAW/yale-f67v2-2.jpg" | sha256sum -c -
echo deterministic-result.byte-identical
