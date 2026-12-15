#!/usr/bin/env python3
"""Check only the printed word assignments (PLAN.md), not faith/language."""
from collections import Counter
from pathlib import Path
import itertools,hashlib,json,re,sys

HERE=Path(__file__).resolve().parent
SRC=HERE.parent
GOLD=[
 # The two exact spellings. This is *role* order, not surface order.
 {"id":"K26-lit","source":"Joseph Kehrein 1865, XXVI pp 41–42","surface":"123","words":["hemelẽ","erdẽ","hemel"]},
 {"id":"K26-exp","source":"XXVI as above; expand final e + nasal as en","surface":"123","words":["hemelen","erden","hemel"]},
 {"id":"K38","source":"Joseph Kehrein 1865, XXXVIII p 61","surface":"132","words":["hemelen","erden","hemell"]},
 {"id":"B-L","source":"Bergsma ed., L, pp.47 and 49, chapter 43; preceding Onse","surface":"132","words":["hemele","ertrike","hemelrike"]},
]
MATRIX={
 "T7":("cphoy","kos","cfhol"),
 "T5":("shol","chor","shos"),
}
MARKED={"@":"v","o":"a","d":"d","a":"e","r":"r"}
UNITS={"cph":"P","cfh":"F","sh":"S","ch":"C"}
def cotransform(words):
 return tuple(re.sub('cph|cfh|ch|sh', lambda m:UNITS[m.group()],w) for w in words)
def images(w,f):
 return ''.join(f[g] for g in w)
def match(w,z,key,mu=0):
 """All extensions of key with concatenative word image z and new lengths >= mu."""
 if not w:
  if z=='':yield key
  return
 g=w[0]
 if g in key:
  s=key[g]
  if z.startswith(s):yield from match(w[1:],z[len(s):],key,mu)
 else:
  # Upper bound assumes minimum for all new occurrences, not their being distinct.
  required=sum(len(key[t]) if t in key else mu for t in w[1:])
  for length in range(mu,len(z)-required+1):
   yield from match(w[1:],z[length:],dict(key,**{g:z[:length]}),mu)
def allmatch(words,truth,key,mu=0):
 if not words:yield key;return
 for nxt in match(words[0],truth[0],key,mu):
  yield from allmatch(words[1:],truth[1:],nxt,mu)
def through(words,truth,key):
 return [next(match(w,z,key),None)!=None for w,z in zip(words,truth,strict=True)]

def summ(seed,seedword,words,truth):
 """Enumerate every segmentation of the seed only; test onward separately."""
 # Initially hidden/visible-v never earns credit.
 groups=Counter()
 viable=[]
 overlap=set(seed)&set(''.join(words))
 memo={}
 seedkeys=list(match(seed,seedword,{}))
 for key in seedkeys:
  small=tuple((g,key[g])for g in sorted(overlap))
  if small not in memo:
   bucket={}
   for ext in allmatch(words,truth,dict(small)):
    n=sum(t==''for g,t in ext.items()if g not in overlap)
    if n not in bucket:bucket[n]=[0,ext]
    bucket[n][0]+=1
   memo[small]=bucket
  if not memo[small]:continue
  nseed=sum(t==''for t in key.values())
  n=min(memo[small])
  d=dict(key,**memo[small][n][1])
  assert images(seed,d)==seedword and list(map(lambda w:images(w,d),words))==truth
  viable.append((n+nseed,key,d))
  for length,(count,_) in memo[small].items():groups[length+nseed]+=count
 viable.sort(key=lambda x:x[0])
 return {"seeds":len(seedkeys),"seeds_nonempty":sum(all(d.values())for d in seedkeys),
         "seeds_surviving":len(viable),"o_seed_values_surviving":dict(sorted(Counter(d["o"]for _,d,_ in viable).items())),
         "maps":sum(groups.values()),"maps_by_erased_sign_types":dict(sorted(groups.items())),
         "minimum_erased":min(groups,default=None),
         "examples_not_readings":[d for _,_,d in viable[:2]]}

def exam(witness,version,words):
 truth=witness["words"];assert len(truth)==3
 v=through(words,truth,MARKED)
 lit=next(allmatch(words,truth,MARKED),None)
 assert all(not hit or 'a' in t for hit,t in zip(v,truth))
 summaries={seed+':'+t:summ(seed,t,words,truth) for seed,t in [('@odar','vader'),('odar','ader'),('odar','vader')]}
 return {"witness":witness["id"],"version":version,"inputs":words,
         "known_seed_hits":v,"literal_joint":lit is not None,
         "resegmentation":summaries}

def checkhist(witness):
 # Synthetic on real spellings. No held letters used to infer keys.
 enc=dict(zip("aoev@","oea@v"));dec={v:k for k,v in enc.items()}
 def apply(word,sub):return ''.join(sub.get(g,g)for g in word)
 father=apply("vader",enc)
 assert father=="@odar"
 train=dict(zip(father,"vader",strict=True))
 assert train==MARKED and images(father,train)=="vader"
 truth=witness["words"]
 c=[apply(w,enc)for w in truth]
 assert [apply(w,dec)for w in c]==truth
 assert next(allmatch(c,truth,train,1),None)!=None
 corrupt=[w.replace("a","o")for w in c] # replace e with a via an incorrect encryption
 known_per_slot=[sum(x in train for x in w) for w in c]
 nfirst=[sum(x=='o'for x in w) for w in c]
 return {"id":witness["id"],"planted":c,"slot_lengths":[len(w)for w in c],
         "training_key_known_characters":known_per_slot,"known_o_characters":nfirst,
         "length_preserving_real_key_retained":True,"corrupt":corrupt,
         "corrupt_individual":through(corrupt,truth,train),
         "corrupt_joint":next(allmatch(corrupt,truth,train),None)!=None}
def selftest():
 # Repeated signs and erasing cases against brute-force independent table enumeration.
 strings=['']+[''.join(t)for n in (1,2,3)for t in itertools.product('xy',repeat=n)]
 n=0
 for a in ("AB","BAA","AABB"):
  for b in ("A","ABA","BB"):
   for g in strings[:7]:
    for h in strings:
     for mu in (0,1):
      u=sorted((d["A"],d["B"])for d in allmatch([a,b],[g,h],{},mu))
      v=sorted((x,y)for x in strings for y in strings if min(len(x),len(y))>=mu
               and a.replace("A",x).replace("B",y)==g and b.replace("A",x).replace("B",y)==h)
      assert u==v
      n+=1
 return n

def main():
 out={"toy":selftest(),"witnesses":GOLD,"checker":list(map(checkhist,GOLD)),
      "tests":[exam(x,v+("-plain"if plain else "-bench"),w if plain else cotransform(w)) for x in GOLD for v,w in MATRIX.items()for plain in (True,False)]}
 print(json.dumps(out,indent=2,ensure_ascii=False,sort_keys=True))
if __name__=="__main__":main()
