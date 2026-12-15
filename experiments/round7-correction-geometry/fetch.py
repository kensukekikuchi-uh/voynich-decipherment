#!/usr/bin/env python3
"""Verify or retrieve public photographs used in this scoped experiment."""
import argparse
import hashlib
import json
import pathlib
import urllib.request
arg=argparse.ArgumentParser();arg.add_argument('--check-only',action='store_true');a=arg.parse_args()
root=pathlib.Path(__file__).resolve().parent
sources=json.loads((root/'sources.json').read_text())['images']
inputs=root/'inputs';inputs.mkdir(exist_ok=True)
for f,src in sources.items():
    target=inputs/f
    h=lambda x: hashlib.sha256(x).hexdigest()
    if target.exists() and h(target.read_bytes())==src['sha256']:
        print('OK',f);continue
    if a.check_only:
        raise SystemExit('missing file or hash mismatch: '+f)
    req=urllib.request.Request(src['url'],headers={'User-Agent':'public manuscript collation'})
    wit=urllib.request.urlopen(req,timeout=60).read()
    if h(wit)!=src['sha256']:
        raise SystemExit('wrong hash, do not silently change facsimile: '+f)
    target.write_bytes(wit); print('verified new',f)
