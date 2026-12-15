#!/usr/bin/env python3
"""Materialize exact archive bytes into a new directory. Never changes the Git archive."""
import argparse, hashlib, io, pathlib, re, shutil, subprocess, tarfile
from tempfile import mkdtemp

A='d000f39b92bcbe8adba34e9676d1c8616de22814'
F='experiments/audit-structure/AUDIT.tsv'
O='experiments/audit-structure/OMISSIONS.tsv'
PICKS={'A025','A037','A041','A049','A069','A073','A101','A113','A121'}
DEPS={
 'A037':['round12-hannig-terms','round5-face-repeat','round11-italian-key'],
 'A041':['round12-hannig-terms','round5-face-repeat','round11-italian-key','round2-balnea'],
 'A049':['round17-chornyi','round12-hannig-terms','round5-face-repeat','round11-italian-key'],
 'A069':['round20-bhati'],
}
def git(repo,*a):
    return subprocess.check_output(['git','-C',str(repo),*a])

def sha(b):
    return hashlib.sha256(b).hexdigest()

def manifest(f):
    return {p:h for h,p in (line.split('  ',1) for line in f.read_text().splitlines())}
def read_rows(repo):
    import csv
    r=list(csv.DictReader(git(repo,'show',A+':'+F).decode().splitlines(),delimiter='\t'))
    om=list(csv.DictReader(git(repo,'show',A+':'+O).decode().splitlines(),delimiter='\t'))
    rows={v['id']:v for v in r if v['id'] in PICKS}
    assert rows.keys()==PICKS
    omissions={x:[z for z in om if z['id']==x] for x in sorted(PICKS)}
    return rows,omissions

def check_extract(repo,base,rows):
    z,*other=[*rows]
    sha256=sha((base/z['experiment']/'SHA256SUMS').read_bytes())
    assert sha256==z['manifest_sha256'],(z['id'],sha256,z['manifest_sha256'])
    k=manifest(base/z['experiment']/'SHA256SUMS')
    assert all(sha((base/z['experiment']/p).read_bytes())==h for p,h in k.items())
    return k

def main():
    ps=argparse.ArgumentParser(description=__doc__)
    ps.add_argument('repo',type=pathlib.Path)
    ps.add_argument('upstream',type=pathlib.Path)
    ps.add_argument('into',type=pathlib.Path,help='must not exist')
    args=ps.parse_args()
    repo=args.repo.resolve(); upstream=args.upstream.resolve(); into=args.into.resolve()
    into.mkdir()
    rows,omissions=read_rows(repo)
    import json
    out={}
    for a,r in rows.items():
        c=r['archive_commit']; name=r['experiment']; loc=into/a; loc.mkdir()
        dirs=(name,*DEPS.get(a,()))
        tar=git(repo,'archive','--format=tar',c,*('experiments/'+p for p in dirs))
        with tarfile.open(fileobj=io.BytesIO(tar)) as tf:
            assert all(m.isfile() or m.isdir() for m in tf), a
        with tarfile.open(fileobj=io.BytesIO(tar)) as tf:
            tf.extractall(path=loc,filter='data')
        exp=loc/'experiments'
        clean=check_extract(repo,exp,[r])
        archive=exp/name
        assert all(not (archive/z['file']).exists() for z in omissions[a])
        out[a]={'case':name,'pin':c,'archive_manifest_sha256':r['manifest_sha256'],
                'archive_entries_verified':len(clean),'original_block':r['decision'],
                'missing_markers_in_clean':{z['file']:z['sha256_from_upstream_manifest'] for z in omissions[a]},
                'recovered_main':{}, 'recovered_dependencies':{}}
        # Preserve both a clean snapshot and a separate scratch overlay; no links to mutable files.
        overlay=loc/'overlay'; shutil.copytree(exp,overlay)
        for did in dirs:
            dst=overlay/did
            up=dst/'UPSTREAM-SHA256SUMS.txt'
            if not up.exists(): continue
            expected=manifest(up)
            source_dir=upstream/did
            source_manifest=source_dir/'SHA256SUMS'
            if source_manifest.is_file():
                assert sha(up.read_bytes())==sha(source_manifest.read_bytes()),(a,did)
            allowed={z['file']:z['sha256_from_upstream_manifest'] for z in omissions[a]} if did==name else {'START':expected.get('START')}
            for f,h in allowed.items():
                if not h: continue
                assert f in ('START','SECONDARY-START','READER-START','LOCK','LOCK2','LOCK3','LOCK4','LOCK5')
                assert expected[f]==h and re.fullmatch('[0-9a-f]{64}',h)
                if (dst/f).exists():
                    assert sha((dst/f).read_bytes())==h
                    continue
                b=(source_dir/f).read_bytes()
                assert sha(b)==h and len(b)<10000
                (dst/f).write_bytes(b)
                d=out[a]['recovered_main' if did==name else 'recovered_dependencies']
                d[did+'/'+f]={'sha256':h,'bytes':len(b)}
        assert len(out[a]['recovered_main'])==len(omissions[a])
        if omissions[a]:
            out[a]['upstream_manifest_sha256']=sha((archive/'UPSTREAM-SHA256SUMS.txt').read_bytes())
    p=into/'stage-evidence.json'
    p.write_text(json.dumps(out,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print(p)
if __name__=='__main__':main()
