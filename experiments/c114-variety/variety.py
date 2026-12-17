"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c112-variants/fixed.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="9cc7871037a292545eb31277bde619a0ecb5a9071b37ef4afb77ae2c6b60024e"
spec=importlib.util.spec_from_file_location("_verified114",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
tags=prev.tags
candidates105=prev.candidates105
pre112=prev.pre112
score112=prev.score112
assign112=prev.assign112
row112=prev.row112
free112=prev.free112
limits112=prev.limits112
toys112=prev.toys112
# C114-K | broaden the input pool and bound the variety of gap spellings.
from itertools import accumulate
def positions114(book,cases,pre,old):
 assert fp(pre)=='88bfd3c3f49b13d6f5b4799439e75ba9b4df73ceb0dd57dfed6c2d3acabcf69f'
 assert fp(old)=='90424ce21f9d379221cf61248aa56762714e484fe07ea3392d1724b9972b7e2d'
 out={};pool={}
 for v,pages in book.items():
  data=[(t,q)for t,b,q in candidates105(pages,180)if q>=180]
  keys=[k for k,q in data];pool[v]=keys
  for z in 'VU':
   u=pre[-1][v+z][0]
   assert 289-u>=180 and cases[v+z]==[k for k,q in data if q>=289-u]
  out[v]=[len(data),fp(keys),fp([q for k,q in data]),max(map(len,keys))]
 return pool,[fp(pre),fp(old),out]

def variety114(F,I):
 by=defaultdict(list);pool=defaultdict(set)
 for (g,G),positions in I.items():
  assert positions
  by[g].append(free112(positions));pool[G].update(positions)
 H=max(F.values());Q=[0]*H;marg=[]
 for g,d in sorted(F.items()):
  last=0
  values=sorted(by[g],reverse=True)+[0]*H
  a=[]
  for i in range(H):
   gain=min(d-last,values[i])
   assert not a or a[-1]>=gain
   a.append(gain);last+=gain;Q[i]+=last
  marg.extend(filter(bool,a))
 w=sorted((free112(p)for p in pool.values()),reverse=True)
 capacities=list(accumulate(w,initial=0))
 need=list(accumulate(sorted(F.values(),reverse=True),initial=0))
 P=[max(x-capacities[min(len(w),i*h)]for i,x in enumerate(need))for h in range(1,H+1)]
 assert all(0<=k<=sum(F.values())for k in P+Q)
 assert P==sorted(P,reverse=True)and Q==sorted(Q)
 return Q,P,list(accumulate(sorted(marg,reverse=True)))

def total114(C,limit,required):
 if C[-1]>limit:return -1
 return next((i+1 for i,x in enumerate(required)if x>=225-limit),-1)
def summary114(rows,u):
 C=[sum(r[3][i]<=29+u for r in rows)for i in range(len(rows[0][3]))]
 assert C==sorted(C)
 first=next((i+1 for i,x in enumerate(C)if x),-1)
 b=math.isqrt(first-1)+1 if first>0 else -1
 m=min((r[4+int(u>0)]for r in rows if r[4+int(u>0)]>=0),default=-1)
 assert (first<0)==(m<0)
 return [u,C,first,b,m]
def score114(args,old,pool):
 book,g,cases,pre=args;F=Counter(row[-1]for row in g if row[1]==2)
 out={}
 for v,pages in book.items():
  L=list(map(len,pages));nr=pre[-1][v+'U'][0];assert nr>0
  sets=assign112(pages,g,pool[v])
  rows=[];previous={}
  for a in pool[v]:
   O,T,I=sets[a];oldrow=row112(sets[a],L,F)
   _,r,h,w,Q1,P1,d,f=oldrow
   Q,P,acc=variety114(F,I)
   assert Q[0]==Q1 and P[0]==P1
   C=[max(318-r,225-h,93-w,225-q,p)for q,p in zip(Q,P)]
   assert C==sorted(C,reverse=True) and C[0]==d
   m=[total114(C,29+u,acc)for u in (0,nr)]
   assert all((C[-1]<=29+u)==(val>=0)for u,val in zip((0,nr),m))
   rows.append([oldrow,Q,P,C,*m]);previous[a]=oldrow
  for z in 'VU':
   key=v+z;assert fp([previous[a]for a in cases[key]])==old[0][key][0]
  ids=[r[3][0]for r in rows];m=min(ids)
  out[v]=[fp(rows),m,ids.count(m),min(139,m),summary114(rows,0),summary114(rows,nr)]
 return out

def toys114():
 rng=random.Random(114);count=0;checks=0
 assert total114([6],5,[220])==-1 and total114([5],5,[211,220,225])==2
 for case in range(60):
  F={g:rng.randrange(1,5)for g in ('aa','ab','bc')}
  I={}
  for g in F:
   for G in ['t','u','v']:
    positions={i*8+rng.randrange(2)for i in range(4)if rng.randrange(2)}
    if positions:I[g,G]=positions
  Q,P,sums=variety114(F,I)
  q,p=limits112(F,I);assert q and sum(q)==Q[0]and p==P[0]
  keys=sorted(I);best=[0]*(len(keys)+1);besth=[0]*max(F.values())
  for pattern in product((0,1),repeat=len(keys)):
   cnt=Counter();depth=Counter()
   for yes,k in zip(pattern,keys):
    if yes:cnt[k[0]]+=free112(I[k]);depth[k[0]]+=1
   total=sum(min(d,cnt[g])for g,d in F.items());size=sum(pattern)
   best[size]=max(best[size],total)
   for i in range(max(1,max(depth.values(),default=0)),len(Q)+1):
    besth[i-1]=max(besth[i-1],total)
   count+=1
  assert Q==besth
  for goal in range(1,sum(F.values())+1):
   expected=next((j for j,k in enumerate(best)if k>=goal),-1)
   assert expected==total114([0],225-goal,sums);checks+=1
  flat=Counter()
  for (g,G),p in I.items():flat[G]+=0
  for i,h in enumerate(range(1,len(P)+1)):
   vals=sorted(F.values(),reverse=True)
   caps=sorted([free112(set().union(*(p for (a,b),p in I.items()if b==G)))for G in flat],reverse=True)
   assert P[i]==max(sum(vals[:j])-sum(caps[:j*h])for j in range(len(F)+1))
 return [count,checks]

def main():
 assert toys112()==[1120,176,4782]
 assert toys114()==[24512,445]
 assert summary114([[[],[],[],[31,30,29],5,4]],0)[2:]==[3,2,5]
 assert summary114([[[],[],[],[31,30,29],5,4]],1)[2:]==[2,2,4]
 if sys.argv[1:]==['--toys']:
  print('C112 and C114 synthetic checks passed.');return
 assert len(sys.argv)==3,'arguments: HTML_PATH IVTFF_DIR (or --toys)'
 raw=prev.prev.source()
 args=pre112(raw);assert pre112(raw)==args
 old=score112(*args)
 pool,pre=positions114(args[0],args[2],args[3],old)
 p,s=Path(__file__).with_name('expected.jsonl').read_bytes().splitlines(keepends=True)
 assert ser(pre)==p and positions114(args[0],args[2],args[3],old)==(pool,pre)
 assert ser(score114(args,old,pool))==s
 print('Earlier C112 checks, extended pool, deficit and variety certificates reproduced.')
if __name__=='__main__':main()
