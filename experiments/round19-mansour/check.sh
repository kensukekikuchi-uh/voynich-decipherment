set -eu
: "${VM_SOURCE:?Provide the path to the original v2.7 Python SOURCE FILE; it is read, not run}"
: "${VM_ROOT:?Directory containing the pinned IT, ZL, RF transcription files}"
export PYTHONDONTWRITEBYTECODE=1
sha256sum -c LOCK LOCK2 SHA256SUMS
for q in engine:engine attest:attestation inverse:inverse order:order verify:verify;do
 base="${q%:*}"
 dest="${q#*:}"
 python3 -B "$base.py" | cmp - "$dest.json"
 echo "$base: identical"
done
