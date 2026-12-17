"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c105-double/markers.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="7092d0ade0f9d403aa0fafa3c0913babbd9c807528bd756c938169e78af9c73f"
spec=importlib.util.spec_from_file_location("_verified112",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
prep=prev.prep
prep105=prev.prep105
run105=prev.run105
candidates105=prev.candidates105
tags=prev.tags
# C112-A: fixed alternatives on one side, any stable marker on the other.
def pre112(raw):
 book,ptr,old=prep105(raw)
 assert fp(old)=='e7ef980604b2ef9e4e944618b9649512a1db6779992b72b6144f274f72f8efaa'
 earlier=run105(book,old)
 assert fp(earlier)=='bc03e65a2ee3868979c80e5ff8b74f3ae5d67231af70c3013a4c540d2fbd033c'
 w=[s for _,_,s in prep(raw[0])[0]['W1']]
 j=[]
 for s,p in zip(w,ptr):
  if p is None:j.append(None);continue
  x,z=p;y=len(s)-x-z-3
  assert s[x]=='味'and s[x+z+1:x+z+3]=='主治'and y>=0
  j.append((x,z,y,s[x+1:x+z+1]))
 g=[t for t in j if t is not None]
 F=Counter(row[-1]for row in g if row[1]==2)
 assert [len(j),len(g),len(F),sum(F.values())]==[359,318,16,225]
 cases={};cop={}
 for v,pp in book.items():
  pool=candidates105(pp,old[-1][v][1])
  assert fp(pool)==earlier[v][0]
  for b in 'VU':
   u=old[-1][v][0]if b=='U'else 0
   A=[t for t,m,f in pool if f>=289-u]
   assert fp(A)==earlier[v][1][b][4]
   cop[v+b]=[u,list(map(len,pp)),len(A),fp(A)]
   cases[v+b]=A
 return book,g,cases,[old[0],fp(j),fp(sorted(F.items())),cop]

def assign112(pages,src,keys,right=('daiin','dair','laiin')):
 # A bit identifies a source item. All three length conditions must
 # concern the same bit even if the output on either side is repeated.
 p,z,y=[defaultdict(int)for _ in range(3)]
 exact=0;bykey=defaultdict(int)
 for i,(x,m,n,g)in enumerate(src):
  b=1<<i
  for d,num in ((p,x),(z,m),(y,n)):
   for j in range(num,8*num+1):d[j]|=b
  if m==2:exact|=b;bykey[g]|=b
 rest=((1<<len(src))-1)^exact
 widths=sorted({len(a)for a in keys})
 ans={a:(set(),set(),defaultdict(set))for a in keys}
 prefix=sorted(p.items());lim=max(z);order=0
 for page in pages:
  full=''.join(page);base=[0]
  for line in page:base.append(base[-1]+len(line))
  hits=sorted((i,i+len(b))for i in range(len(full))for b in right if full.startswith(b,i))
  starts=[t[0]for t in hits]
  for i in range(len(page)):
   ends=base[i+1:i+8];off=8*order;order+=1
   for l,xmask in prefix:
    start=base[i]+l
    if start+2>ends[-1]:break
    for w in widths:
     stop=start+w
     if stop>=ends[-1]:break
     label=full[start:stop]
     if label not in ans:continue
     O,T,I=ans[label]
     for j in range(bisect.bisect_left(starts,stop),len(hits)):
      h,k=hits[j]
      if h-stop>lim or h>=ends[-1]:break
      ab=xmask&z.get(h-stop,0)
      if not ab:continue
      for n in range(bisect.bisect_left(ends,k),len(ends)):
       bits=ab&y.get(ends[n]-k,0)
       if bits&rest:O.add(off+n)
       if bits&exact:
        T.add(off+n);G=full[stop:h]
        for g,mask in bykey.items():
         if bits&mask:I[g,G].add(off+n)
 return ans

def pack112(lengths,N,R):
 # Bit j*(N+1)+r means j parts with r supported parts. Beyond N parts
 # no state is needed. Only the previous seven endpoints can be sources.
 assert N>=1
 W=N+1;mask=(1<<(W*W))-1
 dp=1;base=0
 for n in lengths:
  queue=[dp]
  for i in range(n):
   a=b=0
   for j in range(min(i+1,7)):
    pos=(base+i-j)*8+j
    if pos in R:b|=queue[-1-j]
    else:a|=queue[-1-j]
   dp=((a|b<<1)<<W)&mask
   queue.append(dp)
   if len(queue)>7:del queue[0]
  base+=n
 return (dp>>(N*W)).bit_length()-1

def free112(ids):
 end=0;n=0
 for v in sorted(ids,key=lambda t:(t//8+t%8+1,-t//8)):
  a,d=divmod(v,8)
  if a>=end:end=a+d+1;n+=1
 return n

def limits112(F,I):
 best=Counter();cap=defaultdict(set)
 for (g,G),intervals in I.items():
  assert len(g)==2 and intervals and g in F
  cap[G].update(intervals)
  best[g]=max(best[g],free112(intervals))
 q=[min(F[g],best[g])for g in sorted(F)]
 c=sorted(map(free112,cap.values()),reverse=True)+[0]*len(q)
 deficit=pressure=0
 for d,f in zip(sorted(F.values(),reverse=True),c):
  pressure+=d-f;deficit=max(deficit,pressure)
 return q,deficit

def row112(data,L,F,N=330):
 O,T,I=data;R=O|T
 assert T==set().union(*I.values())
 entry=fp([sorted(R),sorted(T),sorted(O),[[g,G,sorted(r)]for (g,G),r in sorted(I.items())]])
 r=pack112(L,N,R)
 assert 0<=r<=min(N,free112(R))
 q,P=limits112(F,I)
 Q=sum(q);h=free112(T);v=free112(O)
 delta=max(318-r,225-h,93-v,225-Q,P)
 return [entry,r,h,v,Q,P,delta,fp(q)]
def score112(book,g,cases,pre):
 F=Counter(row[-1]for row in g if row[1]==2)
 result={};passers={}
 for v,pages in book.items():
  assert set(cases[v+'V'])<=set(cases[v+'U'])
  sets=assign112(pages,g,cases[v+'U'])
  values={a:row112(data,list(map(len,pages)),F)for a,data in sets.items()}
  for z in 'VU':
   k=v+z;u=pre[-1][k][0]
   rows=[values[t]for t in cases[k]]
   lo=min(b[6]for b in rows)
   A=[t for t in cases[k]if values[t][6]<=29+u]
   passers[k]=set(A)
   result[k]=[fp(rows),max(b[1]for b in rows),sum(b[1]>=289-u for b in rows),lo,sum(b[6]==lo for b in rows),len(A),fp(A)]
  assert passers[v+'V']<=passers[v+'U']
 common={}
 for z in 'VU':
  joint=sorted(set.intersection(*(passers[v+z]for v in tags)),key=lambda s:(len(s),s))
  common[z]=[len(joint),fp(joint)]
 return [result,common]
def toys112():
 rng=random.Random(112)
 def parts(L):
  if not L:return [[]]
  options=[];n=L[0];other=parts(L[1:])
  for mask in range(1<<(n-1)):
   edges=[0]+[j+1 for j in range(n-1)if mask>>j&1]+[n]
   if any(b-a>7 for a,b in zip(edges,edges[1:])):continue
   q=[8*a+(b-a)-1 for a,b in zip(edges,edges[1:])]
   for row in other:options.append(q+[i+8*n for i in row])
  return options
 ncheck=0
 for L in ([1],[3,2],[3,4],[9,2]):
  pp=parts(L)
  for j in range(40):
   x={v for c in pp for v in c if rng.randrange(5)==1}
   out=defaultdict(lambda:-1)
   for row in pp:out[len(row)]=max(out[len(row)],sum(v in x for v in row))
   assert max(out.values())==free112(x)
   for i in range(1,sum(L)+2):
    assert pack112(L,i,x)==out[i];ncheck+=1
 def simple(pages,src,A,B):
  O=set();T=set();I=defaultdict(set)
  head=0
  for page in pages:
   for l in range(len(page)):
    for r in range(l+1,min(len(page),l+7)+1):
     text=''.join(page[l:r]);e=8*head+r-l-1
     for p in range(len(text)):
      if not text.startswith(A,p):continue
      for h in range(p+len(A),len(text)):
       for b in B:
        if text.startswith(b,h):
         G=text[p+len(A):h];s=len(text)-h-len(b)
         for x,z,y,g in src:
          if x<=p<=8*x and z<=len(G)<=8*z and y<=s<=8*y:
           if z==2:T.add(e);I[g,G].add(e)
           else:O.add(e)
    head+=1
  return O,T,I
 A=['a','aa','ab','b'];B=('a','ba')
 sample=[(0,0,0,''),(0,2,0,'ab'),(0,2,0,'cd'),(1,2,0,'cd'),(0,1,2,'x')]
 pages=[['a','','#','b','b','a'],['aa'],['aab','aba','a','b']]
 for k in range(44):
  if k:
   pages=[[rng.choice(['a','b','aaa','aba','','#a'])for _ in range(rng.randint(1,6))]for i in range(2)]
  q=assign112(pages,sample,A,B)
  for a in A:assert q[a]==simple(pages,sample,a,B)
  if k==0:
   assert q['a'][2]['ab','#b']==q['a'][2]['cd','#b']
   assert 48 in q['a'][0]
 # Different source types can collide in one output. Check the necessary
 # bounds on all achievable source assignments, not only the best one.
 count=0
 for t in range(20):
  F=Counter(['aa','aa','bc','ab'])
  occ=['aa','aa','bc','ab']
  I={(g,G):{i*8 for i in range(3) if rng.randrange(2)}for g in F for G in ['pp','ps']}
  I={k:a for k,a in I.items()if a}
  q,P=limits112(F,I)
  for pick in product([None,'pp','ps'],repeat=len(F)):
   m=dict(zip(sorted(F),pick))
   for items in product(range(-1,3),repeat=len(occ)):
    h=[i for i in items if i!=-1]
    if len(h)!=len(set(h)):continue
    if all(x==-1 or x*8 in I.get((g,m[g]),{})for x,g in zip(items,occ)):
     assert len(h)<=sum(q) and len(h)+P<=len(occ);count+=1
 return [ncheck,44*len(A),count]

def main():
 assert toys112()==[1120,176,4782]
 if sys.argv[1:]==['--toys']:
  print('Previous checks and C112 toys verified.');return
 assert len(sys.argv)==3,'arguments: HTML_PATH IVTFF_DIR (or --toys)'
 raw=prev.source();args=pre112(raw)
 assert pre112(raw)==args
 p,s=Path(__file__).with_name('expected.jsonl').read_bytes().splitlines(keepends=True)
 assert ser(args[-1])==p
 assert ser(score112(*args))==s
 print('C112 inputs, six conditions, and both intersections reproduced.')
if __name__=='__main__':main()
