"""Fixed thirteen labels; rank-only comparison to attested names. No semantic decoder.
Source references and manual input recipe in README.md. See PLAN.md.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from pathlib import Path
import json,os,sys,unicodedata,math,re,hashlib
import numpy as np

IDs=(1,17,10,3,8,2,6,13,18,19,20,22,21)
pairs=(('Bell','Sh'),('Skt','Sh'),('Dh','Sh'),('V7','Bell'),('V7','Sh'),('Pali','Bell'),('Pali','Sh'))
def norm(w):
 return re.sub('[^a-z]','',unicodedata.normalize('NFKD',w.lower())).replace('w','v')
def sha(data):return hashlib.sha256(data).hexdigest()
def read(root):
 src=(root/'m30paper7.md').read_bytes()
 assert sha(src)=='c4c4c25c3772709320be77a70cfa537e060661e795805d9fda672620c4ce5223'
 a={'V7':{},'Pali':{}}
 for l in src.decode().splitlines()[721:734]:
  v,p,i=l.split('|')[1:4]
  a['V7'][int(i)]=norm(v);a['Pali'][int(i)]=norm(p.split('(')[0])
 assert tuple(a['V7'])==IDs
 return a
def read_manual(path,a):
 manual=json.loads(Path(path).read_text())
 for name in ['Bell','Sh','Skt','Dh']:
  words=[norm(w) for w in manual[name]]
  assert len(words)==27 and min(map(len,words))>0
  a[name]=dict(enumerate(words,1))
 return a
@lru_cache(None)
def lev(a,b):
 p=list(range(len(b)+1))
 for i,x in enumerate(a):
  q=[i+1]
  for j,y in enumerate(b):
   q.append(min(q[-1]+1,p[j+1]+1,p[j]+int(x!=y)))
  p=q
 return p[-1]
def make(a):
 def col(k):
  return sha(' '.join(a[k].values()).encode())
 def score(x,y):return round(Fraction(1000*lev(x,y),max(len(x),len(y))))
 return {'hashes':{k:col(k) for k in a},'dist':{x+' to '+y:[[score(a[x][i],a[y][j]) for j in range(1,28)] for i in IDs] for x,y in pairs}}
def exact(matrix):
 # Sparse masks; each array contains the full integer-cost distribution for the mask.
 # Values in 64 bits hold 13! at worst. Keep only adjacent layers of subset lattice.
 n=len(matrix)
 d={0:np.ones(1,dtype=np.int64)}
 for i,row in enumerate(matrix):
  # shift costs by row-min, scaled DP supports repeated distance ties, no interpolation.
  lo=min(row); rr=[int(x-lo) for x in row];mx=max(rr)
  p={}
  for m,b in d.items():
   for j,x in enumerate(rr):
    if m>>j&1:continue
    mask=m|(1<<j)
    if mask not in p: p[mask]=np.zeros(len(b)+mx,dtype=np.int64)
    p[mask][x:x+len(b)]+=b
  d=p
 b=d[(1<<n)-1]
 v=sum(int(m[i]-min(m)) for i,m in enumerate(matrix))
 assert int(b.sum())==math.factorial(n)
 return dict(better=int(b[:v].sum()),tied=int(b[v]),at_least_as_close=int(b[:v+1].sum()),total=int(b.sum()),fraction=int(b[:v+1].sum())/math.factorial(n))
def calc(m):
 details=[]
 for i,row in zip(IDs,m):
  x=row[i-1]
  details.append(dict(station=i,cost=x,rank_min=1+sum(z<x for z in row),rank_max=sum(z<=x for z in row),
                      best=[j+1 for j,z in enumerate(row) if z==min(row)]))
 total=sum(d['cost'] for d in details)
 turns=[sum(row[(a*(i-1)+off)%27] for i,row in zip(IDs,m)) for a in (1,-1) for off in range(27)]
 assert total==turns[0]
 reduced=[[row[i-1] for i in IDs] for row in m]
 return dict(sum_cost=total,n_exact=sum(d['cost']==0 for d in details),
             n_best=sum(d['rank_min']==1 for d in details),n_unique_best=sum(d['rank_max']==1 for d in details),
             n_circle_better=sum(z<total for z in turns),n_circle_tied=turns.count(total),n_circle_total=len(turns),
             assignment=exact(reduced),candidates=details)
if __name__=='__main__':
 for m in (
 [[0,1,2],[1,0,1],[2,1,0]],
 [[2,1,2,3],[2,3,1,4],[1,1,1,1],[1,2,3,4]],
 [[0,0],[0,0]]):
  vals=[sum(m[i][j] for i,j in enumerate(w)) for w in permutations(range(len(m)))]
  assert exact(m)['at_least_as_close']==sum(v<=vals[0] for v in vals)
 a=read(Path(os.environ['VOY_MARG_DATA']))
 path=Path('distance.json')
 if len(sys.argv)>1:
  obs=make(read_manual(sys.argv[1],a))
  if path.exists():assert obs==json.loads(path.read_text())
  else:path.write_text(json.dumps(obs,indent=1)+'\n')
 data=json.loads(path.read_text())
 for k in ('V7','Pali'):assert sha(' '.join(a[k].values()).encode())==data['hashes'][k]
 out={p:calc(m) for p,m in data['dist'].items()}
 print(json.dumps(out,ensure_ascii=False,indent=1))
