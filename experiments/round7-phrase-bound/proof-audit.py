"""Audit exact dual witnesses with literal substring sets and Python integers.
No floating point, no optimizer, no factors.py and no NumPy used here."""
from streams import *
from functools import lru_cache
import gzip
from time import monotonic
B=8;UNIT=10**6
def weight(n,rule,r):
 assert type(r)is int and r>0
 if rule=='floor':return n//r
 assert rule=='trim';return max(n-r,0)
class Input:
 def __init__(self,x):
  self.x=x;self.seq=alphabet(x);self.names=dict(zip(x,self.seq,strict=True))
  self.freq=Counter(a for a in x if not a.startswith('?'))
  self.u=len(x)-sum(self.freq.values())
  assert all(x.count(z)==1 for z in set(x)-set(self.freq))
 @lru_cache(None)
 def n_occ(self,arr):
  p=''.join(self.names[k]for k in arr);i=0;m=0
  while True:
   i=self.seq.find(p,i)
   if i<0:break
   m+=1;i+=1
  return m
 @lru_cache(None)
 def tiling(self,w,j,q,r):
  assert 1<=w<=6 and 0<=j<w
  c=Counter(zip(*(iter(self.x[j:]),)*w))
  lhs=Counter();total=0
  for tile,f in c.items():
   if any(x.startswith('?')for x in tile):continue
   x=weight(f,q,r);total+=x
   for a in tile:lhs[a]+=x
  return lhs,total
class Target:
 def __init__(self,t):
  self.t=t
 @lru_cache(32)
 def stats(self,i,j,k):
  assert 0<=i<=j<=len(self.t) and 1<=k<=12
  grams=Counter(self.t[p:p+k]for p in range(i,j-k+1))
  return Counter(grams.values())
def audit(source,t,i,j,cert,stats):
 stats['bounds']+=1
 # Need sum lambda_j lhs_j >= objective. Any nonnegative residual is supplied by
 # l_g<=B+1, e_g<=B. A negative residual is harmless because l,e>=0.
 lengths=Counter({a:n*UNIT for a,n in source.freq.items()});excess=Counter()
 cost=0
 for p,kind,*other in cert['terms']:
  stats[kind]+=1
  assert type(p)is int and p>0
  if kind=='per':
   a,=other;assert a in source.freq
   lengths[a]-=p;excess[a]+=p;cost+=p
  elif kind=='E':
   assert not other
   for a in source.freq:excess[a]-=p
   cost+=p*B
  elif kind=='rep':
   s,f,k=other
   assert type(f)is int and 1<=len(s)<=12 and f==source.n_occ(tuple(s))
   mx=max(t.stats(i,j,k),default=0)
   assert f>mx and f>=2
   for a in s:
    assert a in source.freq
    lengths[a]-=p
   cost+=p*(k-1)
  else:
   assert kind=='tile'
   w,o,q,r,k=other
   letters,banks=source.tiling(w,o,q,r)
   for a,d in letters.items():lengths[a]-=p*d
   total=sum(cnt*weight(v,q,r)for v,cnt in t.stats(i,j,k).items())
   cost+=p*(total+(k-1)*banks)
 residual=sum(max(0,v)for v in lengths.values())*(B+1)+sum(max(0,v)for v in excess.values())*B
 assert residual==cert['residual'] and cert['bound']==(cost+residual)//UNIT+4*source.u
 return cert['bound']
def controls(refs,checks,old,stats):
 # Construct the three historical streams from scratch and regenerate the shuffled letter controls.
 pat=''.join((P/'PASINI.txt').read_text().split())
 inputs={'Pasini':[st.ABC.find(x)+1 for x in pat]}
 for j,rows in enumerate(st.ro()):inputs[f'R{j+1}']=list(itertools.chain.from_iterable(rows))
 targets={}
 for name,vals in inputs.items():
  out=[];n=0;h={str(k):v for k,v in st.KEY.items()}
  for a in vals:
   if a:out.append(str(a))
   else:n+=1;out.append('?'+str(n));h[out[-1]]='?'
  targets[name]=tuple(out),h
 for name,v in refs.items():
  x,key,_=synthetic(v)
  targets[name]=tuple(map(str,x)),{str(k):z for k,z in key.items()}
 rng=random.Random(141118)
 for name,(x,h)in targets.items():
  source=Input(x);pt=''.join(h[k]for k in x)
  fields=checks['controls'][name];assert len(pt)==fields['length']and source.u==fields['U']
  shuffled=list(pt);rng.shuffle(shuffled);other=''.join(shuffled)
  assert sig(other)==old['controls'][name]['shuffleHash']
  for tag,v in [('true',pt),('shuffle',other)]:
   cert=fields[tag]
   ans=audit(source,Target(v),0,len(v),cert,stats)
   if tag=='true':assert ans>=len(v)
   starts=[0]+list(itertools.accumulate(len(h[g])for g in x))
   mismatches=0;distinct=0
   for g in source.freq:
    chunks=[v[starts[j]:starts[j+1]]for j,u in enumerate(x)if u==g]
    if len(set(chunks))>1:distinct+=1
    mismatches+=len(chunks)-max(Counter(chunks).values())
   assert cert['alignment']==dict(inconsistent=mismatches,conflictingSymbols=distinct)
   if tag=='shuffle':
    stats['shuffleRuledOutWithoutLengths']+=int(ans<len(v))
    stats['shuffleRuledOutWithLengths']+=int(mismatches>0)
def main():
 vals=json.loads(gzip.decompress((D/'factors.gz').read_bytes()))
 old=json.loads((D/'intervals.json').read_text());src=json.loads((D/'sources.json').read_text())
 prim=json.loads((D/'checks.json').read_text());checks=json.loads((D/'factor-checks.json').read_text())
 refs,fi=corpus()
 sets={name:Input(trans(*name.split(':')[:3])[0])for name in src if name.endswith(':full')}
 assert len(sets)==18 and set(vals)==set(refs)==set(old['data'])and fi==prim['viennaFiles']
 for name,q in sets.items():assert sig(q.x)==src[name]['inputHash'] and q.u==src[name]['U']
 cstats=Counter();controls(refs,checks,old,cstats);result=Counter();stats=Counter()
 for name,ref in refs.items():
  assert sig(ref)==prim['controls'][name]['inputHash']
  target=Target(ref);tic=monotonic();n=len(ref)
  assert set(sets)==set(vals[name])
  for key,s in sets.items():
   row=vals[name][key];m=len(s.x);floor=(90*m+99)//100;maxlen=old['data'][name][key]['maxBoth']
   assert floor==row['floor']and row['maxBoth']==maxlen
   if n<floor:status='short'
   elif maxlen<floor:status='LZ'
   elif audit(s,target,0,n,row['whole'],stats)<floor:status='freq-whole'
   else:
    prev=-1;top=0
    for cd in row['covers']:
     i,j=cd['a'],cd['b']
     # Every start a up to min(j-M,n-floor) if j<n, else up to n-floor, is covered.
     assert 0<=i<=prev+1 and i<j<=n
     hi=n-floor if j==n else j-maxlen
     assert hi>=i
     prev=max(prev,hi)
     top=max(top,audit(s,target,i,j,cd,stats));stats['covers']+=1
    assert prev>=n-floor and top==row['maxCover']
    status='freq-cover' if top<floor else 'unresolved'
   result[status]+=1
   assert status==row['status']
  print(name,round(monotonic()-tic,2),flush=True)
 # Example frequency bounds checked directly over all relevant cover intervals.
 key='ZL:M:raw:full';ex=vals['ittb'][key]
 srcn=sets[key].n_occ(tuple('edyqok'));max3=max(max(Target(refs['ittb']).stats(e['a'],e['b'],3))for e in ex['covers'])
 examples={'sourceCount':srcn,'maxAny3gramInCovers':max3,'covers':len(ex['covers']),'floor':ex['floor'],'maxCover':ex['maxCover']}
 print(cstats,result,stats,examples)
 saved('proof-audit.json',dict(controls=cstats,cases=result,certificates=stats,example=examples))
if __name__=='__main__':main()
