"""Full published Phase13 page count, word frequencies and original seeded permutation statistic only. No new test."""
from passage import *
def test():
 pages,seq,loc,_=ivtff()
 pre,suf,*_=valid(seq)
 targets=sorted(f for f,names in byname.items() if names and len(pages.get(f,()))>=5)
 assert all(' ' not in name for f in targets for name in byname[f])
 W={};details={};pieces=[];alln=Counter();stem_count=Counter()
 for f,words in pages.items():
  if len(words)<5:continue
  out,miss=decode(f,words,pre,suf)
  W[f]={k for k in out if k}
  alln.update(dict(folios=1,words=len(words),unknown=out.count(None),cspmiss=miss))
  if f in targets:
   for i,y in enumerate(out):
    if y not in ('ruta','achillea'):continue
    p,m,s=decompose(words[i],pre,suf)
    pieces.append(dict(locus=loc[f][i],word=words[i],decoded=y,parts=[p,m,s],unspecified_prefix=bool(p and p not in sigla),unspecified_suffix=bool(s and s not in ends)))
  if f=='f53r':
   sig=latin('achillea')
   details[f]=dict(n=len(words),n_hit=out.count('achillea'),skeleton_slot=[(loc[f][i],w,out[i]) for i,w in enumerate(words) if sig in native(w) or sig in native(decompose(w,pre,suf)[1])])
 assert 'f48v' not in pages
 details['f48v']=dict(lang='B',excluded=True)
 def possible(f,v):
  if any(u in v for u in byname[f]):return True
  for u in byname[f]:
   if len(u)>4 and any(w.startswith(u[:max(4,len(u)-3)])for w in v):return True
  return False
 hit={f:{g for g,v in W.items() if possible(f,v)} for f in targets};a=sorted(f for f in hit if f in hit[f])
 rng=random.Random(42);table=Counter()
 for _ in range(10000):
  sampled=rng.sample(list(W),len(targets))
  table[sum(g in hit[f] for f,g in zip(targets,sampled))]+=1
 return dict(total=alln,expected=targets,names=len(targets),actual=a,candidates=pieces,author_permutation_counts=table,author_permutation_ge=sum(v for k,v in table.items() if k>=len(a))/10000,other_locations=details)
if __name__=='__main__':print(json.dumps(test(),ensure_ascii=False,sort_keys=True,indent=2))
