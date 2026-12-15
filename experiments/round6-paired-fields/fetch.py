#!/usr/bin/env python3
"""Download the archived public evidence for personal audit, with checksums."""
import argparse
import hashlib
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument("--checks-only", action="store_true")
a=p.parse_args()
sources=json.loads((ROOT/'sources.json').read_text())
folder=ROOT/'inputs'; folder.mkdir(exist_ok=True)
for k in ('1412','1354','Yale'):
    for fol,z in sources[k]['pages'].items():
        dest=folder/z['file']
        if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest() == z['sha256']:
            print(f"{k}:{fol}: OK")
            continue
        if a.checks_only:
            raise SystemExit(f"{k}:{fol}: not present or different hash")
        req=urllib.request.Request(z['image'],headers={'User-Agent':'public manuscript verification'})
        with urllib.request.urlopen(req,timeout=90) as f:
            data=f.read()
        result=hashlib.sha256(data).hexdigest()
        if result != z['sha256']:
            raise SystemExit(f"{z['image']}: snapshot differs ({result}); inspect before replacing")
        dest.write_bytes(data)
        print(f"{k}:{fol}: verified")
