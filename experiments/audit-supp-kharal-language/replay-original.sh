#!/usr/bin/env bash
set -euo pipefail
# Run as a branch-independent check in a fresh copy; never point output at R47.
export VM_ROOT="$(realpath "$1")" VM_ASC="$(realpath "$2")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
t="$(mktemp -d)"
cp -a "${VM_ROOT}/round47-kharal/." "$t/"
(
 cd "$t"
 echo "original manifest:"
 echo '650e6a4b82570ab261387beb4c6d23c7da86c7ca3f58bea8c483c27e4b1e3154  SHA256SUMS' | sha256sum -c
 sha256sum -c SHA256SUMS
 sha256sum -c LOCK
 python3 -B groups.py
 python3 -B spaceless.py
 sha256sum -c LOCK2
 python3 -B erasing.py
 sha256sum -c LOCK3
 python3 -B extend.py
 python3 -B audit.py
 c++ -std=c++17 -O2 check.cpp -o check
 (cd "$VM_ROOT/.." && python3 -B "$t/verify.py" "$t") | tee verify-peer.txt
 grep -q '^54 18 ' verify-peer.txt
 sha256sum -c SHA256SUMS
)
printf 'replay copy: %s\n' "$t"
