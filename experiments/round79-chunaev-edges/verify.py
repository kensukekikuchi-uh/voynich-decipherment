#!/usr/bin/env python3
# Direct pair enumeration, not imports from study.py.
import hashlib,json,sys,re
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

path=Path(sys.argv[1]); data=path.read_bytes()
assert hashlib.sha256(data).hexdigest()=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
r=defaultdict(list)
for line in data.decode('latin1').splitlines():
    head,sep,body=line.partition('>')
    if not sep or not head.startswith('<') or ',' not in head:continue
    loc,section=head[1:].split(',',1)
    face,*part=loc.split('.')
    if section[1:]!='P0' or len(part)!=1 or not part[0].isdigit() or not re.fullmatch(r'f\d+[rv]',face):continue
    body=re.sub(r'<.*?>','',body.strip().replace('<->','.'))
    words=[t.strip() for t in body.split('.') if t.strip()]
    if words:r[face].append(words)

@lru_cache(maxsize=None)
def judge(a,b):
    if a==b:return (True,False)
    if abs(len(a)-len(b))!=1:return (False,False)
    if len(a)>len(b):a,b=b,a
    # one source letter can always be described as addition in the longer string.
    i=next((k for k in range(len(a)) if a[k]!=b[k]),len(a))
    if b[:i]+b[i+1:]!=a:return(False,False)
    if not ((i==0 and b[i]=='o')or(0<i<len(a) and b[i]=='e')):return(False,False)
    t={u+v for u,v in zip(a,a[1:])};s={u+v for u,v in zip(b,b[1:])}
    return(False,20*len(t&s)>=3*len(t|s) and bool(t|s))

total=[[0,0,0,0] for _ in range(3)] # n, opportunities, exact, one of four named edits
for f,rows in r.items():
    history=[]
    for w in rows:
        for i,v in enumerate(w):
            valid=bool(re.fullmatch('[a-z]+',v))
            if valid and len(history)==25 and len(w)>=3:
                k=0 if not i else 2 if i+1==len(w) else 1
                total[k][0]+=1
                actual=[p for p in history if p is not None]
                total[k][1]+=len(actual)
                ans=[judge(p,v) for p in actual]
                for j in (0,1):total[k][j+2]+=any(q[j] for q in ans)
            history=(history+[v if valid else None])[-25:]
ref=json.loads(Path(sys.argv[2]).read_bytes())['manuscript']['ZL']['past25']
assert total==[[n,o,h[0],h[1]] for n,o,h in zip(ref['target'],ref['known_source_slots'],ref['hits_by_role'])]
print('Strict ZL direct recount, rows first/interior/final: targets, known sources, exact, named edits:',total)
