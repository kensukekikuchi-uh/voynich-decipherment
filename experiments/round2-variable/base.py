"""Read and prepare literal raw EVA with no inner word boundaries. No table found here is a translation."""
from pathlib import Path
import sys,json,hashlib,collections as C, re, subprocess, random, itertools
from dataclasses import dataclass,replace
from xml.etree import ElementTree as ET
from statistics import mean
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from cipher import ALPH, A, norm,lm,nt,solve,sha,write
from external import independent
HOME=Path(__file__).resolve().parent
SRC='dseayqoirlnmfpktgch'
assert len(set(SRC))==len(SRC)==19
assert sha(HOME/'r2_folds.json')=='466e277eeecfeedb5978abd5010bcec7299bc3b1a0e594152b9b42e16c3fbf0b'
assert sha(HOME/'prereg.txt')=='778aa4f56d66ce9be15db067c792db1b6da6b303cd43a5b55391b31c20424e6f'
assert sha('ZL3b-n.txt')=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
GROUP=json.loads((HOME/'r2_folds.json').read_text())
@dataclass(frozen=True)
class Row:
    page:str
    loc:str
    group:str
    fold:str
    raw:str
    left:str
    right:str
    marks:tuple
    gold:tuple=()
    @property
    def comma(self):return any(x[1]==',' for x in self.marks)
    def render(self):
        m=C.defaultdict(list)
        for pos,s in self.marks:m[pos].append(s)
        return self.left+'.'+''.join(''.join(m[pos])+x for pos,x in enumerate(self.raw))+''.join(m[len(self.raw)])+'.'+self.right
def take():
    result=[]
    for row in Path('ZL3b-n.txt').read_text('latin-1').splitlines():
        m=re.fullmatch(r'<([^>,.]+)\.([^>]+),.(P.)>\s*(.*)',row)
        if not m:continue
        pg,n,t,body=m.groups()
        z=GROUP[pg];cls=z['phase']
        if cls=='excluded':continue
        s=re.sub(r'<[^>]*>','',re.sub(r'<[~-]>','.',body)).strip()
        cells=[w for w in s.split('.') if w]
        if len(cells)<4 or not all(re.fullmatch('['+SRC+']+',w.replace(',',''))for w in cells):continue
        raw='';marks=[]
        for c in '.'.join(cells[1:-1]):
            if c in '.,':marks.append((len(raw),c))
            else:raw+=c
        rr=Row(pg,n,z['bifolium'],cls,raw,cells[0],cells[-1],tuple(marks))
        assert rr.render()=='.'.join(cells)
        result.append(rr)
    return result
def select(rows,f):return [r for r in rows if r.fold==f]
def metadata(rows):
    return dict(lines=len(rows),glyphs=sum(len(r.raw)for r in rows),
                groups=len(set(r.group for r in rows)),pages=len(set(r.page for r in rows)),
                comma_lines=sum(r.comma for r in rows),comma_glyphs=sum(len(r.raw)for r in rows if r.comma),
                layout_hash=hashlib.sha256(repr([(r.page,r.loc,r.left,r.right,r.marks,len(r.raw))for r in rows]).encode('ascii')).hexdigest())
def parse(s,active):
    out=[];i=0
    while i<len(s):
        k=i+1+(s[i]in active)
        if k>len(s):return None
        out.append(s[i:k]);i=k
    return tuple(out)
def leaves(rows,active):
    obs=C.Counter()
    for r in rows:
        result=parse(r.raw,active)
        if result is None:raise ValueError('partial parse')
        obs.update(result)
    return obs
def scan(rows,cap=23):
    b='\n'.join(r.raw for r in rows)+'\n'
    v=subprocess.check_output([str(HOME/'scan'),str(cap)],input=b.encode()).decode()
    out={};counts=C.Counter()
    for line in v.splitlines():
        m,n,p,a,h=map(int,line.split())
        active=''.join(s for i,s in enumerate(SRC)if a>>i&1)
        counts[active]+=1
        if active in out:
            assert out[active]['symbols']==n and out[active]['double_occurrences']==p;continue
        obs=leaves(rows,active)
        assert len(obs)==n and sum(z for k,z in obs.items()if len(k)==2)==p
        out[active]=dict(symbols=n,double_occurrences=p,raw_double_fraction=2*p/sum(map(lambda r:len(r.raw),rows)),
                          represented_occurrences=sum(obs.values()),observed_leaves=dict(sorted(obs.items())))
    for k,v in out.items():v['equivalent_masks']=counts[k]
    assert ''in out
    return dict(cap=cap,feasible_masks=sum(counts.values()),distinct_active=len(out),max_double_fraction=max(v['raw_double_fraction']for v in out.values()),parses=out)
if __name__=='__main__':
    rows=take();out={}
    for f in ('train','validation','test','pooled'):
        r=rows if f=='pooled' else select(rows,f)
        out[f]=metadata(r)
        print(f,out[f])
        if f in ('train','pooled'):
            a=scan(r);out[f]['scan']=a
            print('feasible masks, unique active sets, max fraction',a['feasible_masks'],a['distinct_active'],a['max_double_fraction'])
            print([(k,z['symbols'],z['double_occurrences']) for k,z in a['parses'].items()][:50])
    write(HOME/'structure.json',out)

