import random,json
from matches import *
def sig(w):
 d={}
 return tuple(d.setdefault(s,len(d)) for s in w)
def score(tab,forms,counts,labels):
 C=Counter();L=set()
 for s,w in forms:
  x=s.translate(tab)
  if x in counts:
   C[w]+=counts[x]
   if x in labels:L.add(w)
 return (len(C),max(C.values(),default=0),len(L),max((C[w] for w in L),default=0))
def test():
 ix=indexes(False)['both']
 cw=Counter(w.encode() for w,_ in ix['ALL'])
 label={w.encode() for w,_ in ix['P.Lf']}
 signatures={sig(w) for w in cw}
 pool={w for p in sorted(root.glob('m42get*.html')) for w in words(dict(read_sheet(p))['nahuatl'],False) if len(w)>=3 and spell(w)}
 assert len(pool)==197
 raw={(v.encode(),w) for w in sorted(pool) for v in spell(w)}
 forms=sorted((s,w) for s,w in raw if sig(s) in signatures)
 assert len(raw)==14834
 counts=Counter(c for w,_ in ix['ALL'] for c in w)
 limits=[1000,10,0];groups=[[] for _ in limits]
 for c in alphabet:
  groups[next(i for i,n in enumerate(limits) if counts[c]>=n)].append(c)
 assert [len(g) for g in groups]==[16,4,5]
 groups=[''.join(g) for g in groups]
 truth=score(bytes(range(256)),forms,cw,label)
 assert truth==(1,52,1,52),truth
 B=8191
 out={'N':B,'truth':truth,'preserved_groups':groups,'retained_by_signature':len(forms)}
 for seed,what,gs in [(420017,'free',[alphabet]),(420018,'strata',groups)]:
  gen=random.Random(seed)
  src=''.join(gs).encode()
  scores=[]
  for _ in range(B):
   dest=''.join(''.join(gen.sample(g,len(g))) for g in gs).encode()
   scores.append(score(bytes.maketrans(src,dest),forms,cw,label))
  res=[]
  for k,x in enumerate(truth):
   v=sorted(s[k] for s in scores)
   b=sum(r>=x for r in v)
   res.append(dict(obs=x,ge=b,share=b/B,plus1=(b+1)/(B+1),median=v[B//2],q95=v[int(B*.95)]))
  out[what]=res
 return out
if __name__=='__main__':print(json.dumps(test(),indent=2,sort_keys=True))
