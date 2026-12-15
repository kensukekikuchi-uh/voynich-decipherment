#!/usr/bin/env python3
"""Feely Fig.25: a declared over-approximation, not a decipherment or a full reconstruction."""
from collections import Counter
from functools import cache
import hashlib, itertools, json, re, sys, pathlib

data, root = map(pathlib.Path,sys.argv[1:3])
sha=lambda a:hashlib.sha256(a).hexdigest()
assert sha((data/'PLAN.md').read_bytes())=='140938cfbf4821f24363e87a00277a62b483cc2554f60dd7b5b9e7f5a1f64c57'
assert sha((root/'ZL3b-n.txt').read_bytes())=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
assert sha((root/'structure/IT2a-n.txt').read_bytes())=='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'
latin_source = json.loads((data/'latin-register.json').read_text())
assert latin_source['heading']==['de','anothomia','matricis']
if len(sys.argv)>3:
 assert sha((data/'latin-register.json').read_bytes())==sys.argv[3]
ABC='abcdefghiklmnopqrstuwxyz'
def normalize(text):
 return text.lower().replace('j','i').replace('v','u')
def encmat(s):
 return tuple(sorted({normalize(c) for c in s.split()}))
M = {k:encmat(v) for k,v in {
 'a':'s o f v b','e':'c m','o':'f o b v u','d':'i','k':'e','t':'e er re','q':'p','l':'l n unt',
 'y':'n unt r','r':'t a','s':'a t d','iiin':'m n','iin':'m n','in':'m n','ch':'cc cm mc mm',
 'sh':'cc cm mc mm gc gm hc hm',
 **{u:'nd der per rum hum me tinc und undr perm em mer' for u in ('ckh','cth','cph','cfh')},
}.items()}
WIDTH=sorted(M,key=lambda x:(-len(x),x))
@cache
def glyphs(w):
 result=[]
 while w:
  short=next((u for u in WIDTH if w.startswith(u)),w[0])
  result.append(short)
  w=w[len(short):]
 return tuple(result)
@cache
def shiftmap(n):
 return str.maketrans(ABC,ABC[n:]+ABC[:n])
def options(g,mode,last,n=0):
 choices=list(M.get(g,()))
 if g=='y' and last and mode in ('printed-end','relaxed-width'):
  choices.append('ntr')
 if not choices and mode=='relaxed-width':
  return ('?',)
 return tuple(s.translate(shiftmap(n)) for s in choices)
@cache
def dist(w,la,mode='ledger',rotation=0):
 # Minimal number of deletions from the Latin comparand; never from the ciphertext.
 # States with the same target cursor retain the largest number of written letters.
 la=normalize(la)
 G=glyphs(w); reached={0:0}
 for j,g in enumerate(G):
  nxt={}
  for v in options(g,mode,j+1==len(G),rotation):
   for pos,size in reached.items():
    z=pos
    for c in v:
     if c=='?':
      if z<len(la):z+=1;continue
      z=-1;break
     z=la.find(c,z)
     if z<0:break
     z+=1
    if z>=0:
     nxt[z]=max(nxt.get(z,-1),size+len(v))
  reached=nxt
  if not reached:return None
 return len(la)-max(reached.values())
def readable(w):
 return w is not None and all(g in M for g in glyphs(w))
def exact(w,l,method,n=0):
 return w is not None and dist(w,l,method,n)==0
def tolerant(w,l,method,n=0):
 if w is None:return False
 z=dist(w,l,method,n)
 return z is not None and 20*z<=7*len(l)
def by_threshold(w,l,mode,n,kind):
 return (exact if kind=='literal' else tolerant)(w,l,mode,n)
def parse(path):
 out={}
 for line in path.read_bytes().decode('latin1').splitlines():
  m=re.fullmatch(r'<(f\d+[rv]\d*)\.(\d+),(.\w\w)>\s*(.*)',line)
  if not m:continue
  p,n,role,x=m.groups()
  x=re.sub(r'<[^>]*>','',x.replace('<->','|').replace('<~>','|'))
  y=[[w if re.fullmatch(r'[a-z]+',w) else None for w in span.split('.') if w] for span in x.split('|')]
  out[p,int(n),role]=(x,y)
 return out
def triples(r,f):
 for (p,n,role),(raw,spans) in r.items():
  if p!=f or not role.endswith('P0'):continue
  for i,q in enumerate(spans):
   for j in range(len(q)-2):
    yield n,i+1,j+1,tuple(q[j:j+3])
def inverse(l):
 # Generate all finite paths through exact overlay chunks. Use the first round-trip verified code.
 l=normalize(l); key=sorted((x,g) for g,c in M.items() for x in c)
 @cache
 def inv(pos):
  if pos==len(l):return ((),)
  rows=[]
  for x,g in key:
   if l.startswith(x,pos):
    rows.extend((g,)+rest for rest in inv(pos+len(x)))
  return tuple(rows)
 code=sorted({''.join(t) for t in inv(0)},key=lambda s:(len(s),s))
 return next((w for w in code if exact(w,l,'ledger')),None)
def latin_sequences():
 r=[]
 for name in ('heading','first_two_lines'):
  groups=latin_source[name]
  if name=='heading':groups=[groups]
  for k,q in enumerate(groups,1):
   for i in range(len(q)-2):
    if all(q[i:i+3]):
     r.append((f'{name}:{k}:{i+1}',tuple(normalize(x)for x in q[i:i+3])))
 return r
def compare(data):
 lat=latin_sequences()
 X=[(k,tuple(inverse(w) for w in t),t) for k,t in lat]
 encodable={k for k,c,t in X if all(c)}
 inv_results=[]
 for k,c,t in X:
  if all(c):
   assert all(exact(w,l,'ledger') for w,l in zip(c,t))
   shifts=[i for i in range(len(ABC)) if all(exact(w,l,'ledger',i) for w,l in zip(c,t))]
   assert 0 in shifts
  else:shifts=[]
  inv_results.append({'control':k,'complete':all(c),'remaining_exact_rotations':shifts})
 choices=(('ledger','literal'),('printed-end','literal'),('relaxed-width','literal'),('ledger','35pct'),('relaxed-width','35pct'))
 out={}
 for edition,r in data.items():
  out[edition]={}
  for f in ('f76v','f84r'):
   t=list(triples(r,f));rows=[v for (p,n,c),v in r.items() if p==f and c.endswith('P0')]
   C={'P0_rows':len(rows),'raw_3word_windows':len(t),'clear_EVA_windows':sum(all(q) for n,i,j,q in t),
    'ledger_complete_3word_windows':sum(all(readable(w) for w in q) for n,i,j,q in t),
    'matched':{}}
   for mode,kind in choices:
    strict=(mode!='relaxed-width')
    # Precompute per-word compatibility per target word and rotation.
    valid=[(n,i,j,q)for n,i,j,q in t if all(q) and (not strict or all(readable(w) for w in q))]
    res=[];only_calibrated=[];known=[]
    for rotation in range(24):
     count=0;count_calibrated=0
     for n,i,j,q in valid:
      compatible=[name for name,L in lat if all(by_threshold(w,l,mode,rotation,kind)for w,l in zip(q,L))]
      if compatible:
       count+=1
       count_calibrated+=int(any(x in encodable for x in compatible))
       if not rotation:known.append((n,i,j,compatible))
     res.append(count);only_calibrated.append(count_calibrated)
    C['matched'][mode+':'+kind]={'candidate_windows':len(valid),'counts_by_shift':res,'exactly_encodable_target_counts_by_shift':only_calibrated,
     'identity_hits':known}
   out[edition][f]=C
 return {'n_target_sequences':len(lat),'n_inverse_controls_encodable':sum(x['complete']for x in inv_results),
  'inverse_controls':inv_results,'faces':out}
def study_training(ed):
 # Short alphabetic expansions printed in D'Imperio Fig. 25, data only; not supplied meanings.
 ref={1:'femminino',2:'femmin',44:'istsnfunduntr',45:'immcisnntr',46:'festoinstnututntr',47:'festsn'}
 out={}
 for name,r in ed.items():
  cases=[]
  for n,s in ref.items():
   candidates=[v for (p,m,c),v in r.items() if (p,m)==('f78r',n) and c.endswith('Lt')]
   assert len(candidates)==1,(name,n,candidates)
   raw,spans=candidates[0]
   q=tuple(w for part in spans for w in part)
   if len(spans)==1 and len(q)==1 and q[0]:
    W=q[0]
    verdict={m:dist(W,s,m) for m in ('ledger','printed-end','relaxed-width')}
   else:verdict=None
   cases.append({'locus':f'f78r.{n}','n_layout_fragments':len(spans),'clear_single_token':bool(len(q)==1 and q[0]),
    'literal_feasible_under_optins':None if verdict is None else {m:v==0 for m,v in verdict.items()},
    'letter_deletions_from_figure_under_modes':verdict})
  out[name]=cases
 return out
def tests():
 assert glyphs('qokeedy')==('q','o','k','e','e','d','y')
 assert exact('okchdy','femmin','ledger')
 assert not exact('dchedaly','immcisnntr','ledger')
 assert exact('dchedaly','immcisnntr','printed-end')
 assert dist('a','osa','ledger')==2
 assert dist('d','mmm','ledger') is None
 assert exact('d','i','ledger')
 assert not exact('oh','oi','ledger') and exact('oh','oi','relaxed-width')
 for w in ['o','od','okch','alqody','dchedaly']:
  G=glyphs(w)
  for la in ('fe','oec','feminina','immcisnntr','uncis','mulieris','unde','od'):
   lis=[options(g,'printed-end',j+1==len(G)) for j,g in enumerate(G)]
   def simulate(v):
    seq=iter(la)
    return all(any(y==x for y in seq) for x in v)
   best=max((len(''.join(q)) for q in itertools.product(*lis) if simulate(''.join(q))),default=-1)
   assert dist(w,la,'printed-end')==(len(la)-best if best>=0 else None)
tests()
r={k:parse(root/f) for k,f in [('ZL','ZL3b-n.txt'),('IT','structure/IT2a-n.txt')]}
report={'latin_register_sha256':sha((data/'latin-register.json').read_bytes()),'figure_training':study_training(r),'independent_held_leaf':compare(r),
 'not_a_decipherment':'literal quantitative test of a printed coarse overlay; no author intent, word meaning or line identity inferred'}
print(json.dumps(report,indent=2,ensure_ascii=False))
