"""Checks fitted constraints using only saved results, with a second key generator
using direct letter permutations rather than membership profiles."""
from collections import Counter
from pathlib import Path
from itertools import permutations
import hashlib,json,os
def read(s):return json.load(open(s+'.json'))
def verifylocks():
 for n in ('LOCK','LOCK2'):
  h,p=Path(n).read_text().strip().split()
  assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
def brute(X,T):
 # Each selected x has the same length as its corresponding t.
 def go(i,K):
  if i==len(X):yield K;return
  free=[s for s in X[i] if s not in K]
  forced=[K[s]for s in X[i]if s in K]
  if Counter(forced)-Counter(T[i]):return
  remaining=sorted((Counter(T[i])-Counter(forced)).elements())
  if set(remaining).intersection(K.values()):return
  for opts in permutations(remaining):yield from go(i+1,K|dict(zip(free,opts)))
 return go(0,{})
def main():
 verifylocks()
 S=read('study')['results'];P=read('projection');R=read('shifts')
 T=('DICEBA','ACETO','LATO','ALITO','GAMBE','EBOLI')
 core=read('control')
 assert core['toy']==dict(decisions=1800,injective_counts=256)
 assert core['real']['true_key_survives']and core['real']['counts']['keys']==2
 for ed,(n,m,h,v) in {'IT':(12,83,198,176),'ZL':(6,51,198,185),'RF':(6,36,199,188)}.items():
  base=S[ed]['split']
  assert base['rank']['top'][0][0]=='daiin' and base['rank']['q_rank']>1
  assert not base['f78r']['all_six']
  for case in base['f78r']['nested_pairs']:assert not case['pair_counts_pass']
  assert base['bath']['all_six']==P[ed]['fitted_tuples']
  assert len(base['bath']['all_six'])==n and P[ed]['unique_pairs']==m
  for X in base['bath']['all_six']:
   assert len(list(brute(X,T)))==2
   for x,t in zip(X,T):
    V=base['bath']['preimages'][t][x]
    assert all(''.join(sorted(r[2]))==x for r in V)
    if t=='EBOLI':assert len(V)>=2
  assert sum(x[2]for x in P[ed]['counts'])==P[ed]['four_constraints_keys']
  assert sum(x[2]for x in P[ed]['counts']if x[3])==2*n
  r=R[ed]['counts']['bath']
  assert r['observed']==n and len(r['shifts'])==199
  assert h==r['nonzero']==sum(u!=0 for u in r['shifts'])
  assert v==r['gte']==sum(u>=n for u in r['shifts'])
  for k in S[ed]:
   if k=='input':continue
   for f in ('bath','f78r'):
    a=S[ed][k][f]['homophone_test']
    assert a['feasible']
    for t,(_,_,w)in zip(T+T[-1:],a['witness']):
     assert len(t)==len(w)and Counter(t)>=Counter(a['mapping'][c]for c in w if c!='?')
  assert S[ed]['envelope']['f78r']['free_sites_injective']['feasible']==(ed=='RF')
 assert not read('reduction')['observations']['envelope']['f78r']['unknown']['feasible']
 keys=[k for X in P['all_common']for k in brute(X,T)]
 assert len(keys)==6
 forced={s:v for s,v in keys[0].items()if all(k.get(s)==v for k in keys)}
 assert forced=={'e':'D','q':'C','o':'A','r':'T','k':'E','l':'L','a':'O'}
 print('OK: six common restricted keys, forced subset',dict(sorted(forced.items())))
if __name__=='__main__':main()
