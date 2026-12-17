"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c129-blar/markers.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="b5c3e6f000ad6d3ec4e825b23a157a9b27ed9977054c4dfecc4a40c74cfe4ca6"
spec=importlib.util.spec_from_file_location("_verified130prev",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp,digest,ser,tags=prev.fp,prev.digest,prev.ser,prev.tags
pre129,labels129,summarize129=prev.pre129,prev.labels129,prev.summarize129

from itertools import combinations,product
from collections import Counter
HAN130='184790d2bd967be375c125c3044616343857b3acba4a2d486fe3398d8bc447bd'
def pre130(raw,blar,h):
 assert len(h)==44 and digest(h.encode())==HAN130
 parts=h.split('主')
 assert list(map(len,parts))==[2,25,12,2]
 ids={}
 U=[[ids.setdefault(c,len(ids)) for c in row] for row in parts]
 assert Counter(Counter(c for row in U for c in row).values())=={3:2,1:35}
 assert all(u[-2:]==[0,1]for u in U[:3])
 assert h.count('令')==h.count('气')==1
 assert list(map(len,h.replace('令','主').replace('气','主').split('主')))==[2,12,12,8,3,2]
 cases,p=pre129(raw,blar)
 assert fp(p)=='461652bf3cacfc31efd0a33a5e4cdae4a5dc23d180945876851e822a33fbc346'
 s=summarize129(cases)
 assert fp(s)=='1acf7f797a84b7ef030ab798c5663a03b18b249b80d20b551e65f39252e32397'
 ans={};sig={}
 for v,rows in cases.items():
  (t,m),=[(t,m) for page,n,t,m in rows if (v=='P'or (page,n)==('f114r',4))and 199<=len(t)<=251]
  assert t.isascii() and t.replace('#','x').isalpha() and t.islower()
  ans[v]=(t,m)
  sig[v]=[len(t),t.count("#"),digest(t.encode()),fp(m)]
 return ans,[HAN130,fp(U),fp(p),fp(s),sig]

def constraints130(G,H,equal,loose=False):
 # The first gap consists of the two repeated characters alone.
 # In each later gap, any suffix of length 2..cap can belong to them.
 assert H[0]==2 and H[1]>2 and H[2]>2 and all(len(g)>=h for g,h in zip(G,H))
 free=[g[h-2:] for g,h in zip(G,H)]
 def same(*chars):
  return len(set(chars)-{'#'})<=1 if loose else '#'not in chars and len(set(chars))==1
 def suf(*vals):
  j=0
  for tup in zip(*(s[::-1]for s in vals)):
   if not same(*tup):break
   j+=1
  return j
 a,b,c=free
 L=[suf(a,b),suf(a,c),suf(b,c)]
 common=suf(a,b,c)
 U=common>=1
 V=any(same(a[0],u,v)for u,v in product(b[:-1],c[:-1]))
 T=common==len(a)
 return [common,*L,int(U),int(V),int(T),int(equal and T)]

def all130(t,m,k,loose):
 rules,h,Y=labels129(k)
 I=[i for i,Z in enumerate(rules)if 0 in Z]
 assert len(I)==3
 for sel in combinations(m,len(h)-1):
  if any(r not in group for (a,b,r),group in zip(sel,rules)):continue
  starts=[0]+[b for a,b,r in sel];ends=[a for a,b,r in sel]+[len(t)]
  lengths=[b-a for a,b in zip(starts,ends)]
  if any(a<b for a,b in zip(lengths,h)):continue
  g=[t[starts[i]:ends[i]] for i in I]
  same=len({t[sel[i][0]:sel[i][1]] for i in I})==1
  yield lengths==Y,constraints130(g,[h[i]for i in I],same,loose)

def score130(ledger):
 def agg(rows):
  return [len(rows)]+[max((x[j]for x in rows),default=-1)for j in range(4)]+[sum(x[j]for x in rows)for j in range(4,8)]
 out={}
 for v,(t,m)in ledger.items():
  for k,j in product('DAMG','LH'):
   r=list(all130(t,m,k,j=='H'))
   out[j+v+k]=[agg([x for q,x in r]),agg([x for q,x in r if q])]
 return out

def toys130():
 def brute(g,h,equal):
  P=[]
  for s,m in zip(g,h):
   choices=[]
   for p in combinations(range(1,len(s)),m-1):
    end=[0,*p,len(s)]
    chunks=[s[i:j]for i,j in zip(end,end[1:])]
    assert ''.join(chunks)==s and all(chunks)
    choices.append(tuple(chunks[-2:]))
   P.append(choices)
  U=V=T=0
  for z in product(*P):
   a=int(len({r for p,r in z})==1)
   b=int(len({p for p,r in z})==1)
   U=max(U,a);V=max(V,b);T=max(T,a*b)
  return [U,V,T,T*equal]
 rng=random.Random(130)
 n=0
 for g,h in [(['xyz','nxyz','mxyz'],[2,3,3]),(['xyz','nxyz','mxdz'],[2,3,3])]+[
   ([''.join(rng.choice('ab')for j in range(u+rng.randrange(3)))for u in h],h) for h in [[2,rng.randrange(3,6),rng.randrange(3,6)]for _ in range(210)]]:
  for equal in (0,1):
   assert constraints130(g,h,equal)[4:]==brute(g,h,equal)
   n+=1
 assert n==424
 hits=0
 for _ in range(96):
  lengths=[2,3,4];case=[''.join(rng.choice('ab')for _ in range(sz+2))for sz in lengths]
  take='#'.join(case)
  where=rng.sample([(i,j)for i,t in enumerate(case)for j in range(len(t))],rng.randint(1,4))
  for i,j in where:case[i]=case[i][:j]+'#'+case[i][j+1:]
  actual=constraints130(case,lengths,1,True)
  lower=constraints130(case,lengths,1)
  allvals=[]
  for z in product('ab',repeat=len(where)):
   x=case[:]
   for (i,j),r in zip(where,z):x[i]=x[i][:j]+r+x[i][j+1:]
   q=constraints130(x,lengths,1)
   assert all(u<=v for u,v in zip(lower,q))
   allvals.append(q);hits+=1
  assert list(map(max,zip(*allvals)))==actual
 return n,hits

def audit130(p,s):
 assert fp(p)=='8ccb259baa7f2e91242bf99b5ee87a4ce360bd81ef4c0ce77f0063b76d718e8d'
 assert fp(s)=='9e7c7db64ccac9dcb7390500f97566955a6719cd00f5d707c0286e68c01be5ad'
 assert p[0]==HAN130 and len(p[4])==4 and len(s)==32
 for v in ['P',*tags]:
  assert p[4][v][0]==236
  for j in 'DAMG':
   for t in 'LH':
    whole,special=s[t+v+j]
    assert special[0]==1 and whole[0]>=1
    for row in (whole,special):
     n,k,a,b,c,u,w,z,e=row
     assert min(a,b,c)>=k and min(u,w)>=z>=e>=0 and max(u,w)<=n
    assert all(x>=y for x,y in zip(whole,special))
   for x,y in zip(s['L'+v+j],s['H'+v+j]):
    assert all(a<=b for a,b in zip(x,y))
    if p[4][v][1]==0:assert x==y
def main():
 assert toys130()==(424,650)
 if sys.argv[1:]==['--toys']:
  print('Direct partitions and wildcard enumeration checked.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit130(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('All suffix and equality summaries checked.');return
 assert len(sys.argv)==4,'use BLAR_44 BLAR_236 IVTFF_DIR'
 h,t=(Path(x).read_text(encoding='utf-8').strip()for x in sys.argv[1:3])
 raw={v:(Path(sys.argv[3])/f).read_bytes()for v,f in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 a,z=pre130(raw,t,h)
 assert z==p and pre130(raw,t,h)==(a,z)
 assert score130(a)==s
 print('Prior ledgers and all aggregate scores reproduced.')
if __name__=='__main__':main()
