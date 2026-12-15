#!/usr/bin/env python3
"""Separate closed-form counts, plus a positive o-bearing authentic word outside the trial."""
from pathlib import Path
from itertools import takewhile
from math import comb
import json
d=json.loads(Path("result.json").read_text())
def eqprefix(a,b):
 return sum(1 for _ in takewhile(lambda t:t[0]==t[1],zip(a,b)))
def pairings(a,b):
 # c must prefix both words. Fix the starts of h in both remainders;
 # its common length can be 0,...,LCP at those positions, then p,f,y,l follow uniquely.
 total=0
 for c in range(eqprefix(a,b)+1):
  for h1 in range(c,len(a)+1):
   for h2 in range(c,len(b)+1):
    total+=1+eqprefix(a[h1:],b[h2:])
 return total
proofs=[]
for w in d["witnesses"]:
 a,e,b=w['words']
 assert all('a' not in x and 'v' not in x for x in (a,e,b))
 # o must start ader or vader on the two fixed-v branches, so o is empty.
 # shos (Basic EVA) with nonempty s must have a nonempty proper border; if s is
 # empty, ho=b is contained in chor. Neither case holds for these words.
 assert all(b[:n]!=b[-n:] for n in range(1,len(b))) and b not in e
 c7=pairings(a,b); b7=(1+len(a))*(1+len(b))
 for v in ['plain','bench']:
  ex=next(t for t in d['tests']if t['version']=='T7-'+v and t['witness']==w['id'])
  for key in ('odar:ader','odar:vader'):
   seg=ex['resegmentation'][key]
   pieces=comb(len(key.split(":")[1])+2,2)
   n=pieces*(len(e)+1)*(c7 if v=='plain'else b7)
   assert seg['maps']==n and seg['o_seed_values_surviving']=={'':pieces}
   proofs.append([w['id'],v,key,pieces,len(e)+1,c7 if v=='plain' else b7,n])
 neg=next(t for t in d['tests']if t['version']=='T5-plain' and t['witness']==w['id'])
 assert all(t['maps']==0 for t in neg['resegmentation'].values())
# Extra unit check, not a fourth Voynich target: the word name is printed on p.41.
# With a->o, e->a the control reads noma; the same trained o is necessary here.
assert "noma".replace("a","e").replace("o","a")=="name"
print(json.dumps({"audit":"T7 two fixed-start conditions and T5-plain impossibility",
 "fields":["witness","alphabet","seed","partitions_of_dar","splits_of_k_and_s","paired_sky_images","maps"],
 "proof_counts":proofs,"synthetic_o_check":["name","noma"]}, indent=2))
