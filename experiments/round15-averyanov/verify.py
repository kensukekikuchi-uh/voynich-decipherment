#!/usr/bin/env python3
"""Verify offline file hashes; optionally recompute scientific claims in a temporary directory."""
import argparse,hashlib,os,json,gzip,subprocess,sys,tempfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ARCH='c01688ebd93e9f6dc99a06dee26f13e27f71054c6672a0cbcc43af32f2865fc2'
LINK='https://zenodo.org/api/records/23671045/files/voynich_replication_v1.zip/content'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    if not __debug__:raise SystemExit('Disable python -O to verify.')
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group()
    group.add_argument('--archive',type=Path)
    group.add_argument('--fetch',action='store_true')
    p.add_argument('--experiments',action='store_true',help='repeat profile permutations and all positive controls; requires the archive')
    p.add_argument('--toys',action='store_true',help='also run scipy-based small brute-force guards; requires the archive')
    a=p.parse_args()
    files=0
    for x in (ROOT/'SHA256SUMS').read_text().splitlines():
        expected,name=x.split(maxsplit=1)
        assert digest(ROOT/name)==expected,name
        files+=1
    assert files>20
    d=json.loads((ROOT/'optima.json').read_text())
    assert len(d)==24
    for c in d.values():
        for t in ('literal','freeo','rekey'):assert c[t]['upper']==c[t]['lower']
    print(f'{files} archive-side files have matching hashes. 24 subsets × 3 fitting models have coincident endpoints.')
    if not(a.archive or a.fetch):
        if a.experiments or a.toys:p.error('Use --archive ZIP or --fetch.')
        print('For independent source reconstruction and integer proof use --archive PATH_TO_ZIP or --fetch.')
        return
    with tempfile.TemporaryDirectory()as q:
        cwd=Path(q)
        if a.fetch:
            from urllib.request import urlopen
            with urlopen(LINK,timeout=80)as req:buf=req.read(3400000)
            src=cwd/'source.zip';src.write_bytes(buf)
        else:src=a.archive.resolve()
        assert digest(src)==ARCH,'unexpected release hash'
        env=dict(os.environ,AVZIP=str(src),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
        for r in (*ROOT.glob('*.py'),*[ROOT/x for x in ['charges.json','terminals.json','achieved.json','lower.json','extra.json']]):
            shutil.copyfile(r,cwd/r.name)
        tasks=[('grid','grid'),('audit','bounds'),('proof','optima'),('positions','positions')]
        if a.experiments:tasks += [('proxy','proxy'),('recover','recovery power')]
        if a.toys:tasks.append(('toys','toys'))
        for k,results in tasks:
            run=subprocess.run([sys.executable,'-B',k+'.py'],cwd=cwd,env=env,capture_output=True,text=True)
            if run.returncode:raise SystemExit(run.stderr+'\n'+run.stdout[-900:])
            for f in results.split():
                name=f+'.json'
                assert json.loads((cwd/name).read_text())==json.loads((ROOT/name).read_text()),f
            if k=='recover':
                n='counterfactuals.jsonl.gz'
                assert gzip.decompress((cwd/n).read_bytes())==gzip.decompress((ROOT/n).read_bytes())
            print(k, 'recomputed and matched')
if __name__=='__main__':main()
