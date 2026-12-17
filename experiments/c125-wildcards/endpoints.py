"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c117-endpoints/endpoints.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="7acb99a1cdc50ae3bdd601bc3363d0feba577ffb243a72a4500bf6b59cbdcbb5"
spec=importlib.util.spec_from_file_location("_verified125",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
pre117=prev.pre117
trie117=prev.trie117
from collections import Counter,defaultdict
from functools import cache
import numpy as np, bisect

def orient125(pages,side):
 return [p if side=='L' else [v[::-1] for v in p[::-1]]for p in pages]
def fragments125(oriented,scope):
 obs=[]
 for p in oriented:
  assert p and not any('~'in row for row in p)
  for i,row in enumerate(p):
   s=row if scope=='Q'else ''.join(p[i:])
   q,mark,_=s.partition('#')
   obs.append((q,int(bool(mark)or scope=='Q')))
 return obs
def pre125(raw):
 _,trees,book,old=pre117(raw)
 assert fp(old)=='4d92e2b5c219595e4db00c60a45275143b8510fd50435e344ee960fd62ae0c2b'
 cases={};inv={}
 for v,rec in book.items():
  pages=[];index={t[0]for t in rec};last_id=0
  for j,n,s in rec:
   if j%8:continue
   if j==0 or last_id==j//8:pages.append([])
   pages[-1].append(s)
   last_id=j//8+1 if j+1 not in index else -1
  assert len(pages)==23
  assert sum(map(len,pages))==old[2][v][0]
  for side in 'LR':
   view=orient125(pages,side)
   for scope in 'FQ':
    seq=fragments125(view,scope)
    key=v+side+scope
    cases[key]=(view,seq,scope)
    orig=[];i=0
    for p in view:
     q=seq[i:i+len(p)]
     orig.extend(q if side=='L'else q[::-1]);i+=len(p)
    inv[key]=[len(seq),sum(w for _,w in seq),fp(orig)]
 return trees,cases,[fp(old),inv]

def target125(seq,r,H):
 # Build a complete finite representative tree, never treating padding as a match.
 levels=[defaultdict(int)for _ in range(H+1)]
 terminate=defaultdict(int);reserve=[0]*(H+1)
 for i,(q,w)in enumerate(seq):
  bit=1<<i
  for o in range(r+1):
   if o>len(q)and not w:continue
   c=q[o:]
   if w and len(c)<H:
    terminate[c]|=bit
    reserve[len(c)+1]|=bit
   t=c[:H].ljust(H,'~')
   for h in range(H+1):levels[h][t[:h]]|=bit if h<=len(c)else 0
 for j in range(H):reserve[j+1]|=reserve[j]
 counts=[x.bit_count()for x in reserve]
 masks=[];groups=[[]]
 wild={'':0}
 for h,L in enumerate(levels):
  ts=sorted(L)
  if h:
   starts=[i for i,t in enumerate(ts)if i==0 or ts[i-1][:-1]!=t[:-1]]
   assert [ts[i][:-1]for i in starts]==sorted(levels[h-1])
   groups.append(starts)
  wild={t:wild[t[:-1]]|terminate.get(t,0)for t in ts}
  masks.append([L[t]|wild[t]for t in ts])
 assert masks[0]==[(1<<len(seq))-1]
 return masks,groups,reserve,counts

def costs125(pages,scope,K):
 # All rows are oriented forward. End belongs exclusively to that face.
 rows=sum(map(len,pages));mk=max(K)
 limits=[[] for _ in K]
 if scope=='F':
  off=0
  for p in pages:
   c=[0]
   for s in p:c.append(c[-1]+(mk+1 if '#'in s else len(s)))
   for k,d in zip(K,limits):
    for i in range(len(p)):
     j=bisect.bisect_left(c,c[i]+k,i+1)
     d.append(j+off if j<=len(p)else rows+1)
   off+=len(p)
 @cache
 def profile(mask):
  if not mask or scope=='Q':return [mask.bit_count()]*len(K)
  idx=[];m=mask
  while m:
   i=m.bit_length()-1;idx.append(i);m^=1<<i
  out=[]
  for lim in limits:
   end=rows;f=0
   for i in idx:
    if lim[i]<=end:f+=1;end=i
   out.append(f)
  assert all(a>=b for a,b in zip(out,out[1:]))
  return out
 return profile

def solve125(tree,case,r):
 pages,seq,scope=case
 H=len(tree[-1][0]);N=len(tree[0][1])
 assert all('~'not in g for g,_ in tree)
 masks,classes,res,counts=target125(seq,r,H)
 K=sorted(set(tree[0][1]));rank={v:i for i,v in enumerate(K)}
 profile=costs125(pages,scope,K)
 kids=defaultdict(list);tasks=[]
 for u,ls in tree:
  if u:kids[u[:-1]].append(u)
  steps=[(rank[k],i)for i,k in enumerate(ls)if not i or k!=ls[i-1]]
  tasks.append((u,len(ls),steps))
 memo={};roots=[];signed=[]
 for dj,charged in zip(res,counts):
  if dj not in memo:
   tables=[np.asarray([profile(mask&~dj)for mask in L],dtype=np.int32)for L in masks]
   vals={};summary={}
   for u,n,steps in tasks[::-1]:
    h=len(u);P=tables[h]
    A=P[:,steps[0][0]].copy()
    np.minimum(A,n,out=A)
    for k,s in steps[1:]:np.minimum(A,P[:,k]+s,out=A)
    peak=int(A.max());free=n;cheap=0
    B=np.zeros(len(A),dtype=np.int32)
    for v in kids[u]:
     m,child,flat=vals.pop(v)
     free-=m;B+=child;cheap+=flat
    assert free>=0
    np.minimum(B+free,A,out=B)
    flat=min(peak,free+cheap);tight=int(B.max())
    assert 0<=tight<=flat<=peak<=n
    summary[u]=[peak,flat,tight]
    if h:vals[u]=(n,np.maximum.reduceat(B,classes[h]),flat)
   assert not vals
   memo[dj]=[summary[g]for g,_ in tree]
  sig=memo[dj];signed.append(sig);roots.append([charged,*sig[0][1:]])
 flat,tight=[min(N,min(s[0]+s[i]for s in roots))for i in (1,2)]
 return [H,sum(map(len,masks)),roots,flat,tight,fp(signed)]
def score125(trees,cases,p):
 out={}
 for name,case in cases.items():
  for side,t in trees.items():
   for r in (0,1):
    key=side[:2]+name[:2]+side[2]+name[2:]+str(r)
    out[key]=solve125(t,case,r)
 assert len(out)==96
 return out

def toys125():
 from itertools import combinations
 rng=random.Random(125);iq=ix=inv=0
 # Enumerate disjoint interval subsets directly.
 samples=[[['a','bb'],['a#','', 'ab']], [['#','','b','a','a']], [[''],['ab','a#b','aa'],['a']]]
 for pages in samples:
  K=list(range(7));n=sum(map(len,pages))
  for side in 'LR':
   v=orient125(pages,side)
   profile=costs125(v,'F',K)
   for k in K:
    I=[];offset=0
    for p in v:
     for i in range(len(p)):
      for j in range(i+1,len(p)+1):
       z=''.join(p[i:j])
       if '#'in z or len(z)>=k:I.append((offset+i,offset+j))
     offset+=len(p)
    good=[w for i in range(n+1)for w in combinations(I,i)
          if all(x[1]<=y[0]for x,y in zip(w,w[1:]))]
    for mask in range(1<<n):
     assert profile(mask)[k]==max(len(w)for w in good if all(mask>>a&1 for a,b in w))
     iq+=1
   for r in (0,1):
    frag=fragments125(v,'F')
    H=4;L,G,D,C=target125(frag,r,H)
    for h in range(H+1):
     words=sorted(set(q[o:][:h].ljust(h,'~')for q,w in frag for o in range(r+1)if o<=len(q)or w))
     mask=C[h]
     assert mask==sum(int(w and max(0,len(q)-r)<h)for q,w in frag)
     for s,m in zip(words,L[h],strict=True):
      direct=0
      for i,(q,w)in enumerate(frag):
       if any(q[o:].startswith(s)or w and s.startswith(q[o:])for o in range(r+1)
              if o<=len(q)or w):direct+=1<<i
      assert direct==m;ix+=1
 # Exhaust assignments of two inputs to codes including noninjective and variable width.
 for pages in samples:
  for words in (['X','XY','XYX','Y','YXY'],['X','X','XX','XXX'],['XYY','XYX','YXX','YX']):
   for side in 'LR':
    v=orient125(pages,side)
    for sd in 'LR':
     tree=trie117(words,sd)
     for r in (0,1):
      F,Q=[solve125(tree,(v,fragments125(v,scope),scope),r)[4]for scope in 'FQ']
      assert F<=Q
      for a,b in product(('a','b','ab','bb'),repeat=2):
       labels=[''.join(a if c=='X'else b for c in (w if sd=='L'else w[::-1]))for w in words]
       candidates=[];n=0
       for p in v:
        for i in range(len(p)):
         for end in range(i+1,len(p)+1):
          regex=''.join(p[i:end]).replace('#','.*')
          opts=[j for j,w in enumerate(labels)if any(re.fullmatch(regex,extra+w)for extra in (['','a','b']if r else ['']))]
          if opts:candidates.append((i+n,end+n,opts))
        n+=len(p)
       def walk(end,used):
        z=used.bit_count()
        for i,j,w in candidates:
         if i>=end:
          for k in w:
           if not used>>k&1:z=max(z,walk(j,used|(1<<k)))
        return z
       assert walk(0,0)<=F;inv+=1
 return [iq,ix,inv]

def audit125(p,s):
 assert p[0]=='4d92e2b5c219595e4db00c60a45275143b8510fd50435e344ee960fd62ae0c2b'
 assert fp(p)=='777d5095c57e94e726ee5a1a6bb7d1e827eeedbe28c5f5bc8bedd881b7aa4578'
 assert fp(s)=='de4e6a911f2e761472cb72c3149db5e515d19df72db91ffcb0d15ce3a0c7f381'
 assert len(s)==96 and len(p[1])==12
 totals=0
 for v in ['ZL','IT','RF']:
  for k in '01':
   for x in 'LR':
    for y in 'LR':
     for a in 'FQ':
      n,w,sh=p[1][v+y+a]
      assert 0<w<=n and len(sh)==64 and (a=='F'or n==w)
      for r in '01':
       H,U,roots,L,B,z=s['W'+k+v+x+y+a+r]
       assert U>=H+1 and len(roots)==H+1 and len(z)==64
       assert roots[0][0]==0
       assert all(0<=d<=w and 0<=b<=l<=359 for d,l,b in roots)
       assert all(i[0]<=j[0]for i,j in zip(roots,roots[1:]))
       assert [L,B]==[min(359,min(q[0]+q[i]for q in roots)) for i in (1,2)]
       totals+=len(roots)
 assert totals==1032
 for suffix,forward,reverse in [('F0',[322,311,311],[308,306,306]),('F1',[327,315,319],[359]*3)]:
  for cols,want in [(('LL','RR'),forward),(('LR','RL'),reverse)]:
   assert [min(s['W1'+v+t+suffix][4] for t in cols) for v in ('ZL','IT','RF')]==want
def main():
 assert toys125()==[1344,206,1152]
 if sys.argv[1:]==['--toys']:
  print('Intervals, completions and encoder bounds passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit125(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('All aggregate bounds and arithmetic checked.');return
 assert len(sys.argv)==3,'provide local HTML_PATH and IVTFF_DIR'
 raw=prev.prev.source()
 a,b,z=pre125(raw)
 assert z==p and pre125(raw)==(a,b,z)
 assert score125(a,b,z)==s
 print('Computed all 96 upper bounds and intermediate digests.')
if __name__=='__main__':main()
