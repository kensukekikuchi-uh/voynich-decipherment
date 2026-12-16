#!/usr/bin/env python3
"""Post-primary diagnostics declared in ADDITIONAL.md, no original code execution."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse,csv,re
from study import FILES,rows,edges,SIMPLE,MAIN,tokenize,K

p=argparse.ArgumentParser()
p.add_argument('repo',type=Path);p.add_argument('old',type=Path);p.add_argument('out',type=Path)
a=p.parse_args()
a.out.mkdir(exist_ok=True,parents=True)
OLD='c7ffff9e1f3ecbec174e234c04f056b2bec14f8d722726c456f108e2c7060db5'
def lines(first,apos,text):
    if first:
        text=re.sub(r'\[([^\[\]]*)\]',lambda m:m.group(1).split(':')[0],text)
        text=re.sub(r'\{([^{}]*)\}',r'\1',text)
    if apos: text=text.replace("'","")
    return text

rr=[]
for name,entries in [('ZL3b',list(rows(a.repo/FILES['ZL'][0],FILES['ZL'][1]))),('ZL2b',list(rows(a.old,OLD)))]:
    for first,apos,edge,draw,thetitle in product((0,1),repeat=5):
        counts=Counter()
        for row in entries:
            if row.l!='B' or (row.kind[1:] not in MAIN and not(thetitle and row.kind[1:]=='Pt')):continue
            ss=tokenize(lines(first,apos,row.text),'split')
            for t in ss:
                if t.text in ('ol','or','aiin','daiin','al','ar'):counts[('marginal',t.text)]+=1
            for x,y in zip(ss,ss[1:]):
                if x.right!=y.left or x.right not in ('.',',','§') or (not draw and x.right=='§'):continue
                v,w=x.text,y.text
                if v in ('ol','or','al','ar') and w.startswith('k') and (edge or SIMPLE(w)): counts[('k',v)]+=1
                if w in ('aiin','daiin') and v.endswith('s') and (edge or SIMPLE(v)): counts[('s',w)]+=1
        rr.append([name,first,apos,edge,draw,thetitle,*[counts[('marginal',x)] for x in ('ol','or','aiin','daiin','al','ar')],
                   *[counts[('k',x)] for x in ('ol','or','al','ar')],*[counts[('s',x)] for x in ('aiin','daiin')]])
with (a.out/'author-method-sensitivity.tsv').open('w',newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow('version first_bracket_unbrace omit_apostrophe clear_edge_not_full_neighbor across_drawing with_Pt ol or aiin daiin al ar ol_k or_k al_k ar_k s_aiin s_daiin'.split())
    w.writerows(rr)

ee={v:edges(list(rows(a.repo/f,digest)),'split',False)[0] for v,(f,digest) in FILES.items()}
counts={v:Counter((e.p,e.j.text,e.k.text) for e in es if e.sep!='turn') for v,es in ee.items()}
pool=[]
for e in ee['ZL']:
    tok=(e.p,e.j.text,e.k.text)
    if (e.l=='B' and e.sep=='period' and e.isolated() and e.j.text=='ol' and e.k.text.startswith('t')
        and e.f not in ('f105v','f86v6','f33r')
        and all(counts[v][tok]==1 for v in FILES)):
        h=sha256((e.p+':'+e.j.text+':'+e.k.text+':'+str(e.j.idx)).encode()).hexdigest()
        pool.append((h,e))
with (a.out/'gallows-control.tsv').open('w',newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n'); w.writerow('hash f locus left_idx right_idx left right'.split())
    if pool:
        h,e=min(pool,key=lambda p:p[0]);w.writerow([h,e.f,e.p,e.j.idx,e.k.idx,e.j.text,e.k.text])

