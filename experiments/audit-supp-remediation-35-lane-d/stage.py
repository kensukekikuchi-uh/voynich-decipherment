#!/usr/bin/env python3
"""Reproduce eight exact baselines in a new scratch directory, never the archive itself."""
import argparse,csv,hashlib,io,json,pathlib,re,shutil,subprocess,tarfile,tempfile
B='d000f39b92bcbe8adba34e9676d1c8616de22814'
PICKS={'A015','A035','A055','A058','A139','A146','A166','A171'}
TABLES=('audit-voynich-max-text/audit.tsv','audit-voynich-max-validation/findings.tsv')
EXTRA={'A055':('round18-chornyi-transfer','round17-chornyi','round12-hannig-terms','round11-italian-key','round5-face-repeat'),
       'A139':('round5-steno','round4-word-coarsening')}
ALLOWED={'A015':{'LOCK'},'A035':{'LOCK','CLOCK.lock','counterfactuals.jsonl.gz'},
         'A055':{'START','BLIND'},'A058':set(),'A139':set(),'A146':set()}
def sha(data):return hashlib.sha256(data).hexdigest()
def digest(p):return sha(p.read_bytes())
def git(p,*q): return subprocess.check_output(['git','-C',str(p),*q])
def parse(data):
    r={}
    for line in data.decode().splitlines():
        h,f=line.split(maxsplit=1)
        assert re.fullmatch('[a-f0-9]{64}',h) and not f.startswith('/') and ('..' not in pathlib.Path(f).parts or f in {'../round12-hannig-terms/study.py','../round5-face-repeat/triples.py'})
        r[f]=h
    return r
def allgood(d,filename='SHA256SUMS'):
    m=parse((d/filename).read_bytes())
    for f,h in m.items():assert digest(d/f)==h,(d,f)
    return m
def extract(repo,c,dirs,dst):
    tar=git(repo,'archive','--format=tar',c,*['experiments/'+f for f in dirs])
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        assert all(m.isdir() or m.isfile() for m in t)
        t.extractall(dst,filter='data')
    return dst/'experiments'
def copy_exact(src,dst,h):
    assert src.is_file() and digest(src)==h
    assert not dst.exists()
    raw=src.read_bytes()
    assert sha(raw)==h
    dst.write_bytes(raw)
    return {'sha256':h,'bytes':len(raw)}
def manifest(d):return parse((d/'UPSTREAM-SHA256SUMS.txt').read_bytes())
def oldmanifest(p,up,exp):
    original=p/'UPSTREAM-SHA256SUMS.txt'
    assert (up/exp/'SHA256SUMS').read_bytes()==original.read_bytes()
    return original
def a055_recover(a,work,clean,up):
    out={}
    deps=('round18-chornyi-transfer','round17-chornyi','round12-hannig-terms')
    for dep in deps:
        w=work/dep; o=oldmanifest(w,up,dep)
        mm=parse(o.read_bytes())
        allow={'START','READER-START','ANCHOR','READERS'} if dep==deps[0] else {'START'}
        found={k:h for k,h in mm.items() if not (w/k).exists()}
        assert found.keys()==allow,(dep,found)
        for f,h in found.items():
            out.setdefault(dep,{})[f]=copy_exact(up/dep/f,w/f,h)
        assert allgood(w,'UPSTREAM-SHA256SUMS.txt')==mm
    w=work/deps[0];p=w/'SHA256SUMS';old=w/'UPSTREAM-SHA256SUMS.txt'
    out[deps[0]]['nested_manifest']={'before':digest(p),'after':digest(old)}
    assert digest(p)==digest(clean/deps[0]/'SHA256SUMS')
    assert digest(old)=='bfaba38ec77a02d35656a3f6d231be9752af893cab03373e00fbe6d7a36956af'
    p.write_bytes(old.read_bytes())
    assert digest(p)==out[deps[0]]['nested_manifest']['after']
    return out
def main():
    ke=argparse.ArgumentParser(description=__doc__);ke.add_argument('archive',type=pathlib.Path)
    ke.add_argument('upstream',type=pathlib.Path)
    ke.add_argument('stage',type=pathlib.Path,help='new directory under the system temp folder')
    a=ke.parse_args();r=a.archive.resolve();u=a.upstream.resolve();s=a.stage.resolve()
    assert s.is_relative_to(pathlib.Path(tempfile.gettempdir()).resolve())
    assert not s.is_relative_to(r) and not s.is_relative_to(u)
    s.mkdir()
    z={}
    for f in TABLES:
        src=git(r,'show',B+':experiments/'+f)
        for x in csv.DictReader(io.StringIO(src.decode()),delimiter='\t'):
            if x['id'] in PICKS:
                assert x['id'] not in z
                x['table']=f;x['table_sha256']=sha(src);z[x['id']]=x
    assert set(z)==PICKS
    summary={}
    for a,row in sorted(z.items()):
        k=row['experiment'];c=row['archive_commit'];d=s/a;d.mkdir()
        frozen=c=='-'
        obs={'case':k,'archive_commit':c,'baseline':row['baseline'],'prior_table':row['table'],'prior_table_sha256':row['table_sha256'],
             'decision':row.get('status',row.get('判定')),
             'pinned_manifest_sha256':row['manifest_sha256']}
        if frozen:
            original=u/k
            assert digest(original/'SHA256SUMS')==row['manifest_sha256']
            mm=allgood(original)
            clean=d/'experiments';clean.mkdir();cc=clean/k;cc.mkdir()
            for f,h in mm.items():copy_exact(original/f,cc/f,h)
            copy_exact(original/'SHA256SUMS',cc/'SHA256SUMS',row['manifest_sha256'])
            obs['frozen_source_note']='current local bytes exactly match original audit baseline; later Git was not substituted'
            obs['later_archive_ref_not_baseline']=row.get('later_archive_ref_not_baseline')
        else:
            if a=='A139':
                # A139 currently needs distribution as a sibling code input only.
                deps=tuple(n for n in EXTRA[a] if git(r,'ls-tree','-d',c,'experiments/'+n).strip())
            else:deps=EXTRA.get(a,())
            clean=extract(r,c,(k,*deps),d)
            assert digest(clean/k/'SHA256SUMS')==row['manifest_sha256']
            mm=allgood(clean/k)
            assert allgood(clean/k)==mm
        obs['baseline_entries_verified']=len(mm)
        work=d/'overlay';shutil.copytree(clean,work)
        if not frozen:
            m=manifest(clean/k);oldmanifest(clean/k,u,k)
            obs['upstream_manifest_sha256']=digest(clean/k/'UPSTREAM-SHA256SUMS.txt')
            missing={f:h for f,h in m.items() if not (clean/k/f).exists()}
            assert missing.keys()==ALLOWED[a],(a,missing)
            obs['excluded_from_git']=missing
            obs['restored_files']={f:copy_exact(u/k/f,work/k/f,h)for f,h in missing.items()}
            allgood(work/k,'UPSTREAM-SHA256SUMS.txt')
        if a=='A055':
            # Preserve an intermediate copy for the predictive failure after only direct missing files.
            shutil.copytree(work,d/'direct-only')
            obs['restored_dependencies']=a055_recover(a,work,clean,u)
        summary[a]=obs
    (s/'stage-evidence.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print(s/'stage-evidence.json')
if __name__=='__main__':main()

