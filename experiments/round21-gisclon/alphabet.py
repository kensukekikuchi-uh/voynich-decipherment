"""Public 7-entry mapping only. Phonetic consistency is not semantic verification."""
from collections import defaultdict, Counter
from itertools import product
from pathlib import Path
import os,sys,hashlib,json,re,unicodedata
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
sys.path.insert(0,str(R/'round20-bhati'))
import locations as iv
def sha(b):return hashlib.sha256(b).hexdigest()
K={'k':['c','q'],'d':['t'],'ch':['r'],'al':['au'],'ain':['ar'],'o':['e','en'],'y':['an','i','ium']}
intro={'kodalchy':'centaurium','kydainy':'cantarion'}
trial='kocheor'
S=['k','o','ch','e','o','r']
def skeleton(s):return re.sub('[aeiouy]','',s)
def identity(s):return s
def segment(s):
 if not s:yield ();return
 for x in K:
  if s.startswith(x):
   for tail in segment(s[len(x):]):yield (x,)+tail
def readings(s,D=None):
 if D:return sorted({''.join(D[x]for x in path)for path in segment(s)})
 return sorted({''.join(vals)for path in segment(s)for vals in product(*(K[x]for x in path))})
def anchored():
 out={}
 for t,f in [('full',identity),('skeleton',skeleton)]:
  one=out[t]={}
  for s,w in intro.items():
   rep=[x for x in readings(s) if f(x)==f(w)]
   one[s]=dict(target=w,criterion=f(w),paths=list(segment(s)),all=readings(s),matching=rep)
  valid=defaultdict(list);common=[]
  for vals in product(*K.values()):
   d=dict(zip(K.keys(),vals))
   solved=[]
   for s,w in intro.items():
    if any(f(x)==f(w) for x in readings(s,d)):solved.append(s);valid[s].append(d)
   if len(solved)==len(intro):common.append(d)
  one['fixed_assignments']=dict(total=len(list(product(*K.values()))),matched={s:valid[s]for s in intro},jointly_matching=common)
 return out
def norm(s):
 return ''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('\u00ad\n','').replace('\u00ad',''))if not unicodedata.combining(c))
def dictionary():
 db=Path(os.environ.get('VM_FLORIO',R.parent/'voy_marginal'/'m16fltor.txt'))
 h=sha(db.read_bytes());assert h=='68ea7c5636a97216b9747c473a649f951c8344cb6df0bf09e4102946d5380847'
 patt={'purslane':r'\bpur[sc]e?l(?:a[iy]?|e|i|u)ne?s?\b','mallow':r'\bmall?o[wuv]+e?s?\b','centaury':r'\bcentaur[iye]+s?\b'}
 names=set(); found={k:[]for k in patt}; skip={k:0 for k in patt}
 for i,row in enumerate(db.read_text(encoding='utf8').split('\n\n'),1):
  if ','not in row:continue
  x,y=row.strip().split(',',1);x=norm(x.strip());y=norm(y)
  single=bool(re.fullmatch('[a-z]+',x))
  if single:names.add(x)
  for ch,pat in patt.items():
   if re.search(pat,y):
    if single:found[ch].append([x,i])
    else:skip[ch]+=1
 return h,names,found,skip
def permissive(f):
 # Permit any sound at holes including empty, with independent choices
 # for repeated units. Preserve known chunks, not just an initial.
 pattern=''
 for x in S:
  pattern+='(?:'+'|'.join(sorted(set(f(y)for y in K[x])))+')'if x in K else '.*'
 return pattern
def audit():
 h,words,dgl,skip=dictionary()
 D=dict(sha256=h,headwords=len(words),gloss_rows=dgl,excluded=skip)
 for name,f in [('full',identity),('skeleton',skeleton)]:
  d=D[name]={};classes={k:{x for x,n in q}for k,q in dgl.items()}
  for source in list(intro)+[trial]:
   if source==trial:
    assert not list(segment(source))
    pat=permissive(f)
   else:pat='(?:'+'|'.join(sorted({f(y)for y in readings(source)}))+')'
   good=sorted(x for x in words if re.fullmatch(pat,f(x)))
   d[source]={'pattern':pat,'all_matching_headwords':len(good),'sample':good[:8],'homonyms':{c:sorted(w&set(good))for c,w in classes.items()}}
  assert d[trial]['all_matching_headwords']>0
 return D
def identify():
 result={}
 for ed,t in iv.files.items():
  A=iv.sample(ed)
  alltargets=list(intro)+[trial]
  hits=iv.multimask(alltargets,A)
  info=result[ed]={'source':t,'terms':{},'opening5v':A['f5v']['f5v.1'].split('.')[0]}
  for term in alltargets:
   v=info['terms'][term]={}
   for k in ('all','named'):v['unspaced_'+k]=sorted(hits[term][k])
   for js in (True,False):
    v['fused'if js else'split']=[(r,i)for D in A.values() for r,i,z in iv.words(D,js) if z==term]
 return result
def main():
 j={'calibration':anchored(),'unresolved':[x for x in S if x not in K],'florio':audit(),'locations':identify()}
 print(json.dumps(j,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
