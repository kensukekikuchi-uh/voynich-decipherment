"""Registered 1-based constraints. ? is unknown, not a wildcard."""
import re,itertools,numpy as np
from collections import Counter
from dataclasses import dataclass
from typing import Callable
from acquire import files
def clean(raw):
 # Do not count editorial matter as letters or search alternative restorations.
 s=re.sub(r'<![^>]*>', '',raw)
 s=re.sub(r'<[^>]*>', '.',s)
 s=re.sub(r'\[[^]]*\]','?',s)
 s=re.sub(r'\{|\}','',s)
 s=re.sub(r'@\d+;', '?',s)
 # Keep explicit unknown as a barrier. Even repeated spaces are not countable signs.
 s=re.sub(r'[^a-z.,\s]', '?',s.lower())
 words=[v for v in re.split(r'[.,\s]+',s) if v]
 return words or ['?']
def segment(seq,grouped=False):
 if not grouped:return tuple(seq)
 return tuple(re.findall(r'c[kftp]h|ch|sh|.',seq))
def read():
 base={}
 for code,f in files().items():
  found=[]
  for line in f.read_bytes().decode('latin-1').splitlines():
   m=re.match(r'^<f69v\.(\d+),([@&=])Ri>\s*(.*)',line)
   if m:found.append((int(m[1]),clean(m[3])))
  if [n for n,t in found]!=list(range(4,32)):
   if code=='ZL':raise RuntimeError([(n,len(t)) for n,t in found])
   print('excluded',code,'due to plan numbering check:',[n for n,_ in found]); continue
  base[code]=[x for n,x in found]
 return base
def lexical(words,grouped,backwards):
 # Pre-segment per word to avoid inventing a ligature across a word boundary.
 return [w[::-1] if backwards else w for rec in words
               for w in [sum((segment(t,grouped) for t in rec),())]]
def full(words,choice):
 return [tuple(''.join(rec) if choice=='all' else rec[0 if choice=='first' else -1]) for rec in words]
def ok(x,n):return len(x)>=n and '?' not in x[:n]
def pref(n):return lambda x,y:ok(x,n) and ok(y,n) and x[:n]==y[:n]
def sep(x,y):return ok(x,2) and ok(y,2) and x[0]==y[0] and x[1]!=y[1]
def dist(n):return lambda x,y:ok(x,n) and len(set(x[:n]))==n
def ident(x,y):return '?' not in x and x==y
def swap(x,y):return ok(x,7) and ok(y,7) and x[4]==y[5] and x[5]==y[4] and x[4]!=x[5] and x[6]==y[6]==x[0] and x[:4]==y[:4]
def ties(seq,f):return [(a,b,f) for a,b in zip(seq,seq[1:])]
g=ties([1,2,4,5,6,7,13],pref(2))+[(3,14,pref(2)),(1,3,sep),(1,1,dist(2)),(3,3,dist(2))]
h=[(10,15,pref(3)),(15,27,pref(4)),(15,15,lambda x,y:ok(x,4) and x[0]==x[3]),(11,16,pref(2)),(26,27,pref(2)),(15,16,sep)]
gs=g+ties([22,23,24,25],pref(4))+[(22,22,lambda x,y:ok(x,4) and x[1]==x[2] and len(set(x[:4]))==3)]
r=ties([22,23,24,25],pref(3))+[(22,22,dist(3)),(24,24,lambda x,y:ok(x,9) and x[:2]==x[5:7] and x[2]==x[8])]
hr=[(26,27,sep),(15,15,dist(3)),(16,16,lambda x,y:ok(x,5) and len(set(x[:4]))==4 and x[2]==x[4]),(15,16,lambda x,y:ok(x,3) and ok(y,5) and not set(x[:3])&set(y[:5])),(16,17,lambda x,y:ok(x,3) and ok(y,1) and x[2]==y[0])]
groups=[[1,3,6,21,28],[4,20,22],[7,12,18,19],[8,13,14,23],[2,5,25],[24]]
q=[item for group in groups for item in ties(group,ident)]
hq=[(10,7,ident),(11,8,ident),(15,7,ident),(16,4,ident),(26,7,ident),(27,24,ident)]
defining={'G':(g,h),'GS':(gs,h),'R':(r,hr),'Q':(q,hq)}
extra=[(15,1,pref(2)),(16,3,pref(2)),(15,27,swap)]
A=np.asarray([[(i+d*k)%28 for k in range(28)] for i in range(28) for d in [1,-1]],np.int32)
def matrix(ary,rows):
 temp={}
 out=[]
 for a,b,f in rows:
  arr=temp.setdefault(f,None)
  if arr is None:
   arr=np.asarray([[f(x,y) for y in ary] for x in ary],np.int8)
   temp[f]=arr
  out.append((a-1,b-1,arr))
 return out
def calc(pos,criteria):
 s=np.zeros(pos.shape[:-1],dtype=np.int8)
 for a,b,R in criteria:
  s+=R[pos[...,a],pos[...,b]]
 return s
def distinctive(pos,num):
 ix=[l[0]-1 for l in groups]
 v=np.stack([num[pos[...,i]] for i in ix],axis=-1);v.sort(axis=-1)
 return (v[...,0]>0)&np.all(v[...,1:]!=v[...,:-1],axis=-1)
class Variant:
 def __init__(self,code,mode,seq):
  self.code=code;self.mode=mode;self.seq=seq
  tr,hld=defining[mode]
  self.tr=matrix(seq,tr);self.hld=matrix(seq,hld)
  names={a:n+1 for n,a in enumerate(dict.fromkeys(seq)) if '?' not in a}
  self.num=np.asarray([names.get(a,0) for a in seq],np.int16)
  self.pr3=matrix(seq,r[:4]) if mode=='R' else None
  self.pr4=matrix(seq,gs[-4:]) if mode=='GS' else None
  self.ext=matrix(seq,extra) if mode in ('G','GS') else None
  self.tr_n=len(self.tr)+int(mode=='Q');self.h_n=len(self.hld)
 def batch(self,perm,record=False):
  atr=calc(perm,self.tr)
  if self.mode=='Q':atr+=distinctive(perm,self.num)
  ht=calc(perm,self.hld)
  best=atr.max(axis=1)
  take=(atr==best[:,None]);n=take.sum(axis=1)
  f=best/self.tr_n
  u=(take*ht).sum(axis=1)/(n*self.h_n)
  joint=np.minimum(f,u)
  p3=np.zeros(len(best),bool)
  if self.pr3 is not None:p3=(calc(perm,self.pr3)==4).any(axis=1)
  if not record:return joint,p3
  assert len(perm)==1
  selected=np.where(take[0])[0]
  win=np.where((atr[0]==self.tr_n)&(ht[0]==self.h_n))[0]
  def angles(xs):
   return [f'{int(i//2)+4}'+('+' if i%2==0 else '-') for i in xs]
  m=dict(variant=self.code,model=self.mode,train=int(best[0]),train_max=self.tr_n,tied=int(n[0]),hold_sum=int(ht[0,selected].sum()),hold_den=int(n[0]*self.h_n),T=round(float(joint[0]),9),exact=angles(win),a=angles(selected),hold_hits=[int(ht[0,i]) for i in selected])
  if self.pr3 is not None:m['pure3']=angles(np.where(calc(perm,self.pr3)[0]==4)[0])
  if self.pr4 is not None:m['pure4']=angles(np.where(calc(perm,self.pr4)[0]==4)[0])
  if self.ext is not None:
   m['extra_matching']=angles(np.where(calc(perm,self.ext)[0]==3)[0])
   m['metagram_only']=angles(np.where(calc(perm,self.ext[2:])[0]==1)[0])
  return m
def variants(base):
 for code,words in base.items():
  for grouping in [0,1]:
   for backwards in [0,1]:
    tags=[code,'bench' if grouping else 'eva','back' if backwards else 'forward']
    seq=lexical(words,grouping,backwards)
    for mode in ('G','GS','R'):
     yield Variant('/'.join(tags+[mode]),mode,seq)
  for choice in ('all','first','last'):
   yield Variant(code+'/'+choice+'/Q','Q',full(words,choice))

