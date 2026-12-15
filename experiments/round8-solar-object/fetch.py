#!/usr/bin/env python3
"""Verify pinned primary photos and teaching corpus. Uses only stdlib."""
import argparse
import hashlib
import json
import pathlib
import shutil
import urllib.request

def dig(file):
    with file.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('--check-only',action='store_true')
    arg.add_argument('--inputs',type=pathlib.Path)
    a=arg.parse_args()
    root=pathlib.Path(__file__).resolve().parent
    s=json.loads((root/'sources.json').read_text())
    inputs=a.inputs or root/'inputs'
    inputs.mkdir(parents=True,exist_ok=True)
    for k, src in (s['images'] | s['corpora']).items():
        target=inputs/k
        if target.exists() and dig(target)==src['sha256']:
            print('verified',k)
            continue
        workspace_corpus={'ZL3b-n.txt':root.parent/'ZL3b-n.txt','IT2a-n.txt':root.parent/'calendar/IT2a-n.txt'}
        path=workspace_corpus.get(k)
        if path and path.exists() and dig(path)==src['sha256']:
            if not a.check_only:
                shutil.copyfile(path,target)
            print('verified',k,'(workspace copy)')
            continue
        if a.check_only:
            raise SystemExit('missing file or hash mismatch: '+k)
        req=urllib.request.Request(src['url'],headers={'User-Agent':'public manuscript collation'})
        tmp=target.with_suffix('.part')
        with urllib.request.urlopen(req,timeout=60) as r, tmp.open('wb') as f:
            shutil.copyfileobj(r,f)
        if dig(tmp)!=src['sha256']:
            tmp.unlink()
            raise SystemExit('wrong hash; do not silently substitute input: '+k)
        tmp.replace(target)
        print('verified new',k)
    for k,f in [('geometry_frozen_sha256','ROLES.md'),('plan_frozen_sha256','PLAN.md')]:
        if dig(root/f)!=s[k]:
            raise SystemExit('preregistration hash differs: '+f)

if __name__=='__main__':
    main()
