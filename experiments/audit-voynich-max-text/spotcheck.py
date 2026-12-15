#!/usr/bin/env python3
"""Post-hoc audit of feature robustness in A050; no new image reading.
Usage: python -B spotcheck.py PATH_TO_round18-herbal-specificity
Only the archived ordinal feature cards and their masked IDs enter this audit.
"""
from pathlib import Path
from collections import Counter
from itertools import combinations
from hashlib import sha256
import json
import sys
P=Path(sys.argv[1])
checks={}
for line in (P/'SHA256SUMS').read_text().splitlines():
    h,f=line.split(maxsplit=1); checks[f]=h
def frozen(f):
    b=(P/f).read_bytes()
    assert sha256(b).hexdigest()==checks[f],(f,'wrong A050 version')
    return b.decode()
D={}
for part in ('V','X'):
    codes=frozen(part+'.txt').split()
    for row in json.loads(frozen('records'+part+'.json'))['images'].values():
        D.setdefault(row['domain'],{})[row['code']]=codes[int(row['masked'][1:])-1]
assert sorted(map(len,D.values()))==[12,12,16]
inf=float('inf')
def d(a,b,col):
    p=[(a[i],b[i]) for i in col]
    if sum('?' not in z for z in p)<5:return inf
    return sum(1 if '?' in z else 2*(z[0]!=z[1]) for z in p)  # scale x2
def cross(a,b,col):
    return sum(d(s,D[b][k],col)<min(d(s,v,col) for j,v in D[b].items() if j!=k)
               for k,s in D[a].items())
def ranks(col):
    ans=[]
    for target in ('jac','nap'):
        scores={f:min(d(v,D[target][n],col) for n in (593,594)) for f,v in D['vms'].items()}
        u=scores['f37v']
        known=sum(t<inf for t in scores.values())
        if u==inf: ans.append(None); continue
        counter=sum(t<u for t in scores.values())
        tied=sorted(f for f,t in scores.items() if t==u)
        ans.append({'rank_first_in_tie':1+counter,'rank_last_in_tie':counter+len(tied),
                    'total_comparable':known,'distance':u/2,'ties':tied})
    return ans
n=0;viable=0;single=0;both6=0;cap=0;tied=[];counts=Counter();full={}
for k in range(5,9):
    for cols in combinations(range(8),k):
        cs=(cross('jac','nap',cols),cross('nap','jac',cols))
        cap=max(cap,min(cs));both6+=min(cs)>=6;n+=1
        obs=ranks(cols)
        if k==8:full=dict(cross=cs,ranks=obs)
        if not all(obs):continue
        viable+=1;counts[k]+=1
        if any(r['rank_last_in_tie']==1 for r in obs):single+=1
        if any(r['rank_first_in_tie']==1 for r in obs):
            tied.append(dict(features=[j+1 for j in cols],cross=cs,ranks=obs))
assert (n,viable,single,both6,cap,len(tied))==(93,58,0,0,5,4)
assert full['cross']==(6,4) and full['ranks'][0]['rank_first_in_tie']==8 and full['ranks'][0]['rank_last_in_tie']==10
print(json.dumps(dict(n_masks=n,comparable_masks=viable,by_size=counts,both_control_at_least_six=both6,
                      best_worse_direction_control=cap,single_first=single,joint_first_masks=tied,full=full,
                      scope='Post-hoc; same fixed ordinal ratings. Neither controls nor features are independent replications.'),indent=1,ensure_ascii=False))

