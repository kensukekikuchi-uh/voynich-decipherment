"""Independent finite expansion, direct Levenshtein, bitmask assignment, and attested exact recheck."""
import json, re, hashlib,os,html,unicodedata,sys,itertools
from collections import Counter
from pathlib import Path
from functools import lru_cache
H=Path(__file__).resolve().parent;D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
J=lambda p:json.loads((H/p).read_text())
r=J('result.json');c=J('lexical-result.json');s=J('plan.json');l=J('../round13-pahlavi/legend.json')
f={k:[w] for k,(w,ph) in l.items()};b={k:set(v) for k,v in f.items()}
for k,v in s['add'].items():b.setdefault(k,set()).update(v)
sound={v:j.split() for v,j in l.values()};sound.update(s['sound_extra'])
def fold(w,m):
 if not m.startswith('v'):return w
 for g,o in zip('āīōūēv','aiouew'):w=w.replace(g,o)
 if m=='vFull':return w
 w=''.join(q for q in w if q not in 'aeiou')
 if m=='vMerge':
  for g,o in zip('pkl t','bgr d'):w=w.replace(g,o)
 return w
@lru_cache(None)
def expand(w,m):
 if '['in w:
  left,q=w.split('[',1);z,right=q.split(']',1)
  return set.union(*(expand(left+v+right,m) for v in z.split(':')))
 if m=='direct':return {w}
 sym=b if m=='examples' else f if m=='table' else sound
 @lru_cache(None)
 def body(y):
  if not y:return {''}
  t=set()
  for a,q in sym.items():
   if not y.startswith(a):continue
   u=set(q)
   if m.startswith('v') and ((a=='o' and y in (w,'o')) or (a=='h' and m!='vFull') or (a=='y' and y=='y')):u.add('')
   for v,z in itertools.product(u,body(y[len(a):])):t.add(fold(v,m)+z)
  return t or {'!'+v for v in body(y[1:])}
 return body(w)
def lev(x,y):
 if x==y:return 0
 a=list(range(len(x)+1))
 for j,v in enumerate(y,1):
  z=[j]
  for i,w in enumerate(x):z.append(min(z[-1]+1,a[i+1]+1,a[i]+int(w!=v)))
  a=z
 return a[-1]
@lru_cache(None)
def costs(x,m):
 t=s['first'] if m=='direct' else s['V'] if m in ('table','examples') else s['P']
 e=expand(x,m)
 return [min(lev(w,fold(q,m))for w in e)for q in t]
def recheck(src,m,a):
 x=[costs(w,m) for w in src];assert x==a['matrix']
 @lru_cache(None)
 def make(mask):
  i=mask.bit_count();z=Counter()
  if i==7:return Counter({0:1})
  for j in range(7):
   if mask&(1<<j):continue
   z.update({p+x[i][j]:n for p,n in make(mask|(1<<j)).items()})
  return z
 assert make(0)=={int(k):n for k,n in a['hist'].items()}
for ed in r['editions'].values():
 src0=[w[-1] for w in ed['after_viewing_row_order']]
 for m in ('direct','table','examples'):
  recheck(src0,m,ed[m]['after_viewing'])
for m in ('vFull','vBare','vMerge'):recheck(s['V'],m,r['sound_from_printed_V'][m])
G=Counter()
for path,(url,digest)in J('lexical-sources.json').items():
 bts=(D/path).read_bytes();assert hashlib.sha256(bts).hexdigest()==digest
 for q in re.split(r'<a id=miphts16 ',bts.decode(),flags=re.I)[1:]:
  val=unicodedata.normalize('NFC',html.unescape(q.split('>',1)[-1].split('</a>',1)[0]))
  if val and set(val).issubset(set('abcdefghijklmnopqrstuvwxyzāčēīōšūžəγϑǰṯŠ-\\')):
   v=fold(val.lower().replace('-','').replace('\\',''),'vFull')
   if v:G[v]+=1
assert len(G)==c['types'] and sum(G.values())==c['tokens']
stats={}
for n,m in [('full','vFull'),('bare','vBare')]:
 A=Counter(fold(w,m)for w in G)
 rr=c[n]
 assert len(A)==rr['remaining_distinct'];stats[m]=[]
 for i,(w,row)in enumerate(zip(s['V'],rr['ranks'])):
  X=expand(w,m);HIT=X.intersection(A)
  k=sum(A[u]for u in HIT)
  assert k==row['surface_at_zero']
  stats[m].append(dict(word=i+1,candidate_strings=len(X),attested_shapes=len(HIT),surface_at_zero=k))
print('15/15 cost matrices and 7! assignment histograms verified; 2 × 7 attested exact counts verified.')
(H/'audit-result.json').write_text(json.dumps(stats,indent=1)+'\n')
