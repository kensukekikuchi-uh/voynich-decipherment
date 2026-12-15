"""Compute prespecified image-specificity tests, no title, spelling or chronology information input."""
from sheets import H,PAIRS,sha,json
from collections import Counter,defaultdict
from functools import lru_cache
from fractions import Fraction
from math import factorial
S=list(PAIRS);F=['f'+str(i)+s for i in range(33,41) for s in 'rv']
A=(593,594)
scores={'vms':{},'jac':{},'nap':{}}
def read(part):
 src=json.loads((H/('records'+part+'.json')).read_text())['images']
 vals=(H/(part+'.txt')).read_text().split()
 assert len(vals)==len(src)
 for i,x in enumerate(vals):
  assert len(x)==8
  assert all(c in avail+'?' for c,avail in zip(x,['123','01','123','1234','123','120','0123','0123'])),x
  z=[r for r in src.values() if r['masked']==part+str(i+1).zfill(2)]
  assert len(z)==1
  r=z[0]
  scores[r['domain']][r['code']]=x
def dist(a,b):
 z=list(zip(a,b));k=sum('?' not in c for c in z)
 if k<5:return None
 return sum(0.5 if '?' in c else int(c[0]!=c[1]) for c in z)
assert dist('11111111','1111222?')==3.5
assert dist('11111111','1111????') is None and dist('???11111','???11111')==1.5
def mat(a,b):
 return {i:{j:dist(scores[a][i],scores[b][j]) for j in S} for i in (F if a=='vms' else S)}
def rank(m,key):
 if m.get(key) is None:return {'known':sum(y!=None for y in m.values()),'rank':None}
 x=m[key];better=sum(y!=None and y<x for y in m.values());tie=sum(y==x for y in m.values());known=sum(y!=None for y in m.values())
 return {'known':known,'dist':x,'better':better,'tied_inc':tie,'rank':1+better+(tie-1)/2,'first':not better and tie==1,'share':1/tie if not better else 0}
def hist(m):
 # Exact random relabeling of column indices, lower sum of midranks is stronger. Diagnostic only, require complete matrix.
 if any(None in row.values() for row in m.values()):return None
 cost=[[int(2*rank(row,j)['rank']) for j in S] for row in m.values()]
 obs=sum(z[i] for i,z in enumerate(cost))
 @lru_cache(None)
 def null(mask):
  if not mask:return Counter({0:1})
  i=len(cost)-mask.bit_count()
  n=Counter()
  for j,c in enumerate(cost[i]):
   if mask>>j&1:
    for r,v in null(mask^(1<<j)).items():n[r+c]+=v
  return n
 totals=null((1<<len(cost))-1)
 den=sum(totals.values());assert den==factorial(len(S))
 num=sum(v for k,v in totals.items() if k<=obs)
 return dict(rank_sum=obs/2,expected=len(S)*(len(S)+1)/2,lt_eq=num,all=den,p=num/den)
def pairdist(row,a):
 return None if any(row[i] is None for i in a) else min(row[i] for i in a)
def reverse(row,a):
 s=pairdist(row,a);other=[row[i] for i in S if i not in a]
 if s is None or None in other:return None
 return s<min(other)
def control(a,b):
 m=mat(a,b)
 ranks={k:rank(v,k) for k,v in m.items()}
 wins=[k for k,r in ranks.items() if r['known']==len(S) and r.get('first')]
 far={k:reverse(m[k],A) for k in A}
 return dict(matrix=m,ranks=ranks,count=len(wins),wins=wins,shares=sum(r.get('share',0) for r in ranks.values() if r['known']==len(S)),target_closer=far,passed=len(wins)>=6 and all(far.values()),permutation=hist(m))
def test(a):
 m=mat('vms',a)
 def trial(z):
  f={k:pairdist(row,z) for k,row in m.items()}
  r=rank(f,'f37v')
  return dict(d=f,f37v=r,inverse=reverse(m['f37v'],z),passed=bool(r['known']>=12 and r.get('first') and reverse(m['f37v'],z)))
 other={str(i)+'-'+str(S[(idx+1)%len(S)]):trial((i,S[(idx+1)%len(S)])) for idx,i in enumerate(S)}
 key='-'.join(map(str,A));assert other[key]==trial(A)
 return dict(matrix=m,target=other[key],all_pairs=other)
def main():
 read('X');read('V')
 assert sorted(scores['vms'])==F and sorted(scores['jac'])==S and sorted(scores['nap'])==S
 z={'blind':scores,'jac_nap':control('jac','nap'),'nap_jac':control('nap','jac'),'jac':test('jac'),'nap':test('nap')}
 z['passed']=all(z[i]['passed'] for i in ('jac_nap','nap_jac')) and all(z[i]['target']['passed'] for i in ('jac','nap'))
 for k in ('jac_nap','nap_jac'):
  print(k,{i:q for i,q in z[k].items() if i not in ('matrix','ranks')})
 for k in ('jac','nap'):
  print(k,z[k]['target'],[i for i,r in z[k]['all_pairs'].items() if r['passed']])
 print('all',z['passed'])
 dest=H/'report.json'
 dest.write_text(json.dumps(z,indent=1)+'\n')
 print(sha(dest.read_bytes()))
if __name__=='__main__':main()
