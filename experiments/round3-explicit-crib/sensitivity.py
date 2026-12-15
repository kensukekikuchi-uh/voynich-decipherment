#!/usr/bin/env python3
"""Exploratory sensitivity: carry unreadable IVTFF slots, and test the rest of the manuscript."""
from word_test import H,D,TRANS,fetch,shape,eva,parse
import json,re,sys
from collections import Counter
from itertools import product
def allrows(f,mode,split):
    for row in (D/f).read_text(encoding='latin1').splitlines():
        m=re.match(r'^<([^>.,]+)\.(\d+),([^>]+)>\s*(.*)$',row)
        if not m:continue
        p,n,tag,x=m.groups()
        zone='Q20' if re.fullmatch(r'f(?:10[3-9]|11[0-5])[rv]|f116r',p) else 'other'
        x=re.sub(r'<[^>]*>','',x.replace('<->','.'))
        x=re.sub(r'\[([^:\]]+):([^\]]+)\]',lambda m:'?' if mode=='reject' else m[1+(mode=='last')],x)
        x=re.sub(r'@\d+;','?',x)
        x=re.sub(r"[{}']",'',x).replace(',','.' if split else '')
        yield zone,p+'.'+n,tag,[s for s in x.split('.') if s]
def possible(w):
    # Each ? hides exactly one grouped unit. Arbitrarily many different unobserved
    # symbols may be supplied but a known interior collision is never allowed.
    if len(w)!=9:return False
    if '?' not in [w[0],w[-1]] and w[0]!=w[-1]:return False
    known={z for z in [w[0],w[-1]] if z!='?'}
    inside=w[1:-1].replace('?','')
    return len(inside)==len(set(inside)) and set(inside).isdisjoint(known)
def scan(rows,k,expect):
    out={}
    for zone in ['Q20','other']:
        z=[(line,tag,words) for region,line,tag,words in rows if region==zone]
        if zone=='Q20':
            assert [(line,[t if re.fullmatch('[a-z]+',t) else '?' for t in words]) for line,tag,words in z]==[(line,words) for line,p,b,e,words in expect]
        got=[];could=[];s=Counter()
        for line,tag,words in z:
            for i,w in enumerate(words,1):
                s['slots']+=1
                v=eva(w,k)
                if not re.fullmatch(r'[a-z?]+',w):
                    s['irregular_excluded']+=1;continue
                item=[line,tag,i,w,v]
                if '?' in w:
                    s['contains_unknown']+=1
                    if len(v)==9:s['nine_contains_unknown']+=1
                    if possible(v):could.append(item)
                else:
                    if len(v)==9:s['nine']+=1
                    if shape(v):got.append(item)
        d=dict(lines=len(z),summary=dict(s),exact=got,unknown_compatible=could)
        out[zone]=d
    return out
def run():
    assert all(possible(w) for w in ('mendacium','?endacium','mendaciu?','????a????','mcn?zdhsm'))
    assert all(not possible(w) for w in ('?ennaciu?','mendaciuo','mendacm??','?endaciuu','????'))
    src={f:fetch(f,'https://www.voynich.nu/data/'+f) for f in TRANS}
    res={}
    for f in TRANS:
        for mode in (['first','reject','last'] if f.startswith('ZL') else ['first']):
            for split in (True,False):
                rows=list(allrows(f,mode,split));expect=parse(f,split,mode)
                for k in range(4):
                    key=f.split('.')[0]+'/'+mode+'/'+('split' if split else 'join')+'/'+str(k)
                    d=res[key]=scan(rows,k,expect)
                    if key.endswith('/first/split/0'):print(key,[(a,v['summary'],len(v['exact']),len(v['unknown_compatible'])) for a,v in d.items()])
    summary={}
    for zone in ['Q20','other']:
        for take in ['exact','unknown_compatible']:
            positions=sorted({r[0] for v in res.values() for r in v[zone][take]})
            ranges=[len(v[zone][take]) for v in res.values()]
            summary[zone+'/'+take]=dict(cells=sum(n>0 for n in ranges),range=[min(ranges),max(ranges)],line_ids=positions)
    print(summary)
    (H/'sensitivity.json').write_text(json.dumps(dict(sources=src,records=['line','type','slot','raw-or-?','grouped'],summary=summary,results=res),ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':run()

