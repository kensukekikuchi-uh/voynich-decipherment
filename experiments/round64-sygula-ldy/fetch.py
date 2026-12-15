#!/usr/bin/env python3
"""Fetch the sources selected by role, or verify an existing byte-identical cache."""
import argparse,hashlib,pathlib,time,urllib.request
ap=argparse.ArgumentParser()
ap.add_argument('directory',type=pathlib.Path)
ap.add_argument('role',choices=['core','visual','historical','author','all'])
ap.add_argument('--verify-only',action='store_true')
a=ap.parse_args()
if not a.verify_only: a.directory.mkdir(parents=True,exist_ok=True)
for line in (pathlib.Path(__file__).parent/'INPUTS.tsv').read_text().splitlines():
    if not line or line.startswith('#'):continue
    group,name,expected,url=line.split('\t')
    if a.role not in (group,'all'):continue
    path=a.directory/name
    if not path.is_file() and not a.verify_only:
        with urllib.request.urlopen(url,timeout=60) as f: candidate=f.read(70_000_000)
        assert hashlib.sha256(candidate).hexdigest()==expected, f'Changed public bytes: {name}'
        path.write_bytes(candidate)
        time.sleep(0.3)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==expected, name
    print(f'{name}: OK')
