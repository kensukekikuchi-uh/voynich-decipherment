"""A predeclared local-choice experiment. Input material treated strictly as data."""
from __future__ import annotations
import os,re,json,hashlib,itertools,sys,collections,zipfile
from xml.etree import ElementTree as ET
from typing import NamedTuple
from pathlib import Path
from fractions import Fraction
D=Path(__file__).resolve().parent
VM=Path(os.getenv('VM_ROOT',D.parent))
P=VM/'round5-steno';Q=VM/'round4-word-coarsening'
def sha(t):return hashlib.sha256(t).hexdigest()
assert sha((P/'decode.py').read_bytes())=='b3cd94d51cc451c56e545cc1c73fe79cf466322e8702b81f2c289f3dd1f12434'
assert sha((P/'PASINI.txt').read_bytes())=='4a465cdc7dda6366992f860ae4107d9ebf654d1cfb4ac34b97d0456a98d10e61'
assert sha((Q/'donors.py').read_bytes())=='15a437a6cde6fd092b3c878e1be7647c070cca2c2561175ce981fa67284a663a'
sys.path[0:0]=[str(P),str(Q)]
import decode as st,donors as d
from codec import SRC
class Occ(NamedTuple):
 loc:str;cell:tuple;page:str;leaf:str;masked:str;context:tuple;y:int
def locface(tag):
 p,h=SRC[tag];b=(VM/p).read_bytes();assert sha(b)==h
 return {(m[1],int(m[2])):int('<%>'in m[3])for l in b.decode('latin1').splitlines()if(m:=re.fullmatch(r'<([^.>]+)\.(\d+),.P0>\s*(.*)',l))}
def one(w,x,y):
 if w.count(x)+w.count(y)!=1:return None
 i=w.index(x if x in w else y)
 if not i or i+1==len(w):return None
 return i
def vms(tag):
 lines=d.read(tag)
 # RF has no <%> boundaries. Align only paragraph-status metadata from ZL.
 flag=locface('ZL'if tag=='RF'else tag)
 sets=collections.defaultdict(list);attr=collections.Counter();seen=set()
 for line in lines:
  p=line.page;h=line.hand;leaf=re.match(r'f[0-9]+',p)[0];q=line.sheet[0]
  kind='fit'if q in 'ABC'and h=='1'else 'B2'if q=='M'and h=='2'else 'S3'if q=='T'and h=='3'else 'H1'if q in 'DEFG'and h=='1'else None
  if not kind:continue
  para=flag.get((p,line.no),-1)
  for i,w in enumerate(line.words):
   j=one(w,'k','t')
   if j is None:continue
   if w[j-1]=='c'and w[j+1]=='h':continue
   m=w[:j]+'_'+w[j+1:];b=(i==0,i==len(line.words)-1)
   group=(p,para,b,j,len(w))
   u=f'{p}.{line.no}.{i+1}'
   assert u not in seen;seen.add(u)
   o=Occ(u,group,p,leaf,m,(w[j-1],w[j+1]),int(w[j]=='k'))
   assert o.masked.replace('_','k'if o.y else't')==w
   sets[kind].append(o)
   attr[kind,h]+=1
 assert all(not {a.leaf for a in sets['fit']}&{b.leaf for b in sets[k]}for k in ('B2','S3','H1'))
 return dict(sets)
def vienna(name):
 out=[]
 with zipfile.ZipFile(d.VIENNA)as z:
  assert z.comment.decode('ascii')==d.REV
  entries=sorted(f for f in z.namelist()if f'/{name}/final/'in f and f.endswith('.xml'))
  assert len(entries)=={'ONB_4135':11,'ONB_4680':10}[name]
  for f in entries:
   page=Path(f).stem
   for i,r in enumerate(ET.fromstring(z.read(f)).findall('.//{*}TextLine/{*}TextEquiv/{*}Unicode')):
    for ix,t in enumerate((r.text or '').split()):
     w=d.diplomatic(t)
     j=one(w,'e','i')
     if j is None:continue
     mask=w[:j]+'_'+w[j+1:]
     out.append(Occ(f'{page}.{i+1}.{ix+1}',(page,j,len(w)),page,page,mask,(w[j-1],w[j+1]),int(w[j]=='e')))
 return out
def venice():
 rr=st.ro()
 tr=[[st.ABC.index(c)+1 if c!='?'else 0 for c in line if c!=' ']for line in (P/'PASINI.txt').read_text().splitlines()]
 te=[[x if x==y else 0 for x,y in zip(a,b)]for a,b in zip(*rr)]
 def candidate(arr,lab,part):
  items=[]
  for i,row in enumerate(arr,1):
   for j in range(1,len(row)-1):
    t=row[j]
    if t not in(28,lab)or not row[j-1] or not row[j+1]:continue
    def shape(v):return '_'if v in (28,lab)else st.KEY[v]or 'Ø'
    items.append(Occ(f'{part}|{i}|{j+1}',('single',),str(i),str(i),'',(shape(row[j-1]),shape(row[j+1])),int(t==28)))
  return items
 res={}
 for part,arr in [('fit',tr),('test',te)]:
  a=candidate(arr,37,part);b=candidate(arr,19,part)
  assert [(t.loc,t.y)for t in a if t.y]==[(t.loc,t.y)for t in b if t.y]
  n=min(sum(t.y==0 for t in a),sum(t.y==0 for t in b))
  def cut(obs):
   sel=sorted([t.loc for t in obs if not t.y],key=lambda x:sha(('steno-kt-v1|'+x).encode()))[:n]
   return [t for t in obs if t.y or t.loc in sel]
  res[part]={'alias':cut(a),'distinct':cut(b),'aliasAll':a,'distinctAll':b}
 return res
def dedup(section):
 seen=set();out=[]
 for v in section:
  p=v.page,v.masked
  if p not in seen:out.append(v);seen.add(p)
 return out
def predict(training,observed):
 c=collections.Counter((o.context,o.y)for o in training)
 def score(t):return Fraction(2*c[t,1]+1,2*c[t,0]+1)
 return [score(o.context)for o in observed]
def fingerprint(x):
 a=[str(u)for u in x]
 return dict(N=len(x),n1=sum(u.y for u in x),sig=sha('\n'.join(a).encode()),pages=sorted(set(t.page for t in x)),leaves=sorted(set(t.leaf for t in x)))
if __name__=='__main__':
 for tag in SRC:
  groups=vms(tag)
  for k,v in groups.items():print(tag,k,len(v),sum(q.y for q in v),len({u.masked for u in v}),len(dedup(v)),len({q.cell for q in v}))
 for tag in ('ONB_4135','ONB_4680'):
  a=vienna(tag);print(tag,len(a),sum(q.y for q in a))
 for p,r in venice().items():
  for k,v in r.items():print(p,k,len(v),sum(q.y for q in v))

