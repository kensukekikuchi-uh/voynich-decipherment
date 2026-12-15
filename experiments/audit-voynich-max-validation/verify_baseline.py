#!/usr/bin/env python3
"""No imports of an experiment script and no writes to a historical package."""
from collections import Counter
from pathlib import Path
import argparse,csv,hashlib,posixpath,re,subprocess,sys

ROOT=Path(__file__).resolve().parent
SHA=re.compile(r'([0-9a-f]{64}) [ *](.+)')

def hashed(data):
    return hashlib.sha256(data).hexdigest()

def annotated(data):
    for row in data.decode('utf-8').splitlines():
        m=SHA.fullmatch(row)
        if not m: raise ValueError('Bad SHA256SUMS line: '+repr(row))
        digest,name=m.groups()
        if name.startswith('/') or '..' in name.split('/'): raise ValueError('Unsafe name: '+name)
        yield digest,name

def verify(queue,git,local):
    for row in queue:
        q=tuple(row[k] for k in ('id','experiment','baseline','archive_commit','manifest_sha256'))
        aid,pkg,baseline,commit,manifest=q
        def gitget(path):
            ref=f'{commit}:experiments/{pkg}/{path}'
            ans=subprocess.run(['git','-C',str(git),'cat-file','blob',ref],capture_output=True,check=True)
            return ans.stdout
        def localget(path):
            return (local/pkg/path).read_bytes()
        get=gitget if baseline=='archived' else localget
        checked,mismatch,missing=0,[],[]
        try:
            raw=get('SHA256SUMS')
            actual=hashed(raw)
        except (OSError,subprocess.CalledProcessError):
            yield (*q,'-',0,'-','SHA256SUMS');continue
        for digest,name in annotated(raw):
            name=posixpath.normpath(name)
            try:
                data=get(name)
            except (OSError,subprocess.CalledProcessError):
                missing.append(name);continue
            if hashed(data) != digest:
                mismatch.append(name)
            else:
                checked+=1
        yield (*q,actual,checked,';'.join(mismatch) or '-', ';'.join(missing) or '-')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--git',required=True,type=Path)
    p.add_argument('--local',required=True,type=Path)
    args=p.parse_args()
    with (ROOT/'queue.tsv').open(encoding='utf-8') as f:
        queue=list(csv.DictReader(f,delimiter='\t'))
    assert len(queue)==len({r['id'] for r in queue})==43
    out=csv.writer(sys.stdout,delimiter='\t',lineterminator='\n')
    out.writerow(('id','experiment','baseline','archive_commit','expected_manifest_sha256','actual_manifest_sha256','checked_file_count','mismatch','missing'))
    out.writerows(verify(queue,args.git,args.local))
if __name__=='__main__': main()
