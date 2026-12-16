"""C27-W-R: exact differential check restricted to IT/11/+ ranks 2433-2496, book 5."""
import xml.etree.ElementTree as ET
import re, unicodedata as ud, sys, json, zipfile, io, hashlib
from pathlib import Path
from collections import defaultdict, Counter
from itertools import product
from functools import lru_cache
from bisect import bisect_left
def digest(x):
 return hashlib.sha256(x).hexdigest()
def ser(x):
 return (json.dumps(x,separators=(',',':'),ensure_ascii=True,sort_keys=True)+'\n').encode('ascii')
def fp(x):return digest(ser(x))

def ms27(src):
 assert digest(src)=='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'
 seen=set(); page=None; blocks=[]
 for ln in src.splitlines():
  if not ln.startswith(b'<'):continue
  a=re.fullmatch(rb'<(f[0-9]+[rv][0-9]*)[.]([^.,]+),.P0>(.*)',ln)
  if not a:page=None;continue
  pg,num,txt=a.groups()
  assert (pg,num)not in seen;seen.add((pg,num))
  if pg!=page:blocks.append([])
  page=pg; txt=re.sub(rb'<[^>]*>',b'',re.sub(rb'<[-~]>',b'.',txt))
  for k,w in enumerate(re.findall(rb'[^.\s]+',txt),1):
   blocks[-1].append((pg.decode()+'.'+num.decode()+'.w'+str(k), w if re.fullmatch(rb'[a-z]+',w) else None))
 jobs=[]; att=[]; pure=0
 for block in blocks:
  start=0;freq=Counter();m=0
  for j,(id,x) in enumerate(block):
   if x is not None:freq[x]+=1;m+=freq[x]==2
   if m!=11:continue
   while True:
    z=block[start][1];start+=1
    if z is not None:
     freq[z]-=1
     if freq[z]==1:m-=1;break
   seq=[e[1] for e in block[start-1:j+1]]
   slots={};pairs=[]
   for i,y in enumerate(seq):
    if y is None:continue
    if y not in slots:slots[y]=i
    elif slots[y]>=0:pairs.append([slots[y],i]);slots[y]=-1
   assert len(pairs)==11 and seq.count(seq[0])==seq.count(seq[-1])==2
   a=[block[start-1][0],id,len(seq),pairs]
   att.append(a);jobs.append((a,seq));pure+=None not in seq
 assert [len(jobs),pure,fp(att)]==[2562,2412,'7dc9ec9641536f5ecd91cf23515103a42ed4d96905b16f4c1a68291df43ca115']
 return jobs[2432:2496],fp(att)

def latin27(src):
 assert digest(src)=='6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
 with zipfile.ZipFile(io.BytesIO(src))as z:
  [fname]=[u for u in z.namelist()if u.split('/')[-1]=='Avic_Canon_la.xml']
  root=ET.fromstring(z.read(fname))
 for t in root.iter():t.tag=t.tag.rsplit('}',1)[-1]
 def cat(t):
  if t.tag in ('sic','note'):return
  if t.tag=='lb':
   yield '\uffff' if t.get('break')=='no'else' ';return
  if t.tag=='choice':
   yield from cat(t.find('corr'));return
  if t.tag in ('p','head'):yield ' '
  if t.text:yield t.text
  for v in t:
   yield from cat(v)
   if v.tail:yield v.tail
  if t.tag in ('p','head'):yield ' '
 books=[]
 for t in root.iter('div'):
  if t.get('type')=='liber':
   v=ud.normalize('NFKC',re.sub(r'\s*\uffff\s*','',''.join(cat(t)))).casefold()
   books.append(re.findall(r'[^\W\d_]+',v))
 assert list(map(len,books))==[146680,137721,409231,202330,64458]
 d=fp(books)
 assert d=='c07e55b0895a81ee6d3a66544b2573957b528bd6fa37718abdc15721a42e4bc8'
 return tuple(books[-1]),d

def sites(mask):
 while mask:
  edge=mask&-mask;yield edge.bit_length()-1;mask-=edge
def span(mask,n):
 # OR the shifts by 0..n; double the length of the occupied range.
 k=1
 while n>0:
  d=min(k,n)
  mask|=mask<<d
  k+=d;n-=d
 return mask

class Judge:
 def __init__(self,b):
  self.b=b
  self.L=len(b);self.full=(1<<len(b))-1
  self.Ls=defaultdict(list)
  for p in range(len(b)):
   self.Ls[b[p:p+1]].append(p)
   if p+2<=len(b):self.Ls[b[p:p+2]].append(p)
  self.frequent=[[j for val,j in self.Ls.items()if len(j)>1 and len(val)==z]for z in (1,2)]
  assert sum(map(len,self.frequent))==sum(len(a)>1 for a in self.Ls.values())
  self.rels={}
 def arc(self,delta,w):
  # The earlier and later occurrence use the identical substring. Their
  # distance lies between w+delta-1 and w+2*delta-2, endpoints included.
  if (delta,w)not in self.rels:
   lo=w+delta-1;hi=lo+delta-1
   A=bytearray((self.L+7)//8);B=A.copy()
   for posts in self.frequent[w-1]:
    for p in posts:
     j=bisect_left(posts,p+lo)
     if j<len(posts)and posts[j]<=p+hi:A[p>>3]|=1<<(p&7)
     j=bisect_left(posts,p-hi)
     if j<len(posts)and posts[j]<=p-lo:B[p>>3]|=1<<(p&7)
   self.rels[delta,w]=(int.from_bytes(A,'little'),int.from_bytes(B,'little'))
  return self.rels[delta,w]
 def solve(self,a):
  cnt=Counter(a);I=[i for i,q in enumerate(a)if q!=None and cnt[q]>1]
  assert I[0]==0 and I[-1]==len(a)-1
  n=len(a);m=len(I)
  rights=defaultdict(list)
  for j,i in enumerate(I):rights[a[i]].append(j)
  Q=[[self.full,self.full>>1]for i in I]
  for loc in rights.values():
   for j,k in zip(loc,loc[1:]):
    for w in (1,2):
     u,v=self.arc(I[k]-I[j],w)
     Q[j][w-1]&=u
     Q[k][w-1]&=v
  gap=[k-j-1 for j,k in zip(I,I[1:])]
  for j in range(m-2,-1,-1):
   g=gap[j];possible=span(Q[j+1][0]|Q[j+1][1],g)>>(g*2+1)
   Q[j][0]&=possible;Q[j][1]&=possible>>1
  for j,g in enumerate(gap):
   reach=span(Q[j][0]|(Q[j][1]<<1),g)<<(g+1)
   Q[j+1][0]&=reach;Q[j+1][1]&=reach
  pins=tuple(a[i]for i in I)
  ids={k:r for r,k in enumerate(rights)}
  K=tuple(ids[v]for v in pins);last=[v[-1]for v in rights.values()]
  @lru_cache(maxsize=2048)
  def postings(v):
   ps=bytearray((self.L+7)//8)
   for p in self.Ls[v]:ps[p>>3]|=1<<(p&7)
   return int.from_bytes(ps,'little')
  def project(j,p,st):
   # Enforce every remaining occurrence of all assigned tuples.
   # All as yet unassigned labels are relaxed JUST for this projection.
   mask=1<<p
   for m1 in range(j,m):
    val=st[K[m1]]
    if val is not None:
     mask=(mask&postings(val))<<len(val)
    else:mask=((mask&Q[m1][0])<<1)|((mask&Q[m1][1])<<2)
    if not mask:return False
    if m1<m-1:mask=span(mask,gap[m1])<<gap[m1]
   return True
  # Cache only full equivalent states. Eviction cannot reject a solution.
  @lru_cache(maxsize=150000)
  def exact(j,p,state):
   t=K[j];s=state[t]
   for w in (1,2):
    if not (Q[j][w-1]>>p)&1:continue
    val=self.b[p:p+w]
    if s is not None and s!=val:continue
    code=b'1' if w==1 else b'2'
    if j==m-1:return code
    if s is None:
     # In the remaining repeated copies of this value, there must
     # be supports within independent distance intervals.
     poses=self.Ls[val];ok=True
     for u in rights[pins[j]][1:]:
      distance=I[u]-I[j];low=p+w+distance-1
      i=bisect_left(poses,low)
      if i==len(poses)or poses[i]>low+distance-1:ok=False;break
     if not ok:continue
     ns=state[:t]+(val,)+state[t+1:]
     if not project(j,p,ns):continue
    elif last[t]==j:ns=state[:t]+(None,)+state[t+1:]
    else:ns=state
    g=gap[j];q=p+w+g
    nextval=ns[K[j+1]]
    if nextval is not None:
     z=self.Ls[nextval];seq=z[bisect_left(z,q):bisect_left(z,q+g+1)]
    else:
     choices=(Q[j+1][0]|Q[j+1][1])>>q
     seq=(q+x for x in sites(choices & ((1<<(g+1))-1)))
    for y in seq:
     tail=exact(j+1,y,ns)
     if tail is not None:
      return code+b'1'*(g-(y-q))+b'2'*(y-q)+tail
   return None
  roots=Q[0][0]|Q[0][1]
  good={}
  for p in sites(roots):
   z=exact(0,p,(None,)*len(ids))
   if z is not None:good[p]=z
  info=exact.cache_info()
  exact.cache_clear();postings.cache_clear()
  return good,[roots.bit_count(),info.hits,info.misses]
def apply(a,b,p,d):
 assert len(a)==len(d)
 j=p;known={}
 for x,c in zip(a,d):
  w=c-48
  if w not in (1,2)or j+w>len(b):return
  val=b[j:j+w]
  j+=w
  if x is None:continue
  if known.setdefault(x,val)!=val:return
 return j,known
def toys27():
 import random
 rng=random.Random(584976)
 tests=0;hits=0
 for n in range(13):
  for j in range(100):
   v=rng.getrandbits(80)
   assert span(v,n)==sumor(v,n)
 for z in range(200):
  n=2+rng.randrange(8)
  a=[rng.choice(('x','y','z',None))for _ in range(n)]
  a[0]=a[-1]='x'
  if n>=5 and z%2:a[1]=a[-2]='y'
  m=2+rng.randrange(14)
  b=tuple(rng.randrange(1+rng.randrange(3))for _ in range(m))
  for ref in (b,b[::-1]):
   oracle={}
   for d in product(b'12',repeat=n):
    for j in range(m-sum(e-48 for e in d)+1):
     if apply(a,ref,j,d):oracle.setdefault(j,bytes(d))
   result,_=Judge(ref).solve(a)
   assert result==oracle
   tests+=1;hits+=len(result)
 assert Judge((1,2,1,2)).solve(['x','x'])[0][0]==b'22'
 return [tests,hits]
def sumor(v,n):
 r=0
 for i in range(n+1):r|=v<<i
 return r

def report27(jobs,b):
 J=Judge(b);qc=[];summary=[];ds=hashlib.sha256();nz=[];numeric=[]
 for rank,(meta,a)in enumerate(jobs,2433):
  got,info=J.solve(a)
  ctr=Counter(a);H=hashlib.sha256();rs=[]
  for p,d in sorted(got.items()):
   e,key=apply(a,b,p,d)
   assert e<=len(b)and len(key)==len(set(a)-{None})
   row=['IT',11,'A','+',rank,*meta[:2],5,p+1,len(a),int(None not in a),e-p,
    sum(len(z)==2 for z in key.values()),len(set(key.values())),
    len({z for x,z in key.items()if ctr[x]>1}),digest(d)]
   raw=ser(row);ds.update(raw);H.update(raw)
   numeric.append([rank,p+1,digest(d)])
   rs.append(p+1)
  qc.append([rank,*info]);summary.append([5,rank,len(rs),H.hexdigest()])
  if rs:nz.append([rank,len(rs),min(rs),max(rs),H.hexdigest(),digest(got[min(rs)-1])])
 return [len(numeric),len(nz),ds.hexdigest(),fp(numeric),fp(summary)]
def main():
 toy=toys27()
 a=Path(sys.argv[1]).read_bytes()
 b,h=latin27(a)
 jobs,m=ms27(Path(sys.argv[2]).read_bytes())
 entry=[toy,m,h,len(jobs),sum(len(r)for _,r in jobs),min(len(r)for _,r in jobs),max(len(r)for _,r in jobs),sum(None not in r for _,r in jobs)]
 assert [entry[3],*entry[5:]]==[64,57,151,63]
 assert fp(entry)=='5cead2bf451ca741d7a74f351017b2b6afc3ae8c4b2ee002e0135cc395229950'
 out=[entry,report27(jobs,b)]
 assert fp(out)=='dc641dd67e19afe2658ad2046cd7564819fead6dd098ffd0487e9425cedca100'
 print(ser(out).decode(),end='')
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Require assertions, do not use -O')
 if len(sys.argv)!=3:raise SystemExit('frame39.py ALCORPUS_ZIP IT2A_N_TXT')
 main()
