"""Independent transcription of the v2.7 lookup semantics; no downloaded code is run.
Mansour, doi:10.5281/zenodo.24866063, CC BY 4.0; retain line numbers instead of gloss text.
"""
from collections import defaultdict,Counter
from functools import lru_cache
from itertools import product,permutations
import ast,re,hashlib,json,os
from pathlib import Path
p=Path(os.getenv('VM_SOURCE',Path(__file__).parent/'24866063.py'))
raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ee91f142ef959073bd1fa229cd1f304dde43ed6f48755bf8a57c07557b9c71a3'
source=raw.decode('utf-8')
# literal control bytes, not the textual backreference \1
assert source.count('\x01')==2 and source.splitlines()[977].count('\x01')==2
tree=ast.parse(source)
d=next(a.value for a in ast.walk(tree)if isinstance(a,ast.Assign) and isinstance(a.targets[0],ast.Attribute)and a.targets[0].attr=='raw_lexicon')
demo=next(ast.literal_eval(a.value)for a in ast.walk(tree)if isinstance(a,ast.Assign) and isinstance(a.targets[0],ast.Name)and a.targets[0].id=='unseen_samples')
order={'A':('persian','turkish','arabic'),'B':('turkish','arabic','persian')}
quoted="ykaiin dar shol cthar shey daiin okaiin qokeedy qokain shey otaly dar shedy qokeey dal shedy qokedy daiin chedy qokeedy otaiin dar sal".split()
assert len(quoted)==23 and len(demo)==15
entries={};rows={}
for lang,block in zip(d.keys,d.values,strict=True):
 lang=ast.literal_eval(lang)
 entries[lang]={}
 for k,v in zip(block.keys,block.values,strict=True):
  x,y=ast.literal_eval(k),ast.literal_eval(v)
  assert isinstance(x,str)and isinstance(y,str)and k.lineno not in rows
  rows[k.lineno]=(lang,x,y)
  entries[lang][x]=k.lineno
assert {l:{k:rows[j][2]for k,j in pairs.items()}for l,pairs in entries.items()}==ast.literal_eval(d)
protected={w for L in entries.values()for w in L if w.startswith("qo")}
@lru_cache(None)
def norm(w):
 return re.sub('[iyu]+','i',re.sub('[aoe]+','a',w))
@lru_cache(None)
def normdict(m=2):
 out={l:{}for l in entries}
 for l,D in entries.items():
  T=out[l]
  for key,row in D.items():
   if len(key)<m:continue
   T[key]=row
   if len(norm(key))>=m:T.setdefault(norm(key),row)
 return out
def firstkey(z,dialect,m=2):
 D=normdict(m)
 for l in order[dialect]:
  if z in D[l]:return D[l][z]
 return None
def mode(words):
 n=sum(w.startswith("qo") or w.endswith(('dy','shy','ty','ly','aiin'))for w in words)
 return 'B' if words and n*4>=len(words) else 'A'
@lru_cache(None)
def clean(w,repair=False):
 assert w.isascii()and w.isalpha()and w.islower()
 removed=w.startswith('qo') and len(w)>=4 and w not in protected
 x=w[2:]if removed else w
 if len(x)>=3 and x.startswith(('ch','cth','cph','cfh','ck','ct')):x=x[1:]
 # Line 978 contains U+0001 in pattern and replacement; no such byte in input.
 if repair:x=re.sub(r'([aeiouy])\1+',r'\1',x)
 return x,removed
def swap(x,y):
 return len(x)>=2 and len(y)>=3 and x.endswith(('k','t','p','f','r','l','cth','sh'))and y[0]in 'aoeyi'
def shifted(cleaned):
 a=list(cleaned)
 for i in range(1,len(a)):
  x,y=a[i-1],a[i]
  if swap(x,y):a[i-1],a[i]=x[:-1]+y[0],x[-1]+y[1:]
 return a
SFX=tuple('aiin iin eos ais air ail eey edy ody shy chy dy ly ty ey ol al ar or in y s'.split())
PFX=tuple('yodscklh')
@lru_cache(None)
def stems(w,m):
 out=[]
 def add(k):
  if len(k)>=m and k not in out:out.append(k)
 def cut(k):
  for s in SFX:
   if k.endswith(s)and len(k)-len(s)>=m:yield k[:-len(s)]
 add(w)
 for _ in range(3):
  w=next(cut(w),None)
  if w is None:break
  add(w)
 for x in tuple(out):
  if x.startswith(PFX)and len(x)>m:
   add(x[1:])
   for y in cut(x[1:]):add(y)
 return tuple(out)
@lru_cache(None)
def match(w,x,dialect,m=2):
 if w=='y' or x=='y':return (0,'y','y','special')
 for u in dict.fromkeys(stems(x,m)+stems(w,m)):
  for z,kind in ((u,'first'),(norm(u),'second')):
   j=firstkey(z,dialect,m)
   if j:return (j,u,z,kind)
 return (None,None,None,None)
def event(w,x,dialect,m=2,repair=False):
 y,q=clean(w,repair)
 row,u,z,kind=match(w,x,dialect,m)
 out=dict(raw=w,clean=y,shift=x,prefix_qo=q,line=row,candidate=u,key=z,pass_=kind)
 if row is not None and row!=0:
  l,r,gl=rows[row]
  out.update(language=l,root=r,effective_alias=z!=r)
 return out
def scan(words,m=2,repair=False):
 dialect=mode(words)
 xx=shifted(clean(w,repair)[0] for w in words)
 return dict(mode=dialect,events=[event(w,x,dialect,m,repair)for w,x in zip(words,xx,strict=True)])
def selected(events):return sum(t['line']is not None for t in events)
def summary(words,m=2,repair=False):
 r=scan(words,m,repair);ls=r['events']
 return {**r,'matched':selected(ls),'n':len(ls),
         'raw_exact':sum(any(w in D for D in entries.values())for w in words)}
def cues():
 # “dar” literal one-word gloss is explicit at position 2; also give all dar repeats flagged in mixed phrases.
 expected={1:'part',5:'substance',10:'mixture',23:'bile'}
 expected.update({i:'medicinal'for i,w in enumerate(quoted,1)if w=='dar'})
 out=[]
 for i,t in enumerate(scan(quoted)['events'],1):
  if i not in expected:continue
  j=t['line']
  g=rows[j][2].split('(')[0].lower()if j else ''
  out.append(dict(index=i,raw=t['raw'],line=j,cue=expected[i],
     compound=i in (12,22),literal=expected[i]in re.findall('[a-z]+',g)))
 return out
def brief():
 from collections import defaultdict
 eff={j for t in entries.values()for j in t.values()};pre=defaultdict(list)
 for j,(l,k,g) in rows.items():pre[l+':'+k].append(j)
 return dict(assigned_rows=len(rows),effective_entries=len(eff),spellings=len(set(k for l,k,g in rows.values())),
   counts={l:len(D)for l,D in entries.items()},overwrites={k:x for k,x in pre.items()if len(x)>1},
   demo=summary(demo),quoted=summary(quoted),quoted_repair=summary(quoted,repair=True),cues=cues())
if __name__=='__main__':print(json.dumps(brief(),indent=2,sort_keys=True))

