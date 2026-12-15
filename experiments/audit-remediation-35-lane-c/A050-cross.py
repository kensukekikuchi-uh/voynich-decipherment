#!/usr/bin/env python3
"""Run in the lane pack (stdlib); save JSON to reproduce all crossed raw scores.
Compare conditional visual resemblance, NOT taxonomic identity or linguistic meaning.
One unknown costs 1 half-unit even when both unknown, min5 known; 2=one full mismatch."""
from pathlib import Path
from itertools import product
from collections import Counter
import csv,json
B=Path(__file__).parent
def table(p):
    return {r['frame']:r for r in csv.DictReader((B/p).read_text().splitlines(),delimiter='\t')}
v=table('A050-votes.tsv')
k=table('A050-KEY.tsv')
assert set(v)==set(k) and len(v)==15
m={di:{r['code']:v[n] for n,r in k.items() if r['domain']==di} for di in ['nap','jac','vms']}
readers=['Source','Cipher']
assert all(len(x[p])==8 and all(c in a+'?' for c,a in zip(x[p],['123','01','123','1234','123','120','0123','0123'])) for x in v.values() for p in readers)
def d(x,y):
    q=list(zip(x,y)); known=sum('?' not in t for t in q)
    return None if known<5 else sum(1 if '?' in (a,b) else 2*(a!=b) for a,b in q)
def rank(ds,a):
    if ds[a] is None:return None
    return [sum(x is not None and x<ds[a] for x in ds.values()),sum(x==ds[a] for x in ds.values())]
def calibrate(a,b,ar,br):
    mat={i:{j:d(r[ar],s[br]) for j,s in sorted(m[b].items())} for i,r in sorted(m[a].items())}
    eligible=[r for r,z in mat.items() if None not in z.values()]
    w=[i for i in eligible if rank(mat[i],i)==[0,1]]
    l={i:rank(z,i) for i,z in mat.items()}
    return dict(eligible=eligible,unique=w,against_fixed_3_of_6=len(w)>=3,ranks=l,matrix=mat)
score={}
nt={}
for ar,br in product(readers,repeat=2):
    score[ar+' Jacob -> '+br+' Naples']=calibrate('jac','nap',ar,br)
    score[ar+' Naples -> '+br+' Jacob']=calibrate('nap','jac',ar,br)
    for di in ['jac','nap']:
        mat={i:{j:d(r[ar],s[br]) for j,s in sorted(m[di].items())} for i,r in sorted(m['vms'].items())}
        z={i:(None if any(q is None for q in [j['593'],j['594']]) else min(j['593'],j['594'])) for i,j in mat.items()}
        f=mat['f37v']; other=[v for k,v in f.items() if k not in ['593','594']]
        rev=None if z['f37v'] is None or None in other else z['f37v']<min(other)
        nt[ar+' VMS -> '+br+' '+di]=dict(matrix=mat,dist_target_pair=z,rank_f37v_better_tied=rank(z,'f37v'),reverse_closer_than_every_other=rev)
agre={}
for scope in ['nap','jac','vms','ALL']:
    rr=[r for n,r in v.items() if scope=='ALL' or k[n]['domain']==scope]
    agre[scope]=[dict(Counter('unknown' if '?' in [a,b] else 'equal' if a==b else 'different' for a,b in ((r['Source'][p],r['Cipher'][p]) for r in rr))) for p in range(8)]
print(json.dumps(dict(dual_direction=score,native_diagnostic=nt,agreement=agre),sort_keys=True,indent=2))
