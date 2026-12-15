"""Recompute Phase-10 decisions with a fixed-width dynamic beam; no generated text redistributed."""
from features import *
import math,sys
def digest(ws):return hashlib.sha256(' '.join(ws).encode('utf8')).hexdigest()
class Beam:
 def __init__(self,data):
  self.vocab=set(data);self.one=Counter(data);self.n=len(data)
  self.ix=defaultdict(list)
  for w in self.vocab:
   for pair in classes(w):self.ix[pair].append(w.lower())
  self.two=Counter(zip(data,data[1:-1]));self.ctx=Counter(data[:-2])
  self.three=Counter(zip(data,data[1:],data[2:]))
 @lru_cache(None)
 def choices(self,pair):
  p,s=pair
  idx=next((key for key in ((p,s),(p,''),('',s)) if key in self.ix),None)
  slot=self.ix[idx] if idx is not None else [w for w,n in self.one.most_common(50)]
  return tuple(sorted(slot,key=lambda x:-self.one[x])[:20])
 @lru_cache(None)
 def score(self,a,b,c):
  if n:=self.three[a,b,c]:return math.log(n/self.two[a,b])
  if n:=self.two[b,c]:return math.log(.4*(n/self.ctx[b]))
  return math.log(.1*(self.one.get(c,1)/self.n))
 def decode(self,rows):
  states=[(0.,('<START>','<START>'))]
  for pair in rows:
   trial=[(cost-self.score(*prev[-2:],candidate),prev+(candidate,)) for cost,prev in states for candidate in self.choices(pair)]
   states=sorted(trial)[:15]
  return list(states[0][1][2:])
def compare(xs,ys):
 return dict(same=sum(a==b for a,b in zip(xs,ys)),first=next((i for i,(a,b) in enumerate(zip(xs,ys)) if a!=b),len(xs)),differences=[i+1 for i,(a,b) in enumerate(zip(xs,ys)) if a!=b])
def test(data,flags,full):
 q=default_excerpt();model=Beam(data)
 out={'hash_seed':os.environ.get('PYTHONHASHSEED'),'train':dict(tokens=len(data),vocabulary=len(model.vocab),fingerprint=digest(data),ends=flags),'checks':{}}
 page,seq,addresses,groups=ivtff()
 pre,suf,size,alpha=valid(seq)
 tag={w:parts(w,pre,suf) for ws in page.values() for w in ws}
 pool=defaultdict(list)
 for w,t in sorted(tag.items()):pool[(len(w),t)].append(w)
 alts={w:ws[(j+1)%len(ws)] for ws in pool.values() for j,w in enumerate(ws)}
 for f,ws in list(page.items())[:(10 if full else 1)]:
  pairs=[tag[x] for x in ws]
  answer=model.decode(pairs)
  info={'tokens':len(ws),'output_hash':digest(answer)}
  if f=='f1r':
   info.update(compare(q,answer[:len(q)]))
   info['candidate_absent']=[j+1 for j,word in enumerate(q) if word not in model.choices(pairs[j])]
   info['checksums']=dict(first27=digest(answer[:27]),candidate_size=[len(model.choices(k)) for k in pairs[:27]])
   info['noun3_18']=[answer[i]=='papaver' for i in (2,17)]
   info['stem_changes_excerpt']=[i+1 for i,x in enumerate(ws[:27]) if alts[x]!=x]
   info['noun_candidates']=[vals.index('papaver')+1 if 'papaver' in vals else 0 for vals in [model.choices(pairs[2]),model.choices(pairs[17])]]
   info['phrase_count']=sum(answer[j:j+7]=='est frigida et humida in primo gradu'.split() for j in range(len(answer)-6))
   info['vocabulary_with_ties']=[j+1 for j,x in enumerate(ws[:27]) if len(model.choices(tag[x]))==20 and model.one[model.choices(tag[x])[-1]]<=2]
  if full:
   zs=[alts[x] for x in ws]
   newpairs=[parts(w,pre,suf) for w in zs]
   assert pairs==newpairs
   assert all(len(a)==len(b) for a,b in zip(ws,zs))
   other=model.decode(newpairs)
   info.update(changes=sum(x!=y for x,y in zip(ws,zs)),replaced_output_hash=digest(other),same_output=other==answer)
   assert info['same_output']
  out['checks'][f]=info
 return out
if __name__=='__main__':
 assert os.environ.get('PYTHONHASHSEED') in [str(i) for i in range(10)]
 d,edges=corpus()
 print(json.dumps(test(d,edges,os.environ.get('PYTHONHASHSEED')=='0'),sort_keys=True,indent=2))
