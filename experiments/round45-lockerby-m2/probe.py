#!/usr/bin/env python3
"""Sensitivity, fixed apparent-word vs M2 word-split comparison; no merge and no phonetic inference."""
import hashlib, json, pathlib, re, sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache

here, rf, locker = map(pathlib.Path,sys.argv[1:])
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(here/'PLAN.md')=='804eb0c775b4adb49c8d91c535534939ee77cd003e76ba088f591002c4834092'
assert sha(rf)=='eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'
assert sha(locker)=='8eebe6dade5c55c201f2dc71002793a36b28d45ee81ce36cc6e40968044c4f0a'
co=json.loads(locker.read_text())['comparands']
controls={k:v for k,v in co.items() if k not in ('Dante/Comedy-old-Italian','Norman-legal-old-French')}
assert len(controls)==6
norm=str.maketrans({'g':'y','j':'d','x':'s','v':'a','z':'ch','u':'an','b':'y'})
@cache
def split(w):
 starts=[0]
 for i in range(len(w)-1):
  a,b=w[i],w[i+1]
  if a in 'lmnr' or (a=='i' and b not in 'ilmnr') or (a in 'oay' and b not in 'ilmnrktfp' and (a,b)!=('o','e')):
   starts.append(i+1)
 return [w[k:j] for k,j in zip(starts,starts[1:]+[len(w)])]
def words(s):
 s=re.sub(r'<[~-]>','.',s)
 s=re.sub(r'<[^>]*>','',s)
 s=re.sub(r'\[([^]:]+)[^]]*\]',r'\1',s)
 s=s.lower()
 for a in "{}',":s=s.replace(a,'')
 return [w if re.fullmatch('[a-z]+',w) else None for w in s.strip().split('.') if w]
assert split('y')==['y']
assert split('lor')==['l','or']
assert ''.join(split('aickhalol'))=='aickhalol'
assert words("<%>abcd,y.ef[z:e]g.<->xy?<~>qorkal")==['abcdy','efzg',None,'qorkal']
Q={'C':3,'M':13,'T':20,'F':6,'G':7}
allW=Counter();allB=Counter();sizes=Counter();types=defaultdict(Counter)
qu=defaultdict(Counter);invalid=0;q=None
for line in rf.read_bytes().decode('latin1').splitlines():
 h=re.match(r'^<f\d+[rv]\d*>\s*<!.*?\$Q=([A-Z])',line)
 if h:q=h[1]
 a=re.match(r'^<([^>,.]+)\.([^>]+),(.)(..)>[ \t]*(.*)$',line)
 if not a:continue
 pg,i,marker,role,data=a.groups()
 for w in words(data):
  sub=q in Q and role=='P0'
  if w is None:
   invalid+=1
   if sub:qu[q]['uncertain']+=1
   continue
  W=w.translate(norm); B=split(W)
  assert ''.join(B)==W
  allW[W]+=1
  for b in B:allB[b]+=1
  sizes[len(B)]+=1
  if not sub:continue
  qu[q]['groups']+=1;qu[q]['blocks']+=len(B)
  qu[q]['group_before_norm:'+w[-1]]+=1
  qu[q]['group_end:'+W[-1]]+=1
  qu[q]['block_end_from_outside:'+B[-1][-1]]+=1
  for b in B:qu[q]['all_block_ends:'+b[-1]]+=1
  types[q][pg]+=1
assert len(allW)==8510 and sum(allW.values())==37760
assert len(allB)==4003 and sum(allB.values())==50183
assert dict(sizes)=={1:26747,2:9725,3:1174,4:106,5:8}
assert set(Q)==set(qu)
N={}
def result(c,N,cmod):
 freq=[Fraction(c.get('y',0),N),Fraction(c.get('n',0)+c.get('r',0),N),Fraction(c.get('l',0),N)]
 esc={}
 for label,r in controls.items():
  b=Fraction(r['suffix'][cmod],r['N']),Fraction(r['suffix']['s'],r['N']),Fraction(r['suffix']['e'],r['N'])
  diff=sum(max(0,a-z)for a,z in zip(freq,b))
  esc[label]={'terminal_constraint_mass':float(diff),'exact':[diff.numerator,diff.denominator]}
 return {'share':[float(x)for x in freq],'figures':esc}
for q,i in Q.items():
 d=qu[q]
 def cnt(k):return {z.split(':',1)[1]:v for z,v in d.items() if z.startswith(k+':')}
 assert cnt('group_end')==cnt('block_end_from_outside')
 out={'groups':d['groups'],'blocks':d['blocks'],'uncertain':d['uncertain'],'faces':len(types[q]),'modes':{}}
 for field,n in [('group_before_norm','groups'),('group_end','groups'),('all_block_ends','blocks'),('block_end_from_outside','blocks')]:
  out['modes'][field]={'counts':cnt(field),'N':d[n],
   'm/s/e':result(cnt(field),d[n],'m'),'um/s/e':result(cnt(field),d[n],'um')}
 N[str(i)]=out
ret={'whole_RF_verification':{'old_apparent_words':sum(allW.values()),'blocks':sum(allB.values()),
                             'types_before':len(allW),'types_after':len(allB),'unknown':invalid,'size_distribution':dict(sizes)},
     'read_only_restraint':'Bifolio counts are not independent and these blocks add breaks only, not meaning or phonetic values. Q6/7 were newly chosen here.',
     'quires':N}
print(json.dumps(ret,indent=2,sort_keys=True,ensure_ascii=False))
