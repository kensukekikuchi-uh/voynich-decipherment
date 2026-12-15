#!/usr/bin/env python3
"""Sensitivity checks against the archived experiment code. Reads pinned inputs only."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode=True

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def digest(data):
    return hashlib.sha256(data).hexdigest()

def syon(experiments,inputs):
    # Alternate interpretation of "stop on an intervening ambiguous entry":
    # on numbered rows, either name cell failing the one-word rule terminates
    # the link. Number gaps / re-headings / page breaks still behave as before.
    os.environ['VATNE_INPUT']=str(inputs)
    root=experiments/'round11-vatne'
    v=load(root/'gate.py','_vatne')
    frozen=json.loads((root/'gate.json').read_text())
    for name,record in frozen['sources'].items():
        assert digest((inputs/name).read_bytes())==record['sha256'], name
    original,rows,groups,links,eligible,usable=v.base()
    assert original==frozen['stages'] or all(
        value==frozen['stages'][key] for key,value in original.items() if key!='unsorted'
    )
    stoplinks=[]
    g=None
    oldpage=None
    for page,_,(num,b,r) in v.cells('syon',87,216):
        if oldpage!=page: g=None;oldpage=page
        if len(num)!=1 or not re.fullmatch(r'[0-9]+\.?',num[0]):
            g=None;continue
        b=' '.join(b);r=' '.join(r)
        if 'Π' in b:
            g=None
            if b.startswith('Π'):
                head=v.one(b[1:])
                if head and v.one(r.split(',')[0])==head: g=head
            continue
        if g:
            q=v.one(b);w=v.one(r)
            if not(q and w):
                g=None
            elif min(len(q),len(w))>=3 and q!=g and w!=g:
                stoplinks.append(g);g=None
    a=dict(original_alias_links=len(links),strict_alias_links=len(stoplinks),
        head_overlap=len(eligible),original_alias_overlap=len(usable),
        strict_alias_overlap=len(set(stoplinks)&{x[1] for x in rows.values()}))
    assert list(a.values())==[37,26,2,0,0], a
    return a

def quo(experiments,transcripts):
    os.environ['VOY_MARG_DATA']=str(transcripts)
    root=experiments/'round12-quo'
    q=load(root/'check.py','_quo')
    frozen=json.loads((root/'test.json').read_text())
    output={}
    getrows=q.getrows
    def retained(s):
        pattern=r'<(f[0-9]+[rv][0-9]*)\.([^,>]+),(.)([A-Z][a-z0-9])>\s*(.*)'
        for line in q.tx(s):
            if (m:=re.fullmatch(pattern,line.strip())) is None: continue
            page,n,_,typ,raw=m.groups()
            leaf=int(re.match(r'f([0-9]+)',page)[1])
            payload=re.sub(r'<(?:![^>]*|%|\$)>','',raw).replace(' ','')
            yield page,leaf,n,typ,re.split(r'\.|<->',payload)
    def compact(r):
        with43=r['heads']['with']
        return dict(P0_clean=with43['n'],qo=with43['initial']['qo'],
            qeo_exact=r['heads']['without43']['fullword']['qeo'],
            qeo_suffix_types=r['moves']['qeo->qo']['types'])
    for s in ('ZL','IT','VT','RF'):
        q.getrows=getrows
        a=q.run(s)
        # Normalize int JSON keys in the original generated dictionary.
        assert json.loads(json.dumps(a))==frozen[s], s
        q.getrows=retained
        b=q.run(s)
        output[s]=dict(braces_removed=compact(a),braces_retained=compact(b))
        assert compact(a)['qeo_exact']==compact(b)['qeo_exact']==0, s
        assert compact(a)['qeo_suffix_types']==compact(b)['qeo_suffix_types'], s
    assert [output[s]['braces_retained']['P0_clean'] for s in ('ZL','RF')]==[28482,28590]
    assert [output[s]['braces_retained']['qo'] for s in ('ZL','RF')]==[4726,4450]
    return output

def manifests(experiments):
    data=experiments/'round18-chornyi-transfer'
    return {f:digest((data/f).read_bytes()) if (data/f).exists() else None
       for f in ('SHA256SUMS','UPSTREAM-SHA256SUMS.txt')}

def kt(experiments,vm):
    # Capture temp output in memory; sensitivity.py does not modify either tree.
    code=r"""
import contextlib,hashlib,io,json,numpy as np
from pathlib import Path
from unittest.mock import patch
import sensitivity as t
baseline=t.D.joinpath("sensitivity.json").read_text()
observed=[]
def capture(path,s,*a,**kw):
 assert path.name=="sensitivity.json"
 observed.append(s)
 return len(s)
with patch.object(Path,"write_text",capture),contextlib.redirect_stdout(io.StringIO()):
 t.main()
diff=[]
def compare(a,b,where=""):
 if type(a)!=type(b):diff.append([where,a,b]);return
 if isinstance(a,dict):
  if set(a)!=set(b):diff.append([where,sorted(a),sorted(b)])
  for k in sorted(a.keys()&b.keys()):compare(a[k],b[k],where+"/"+k)
 elif isinstance(a,list):
  if len(a)!=len(b):diff.append([where,len(a),len(b)])
  for i,(x,y) in enumerate(zip(a,b)): compare(x,y,where+"/"+str(i))
 elif a!=b:diff.append([where,a,b])
compare(json.loads(baseline),json.loads(observed[0]))
print(json.dumps(dict(version=np.__version__,diff=diff,sha256=hashlib.sha256(observed[0].encode()).hexdigest())))
"""
    results={}
    for seed,threads in [(0,1),(1,1),(0,8)]:
        env=dict(os.environ,VM_ROOT=str(vm),PYTHONHASHSEED=str(seed),OPENBLAS_NUM_THREADS=str(threads))
        r=subprocess.check_output([sys.executable,'-B','-c',code],
            cwd=experiments/'round6-kt-choice',env=env,text=True)
        results[f'seed={seed};threads={threads}']=json.loads(r)
    return results

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--experiments',type=Path,required=True)
    p.add_argument('--vatne-input',type=Path,required=True)
    p.add_argument('--transcriptions',type=Path,required=True)
    p.add_argument('--vm-root',type=Path,help='Also run A139 with this upstream research tree')
    a=p.parse_args()
    r={'A015':syon(a.experiments.resolve(),a.vatne_input.resolve()),
       'A023':quo(a.experiments.resolve(),a.transcriptions.resolve()),
       'A055_dep':manifests(a.experiments.resolve())}
    if a.vm_root: r['A139']=kt(a.experiments.resolve(),a.vm_root.resolve())
    print(json.dumps(r,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
