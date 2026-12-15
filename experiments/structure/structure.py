#!/usr/bin/env python3
"""Blind-by-folio analysis of local order in the Voynich MS, Beinecke 408.
Python >=3.10 + numpy only. See README for scope. No output is a translation."""
from __future__ import annotations
import re, collections as co, math, hashlib, json, sys, csv
from pathlib import Path
from dataclasses import dataclass,replace
from itertools import groupby
import numpy as np

HERE=Path(__file__).resolve().parent
FILES={'ZL':(HERE.parent/'ZL3b-n.txt' if (HERE.parent/'ZL3b-n.txt').exists() else HERE/'ZL3b-n.txt'),'IT':HERE/'IT2a-n.txt','VT':HERE/'VT0e-n.txt','RF':HERE/'RF1b-e.txt'}
HASHES=dict(ZL='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',IT='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',VT='e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426',RF='e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782')
@dataclass(frozen=True)
class Line:
    page:str; no:int; folio:int; quire:str; hand:str; lang:str; ill:str; par:bool; end:bool; plus:bool; words:tuple; seps:tuple
    def group(self): return (self.page,self.hand)
def read(src='ZL',split=False,strict=True,compounds=False):
    path=FILES[src]
    if HASHES[src]!=hashlib.sha256(path.read_bytes()).hexdigest(): raise ValueError('Different source: '+str(path))
    out=[]; pages={}; hand=None
    for l in path.read_text(encoding='latin1').splitlines():
        if not l.startswith('<'): continue
        m=re.match(r'^<(f[^.>]+)>',l)
        if m:
            pg=m[1];props=dict(re.findall(r'\$(\w)=(.)',l));hand=props.get('H','?')
            pages[pg]=props;continue
        h=re.search(r'<@H=(.)>',l)
        if h:hand=h[1]
        m=re.fullmatch(r'<(f[^.>]+)\.(\d+),(.)(P0)>\s*(.*)',l)
        if not m: continue
        p,num,pos,typ,t=m.groups();assert pg==p
        fol=re.search(r'^f(\d+)',p)
        if not fol:continue
        par='<%>' in t;end='<$>' in t
        x=re.sub(r'<~>','?',t.replace('<->','|'))
        x=re.sub(r'<[^>]*>','',x)
        x=re.sub(r'\[([^\]:]*)(?::[^\]]*)?\]',r'?' if strict else r'\1',x)
        x=x.replace('{','').replace('}','').replace("'",'')
        if not split:x=x.replace(',','')
        fields=re.split(r'([|.,])',x)
        def good(w):
            if not re.fullmatch('[a-z]+',w): return ''
            if compounds:
                for a,b in [('ckh','K'),('cth','T'),('cph','P'),('cfh','F'),('ch','C'),('sh','S')]:w=w.replace(a,b)
            return w
        words=tuple(map(good,fields[::2]));seps=tuple(fields[1::2])
        out.append(Line(p,int(num),int(fol[1]),props.get('Q','?'),hand,props.get('L','?'),props.get('I','?'),par,end,pos=='+',words,seps))
    return out
def align(src='ZL',**kwargs):
    # VT and RF omit paragraph tags. Only for those two, restrict to ZL's same-page/same-locus P0 sequence.
    ls=read(src,**kwargs)
    if src in ('VT','RF'):
        z={(l.page,l.no):l for l in read()}
        ls=[replace(l,par=z[l.page,l.no].par,end=z[l.page,l.no].end) for l in ls if (l.page,l.no) in z]
    return ls

def cross(a,b):
    return a.group()==b.group() and b.no==a.no+1 and b.plus and not a.end and not b.par
def pairs(lines):
    """For testing ordinary last->initial transfer under changes of order. No self-pairs."""
    pairs=co.defaultdict(list)
    def add(name,l,x,y):
        if x and y:
            pairs[name].append((l,x,y))
    for l in lines:
        w=l.words;n=len(w)
        for i,sep in enumerate(l.seps):
            x,y=w[i],w[i+1];name={'.':'within',',':'uncertain','|':'drawing'}[sep]
            add(name,l,x,y)
            if name=='within':
                add('reverse',l,y,x)
                add('odd_lines' if l.no%2 else 'even_lines',l,x,y)
                if 0<i<n-2: add('interior',l,x,y)
                if i==0:add('after_first',l,x,y)
                if i==n-2:add('before_last',l,x,y)
                if i>0 and l.seps[i-1]=='.':add('skip_one',l,w[i-1],y)
                if i>1 and l.seps[i-2:i]==('.','.'):add('skip_two',l,w[i-2],y)
                if i+1<n-1 and l.seps[i+1]=='|':add('before_drawing',l,x,y)
                if i>0 and l.seps[i-1]=='|':add('after_drawing',l,x,y)
    for a,b in zip(lines,lines[1:]):
        if a.group()!=b.group() or b.no!=a.no+1:continue
        u,v=a.words,b.words
        if not cross(a,b):
            if a.end and b.par: add('paragraph',a,u[-1],v[0])
            continue
        add('line',a,u[-1],v[0]);add('line_backwards',a,v[-1],u[0]);add('line_RR',a,u[-1],v[-1]);add('line_LL',a,u[0],v[0])
        if len(u)>1 and len(v)>1:
            add('line_prev',a,u[-2],v[0]);add('line_next',a,u[-1],v[1]);add('line_both',a,u[-2],v[1])
        for x,y in zip(u[1:-1],v[1:-1]):add('vertical_left',a,x,y)
        for x,y in zip(u[-2:0:-1],v[-2:0:-1]):add('vertical_right',a,x,y)
    return pairs
def code(s):
    return ord(s)-65
K=58
def pairarray(row,kind='standard'):
    return np.array([(l.folio,l.page[1:],l.hand,l.lang,l.quire,l.ill,code(x[-1]),code(y[0])) for l,x,y in row],dtype=[('f',int),('p','U10'),('h','U2'),('l','U2'),('q','U2'),('i','U2'),('x',int),('y',int)])
def count(x,y):
    return np.bincount(x*K+y,minlength=K*K).reshape(K,K)
def table(train,alpha=30):
    c=count(train['x'],train['y']);p=(c.sum(0)+0.5)/(c.sum()+0.5*K)
    return np.log2((c+alpha*p)/(c.sum(1,keepdims=True)+alpha)/p)
def crosstab(train,fold='folio'):
    field,groups=('f',range(5)) if fold=='folio' else ('q',np.unique(train['q']))
    folds=train[field]%5 if field=='f' else train[field]
    return {k:table(train[folds!=k]) for k in groups}
def boot(blocks,rng,iters=4000):
    a=np.asarray(blocks,dtype=float)
    if not len(a):return [None,None]
    i=rng.integers(len(a),size=(iters,len(a)))
    d=a[i].sum(axis=1)
    return np.round(np.percentile(d[:,0]/d[:,1],[2.5,97.5]),5).tolist()
def evalrows(ar,tabs,rng,nperm=0,fold='folio'):
    # Each log-likelihood ratio is computed from disjoint leaves. Then center by page x hand pair marginals retained exactly.
    if not len(ar):return None
    groups=co.defaultdict(list);bf=co.defaultdict(lambda:np.zeros(2));bq=co.defaultdict(lambda:np.zeros(2))
    # for each page-hand, derangement not required: expected score of unrestricted permutation.
    null=np.zeros(nperm)
    for j,(f,p,h,la,q,ill,x,y) in enumerate(ar):
        groups[(f,p,h,q)].append(j)
    base=adj=0.;used=0;raw=0
    for (f,p,h,q),ii in groups.items():
        z=ar[ii];x=z['x'];y=z['y'];tab=tabs[f%5 if fold=='folio' else q]
        obs=tab[x,y].sum()
        raw+=obs
        if len(x)<2:continue
        used+=len(x)
        nx=np.bincount(x,minlength=K);ny=np.bincount(y,minlength=K)
        off=nx@tab@ny/len(x)
        base+=off;adj+=obs;bf[f]+=np.array([obs-off,len(x)]);bq[q]+=np.array([obs-off,len(x)])
        if nperm:
            zz=rng.permuted(np.tile(y,(nperm,1)),axis=1)
            null+=tab[x[None,:],zz].sum(1)
    if not used:return dict(n=len(ar),used=0)
    res=dict(n=len(ar),used=used,folios=len(bf),quires=len(bq),uncentered=round(float(raw/len(ar)),5),shuffled=round(float(base/used),5),delta=round(float((adj-base)/used),5),CI_folio=boot(list(bf.values()),rng),CI_quire=boot(list(bq.values()),rng),positive_folios=sum(int(v[0]>0) for v in bf.values()),folds=[round(float(sum(v[0] for f,v in bf.items() if f%5==a)/max(1,sum(v[1] for f,v in bf.items() if f%5==a))),5) for a in range(5)])
    if nperm:
        res.update(p_plus=round((int((null>=adj-1e-8).sum())+1)/(nperm+1),6),p_minus=round((int((null<=adj+1e-8).sum())+1)/(nperm+1),6))
    return res
def one_run(src='ZL',split=False,strict=True,compounds=False,full=False,fold='folio'):
    lines=align(src,split=split,strict=strict,compounds=compounds)
    pp=pairs(lines);train=pairarray(pp['interior']);tabs=crosstab(train,fold)
    rng=np.random.default_rng(411735)
    totals=dict(lines=len(lines),pages=len(set(l.page for l in lines)),folios=len(set(l.folio for l in lines)),slots=sum(len(l.words) for l in lines),words=sum(bool(w) for l in lines for w in l.words),train_pairs=len(train))
    res={}
    for k,rr in pp.items():
        if not full and k not in ('within','reverse','uncertain','drawing','line','skip_one'):continue
        ar=pairarray(rr);res[k]=evalrows(ar,tabs,rng,nperm=1999 if full else 0,fold=fold)
        if full and k in ('within','drawing','line','interior'):
            for col in ['h','l','i']:
                for j in sorted(set(ar[col])):
                    if (ar[col]==j).sum()>=60:
                        res[k+'_'+col+'_'+j]=evalrows(ar[ar[col]==j],tabs,rng,fold=fold)
    return {'totals':totals,'results':res}
def main():
    stats={}
    for tag,opts in [('primary',dict(full=True)),('leave_quire_out',dict(fold='quire')),('merged_glyphs',dict(compounds=True)),('uncertain_split',dict(split=True)),('first_reading',dict(strict=False)),('IT',dict(src='IT')),('VT',dict(src='VT')),('RF',dict(src='RF'))]:
        stats[tag]=one_run(**opts)
        print(tag,stats[tag]['totals'])
        for k,r in stats[tag]['results'].items():
            if r and r['used']:print(k, r['n'],r['used'],r['delta'],r['CI_folio'],r['uncentered'],r.get('p_plus',''))
    (HERE/'structure.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
