"""Exploratory diagnostic after observing complete out-of-order line-level coverage.
Length in the folded alphabet; no morphology or recoding. No extra plaintext domain.
"""
import itertools,math
from parallel import *
def main():
 validate()
 out={}
 gg={g for ed in edits for _,p in sourcegroups(ed)for g in p}
 first=sourcegroups('ZL')[0][1];assert len(first)==10
 for m in ['line','page']:
  w,_=english(m);lex=mklex(w,'ij');r={}
  for n in [1,2,3,4]:
   a={};by={}
   for g in sorted(gg):
    want=0;bins=Counter()
    for v in range(1<<(len(g)-1)):
     p=[0]+[i for i in range(1,len(g)) if v>>(i-1)&1]+[len(g)]
     ways=math.prod(sum(len(x)>=n for x in lex(g[l:h])) for l,h in zip(p,p[1:]))
     bins[len(p)-1]+=ways;want+=ways
    a[g]=want
    if want:by[g]=min(k for k,b in bins.items()if b)
   r[str(n)]=dict(terms=len({x for x in w if len(x)>=n}),minimumTokens=dict(Counter(by.values())),any=sum(v>0 for v in a.values()),N=len(a),
        firstCovered=sum(a[g]>0 for g in first),firstPaths=math.prod(a[g]for g in first))
  assert r['1']['firstPaths']==load('parallel.json')[m]['ij_ZL_1']['blocks']['1.1.1']['independentPaths']
  out[m]=r
 save('fragment.json',out);print(out)
if __name__=='__main__':main()
