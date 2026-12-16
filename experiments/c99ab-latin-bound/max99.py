"""C99-B. Exact maximum after a necessary chaining test using an existing complete C27-W positive stream."""
from pathlib import Path
import re, sys, json, hashlib, gzip, bisect, random
from collections import defaultdict, Counter
from itertools import product
assert __debug__
def digest(x):
 return hashlib.sha256(x).hexdigest()
def ser(x):
 return (json.dumps(x,separators=(',',':'),ensure_ascii=True,sort_keys=True)+'\n').encode('ascii')
def fp(x):return digest(ser(x))


tags=['ZL','IT','RF']
input99={"A":"6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1","IT":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5","M":"652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6","RF":"eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2","ZL":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"}
lengths=(0,146680,137721,409231,202330,64458)
def ms27(src,tag):
 assert digest(src)==input99[tag]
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
 return list(filter(bool,blocks))

def minima(blocks,k):
 for b,block in enumerate(blocks):
  l=0;c=Counter();m=0
  for r,(_,x)in enumerate(block):
   if x is not None:c[x]+=1;m+=c[x]==2
   if m<k:continue
   while m>=k:
    y=block[l][1];l+=1
    if y is not None:c[y]-=1;m-=c[y]==1
   yield b,l-1,r

def annotate(blocks,windows,k):
 rows=[]
 for b,l,r in windows:
  block=blocks[b];snd=[];idx={}
  for j,(_,t)in enumerate(block[l:r+1]):
   if t is None:continue
   if t not in idx:idx[t]=j
   elif idx[t]>=0:snd.append([idx[t],j]);idx[t]=-1
  assert len(snd)==k
  rows.append([block[l][0],block[r][0],r+1-l,snd])
 return fp(rows)

def index99(raw,archive):
 blocks={}; bymin={};pos={};inner=defaultdict(list)
 for tag in tags:
  B=ms27(raw[tag],tag);blocks[tag]=B
  for k in (11,16):
   vs=list(minima(B,k))
   bymin[tag,k]=vs;pos[tag+str(k)]=annotate(B,vs,k)
   for i,(b,l,r)in enumerate(vs,1):inner[tag,b].append((l,r,k,i))
 data=gzip.decompress(archive)
 assert len(data)==43119146 and digest(data)=='db1c0b9629d84b9362a5b673a47f7538b8131a56160a1f9848955569b1e3b6af'
 H={'/'.join((t,str(k),m,d)):hashlib.sha256()for t,k,m,d in product(tags,[11,16],'MA','+-')}
 seq=defaultdict(dict);last=None
 for n,line in enumerate(data.splitlines(keepends=True),1):
  x=json.loads(line);assert len(x)==16 and ser(x)==line
  v,k,m,d,i,head,tail,j,start,size,pure=x[:11]
  assert m=='A'and 1<=i<=len(bymin[v,k])
  key=tags.index(v),k,'+-'.index(d),i,j,start
  assert last is None or key>last
  last=key
  H['/'.join((v,str(k),m,d))].update(line)
  b,l,r=bymin[v,k][i-1];B=blocks[v][b]
  assert size==r+1-l and B[l][0]==head and B[r][0]==tail
  assert pure==int(all(w is not None for _,w in B[l:r+1]))
  assert 1<=j<=5 and 1<=start<=lengths[j]-size+1
  seq[v,d,k,i].setdefault(j,[]).append(start)
 assert n==301041
 idx=[pos,{k:x.hexdigest() for k,x in H.items()},digest(data)]
 return idx,blocks,{a:sorted(rows)for a,rows in inner.items()},seq

def reaches(l,r,items,L):
 # Keep all starting values that remain reachable. Two cores with the
 # same left endpoint use delta 0, i.e. exact numerical intersection.
 last=None
 for s,ys in items:
  if last is None:
   curr=[y for y in ys if y>=s-l+1]
  else:
   d=s-last;assert d>=0
   curr=[];i=0
   for y in ys:
    while i<len(prev)and prev[i]+2*d<y:i+=1
    if i==len(prev):break
    if prev[i]+d<=y:curr.append(y)
  if not curr:return False
  last=s;prev=curr
 return prev[0]+r-last<=L

def screens(l,r,cols,lens=lengths):
 assert cols
 ok=all(q for _,q in cols)
 if not ok:return [0,0,0]
 books=set.intersection(*(set(q)for _,q in cols))
 coarse=fine=0
 for j in books:
  bit=1<<(j-1);coarse|=bit
  if reaches(l,r,[(s,q[j])for s,q in cols],lens[j]):fine|=bit
 return [1,coarse,fine]

def row99(B,inner,hits,v,d,k):
 row=[];a=b0=c=m=0
 for i,(b,l,r) in enumerate(minima(B,k),1):
  L=inner.get((v,b),())
  beg=bisect.bisect_left(L,(l,));end=bisect.bisect_left(L,(r+1,))
  U=[(s,h,z) for s,t,h,z in L[beg:end]if t<=r]
  n16=sum(h==16 for _,h,_ in U);assert n16
  f,g,q=screens(l,r,[(s,hits.get((v,d,h,z),{}))for s,h,z in U])
  row.append([i,B[b][l][0],B[b][r][0],len(U)-n16,n16,f,g,q])
  a+=f;b0+=bool(g);c+=bool(q);m+=q.bit_count()
 assert 0<=c<=b0<=a<=len(row) and c<=m<=c*5
 return [k,len(row),a,b0,c,m,fp(row)]
def results(B,inner,hits):
 ret={}
 for v,d in product(tags,'+-'):
  a=[];k=16
  while True:
   x=row99(B[v],inner,hits,v,d,k)
   assert k>16 or x[4]>0
   a.append(x)
   if not x[4]:break
   k+=1
  ret[v+d]=a
 return ret
def toys():
 rg=random.Random(4482)
 assert not reaches(0,9,[(1,[3]),(1,[4])],100)
 assert reaches(0,9,[(1,[3]),(1,[3,4]),(3,[7]),(5,[9])],13)
 assert not reaches(0,9,[(1,[3]),(1,[3,4]),(3,[7]),(5,[9])],12)
 assert not reaches(0,9,[(1,[3]),(3,[5,7]),(4,[10])],100)
 assert not reaches(0,9,[(1,[3]),(3,[5,7]),(4,[7]),(4,[9])],100)
 cnt=0
 for rep in range(800):
  l=rg.randrange(4);r=l+rg.randint(1,12)
  lens=[0,15,18]
  cols=[]
  for s in sorted(rg.randint(l,r)for _ in range(rg.randint(1,6))):
   ds={j:sorted(rg.sample(range(1,lens[j]+1),rg.randint(1,4)))for j in [1,2]if rg.randrange(5)}
   cols.append((s,ds))
  A,B,C=screens(l,r,cols,lens)
  assert A==int(all(len(d)>0 for _,d in cols))
  for j in [1,2]:
   bit=1<<(j-1)
   assert bool(B&bit)==all(j in d for s,d in cols)
   ans=False
   for path in product(*(d.get(j,[])for s,d in cols)):
    cnt+=1
    if path[0]<1+cols[0][0]-l or path[-1]+r-cols[-1][0]>lens[j]:continue
    if all(cols[a][0]-cols[a-1][0]<=path[a]-path[a-1]<=2*(cols[a][0]-cols[a-1][0])for a in range(1,len(cols))):ans=True
   assert bool(C&bit)==ans
 viable=0;leak=0
 def rep(xs):return sum(a>=2 and x is not None for x,a in Counter(xs).items())
 for xs in product((0,1,None),repeat=6):
  B=[list(enumerate(xs))]
  anchors=[]
  for k in [1,2]:
   windows=[(l,r)for r in range(6)for l in range(r+1)if rep(xs[l:r+1])>=k>max(rep(xs[l:r]),rep(xs[l+1:r+1]))]
   assert list(minima(B,k))==[(0,l,r)for l,r in windows]
   anchors.extend(windows)
  if rep(xs)<2:continue
  for _ in range(3):
   small=tuple(rg.randrange(2)for i in range(8))
   def exact(sub):
    ok=set()
    for w in product([1,2],repeat=len(sub)):
     n=sum(w)
     for st in range(len(small)-n+1):
      b={};pos=st
      for a,d in zip(sub,w):
       t=small[pos:pos+d];pos+=d
       if a is not None and b.setdefault(a,t)!=t:break
      else:ok.add(st+1)
    return sorted(ok)
   full=exact(xs)
   cols=[(l,exact(xs[l:r+1]))for l,r in sorted(anchors)]
   possible=reaches(0,5,cols,len(small))
   if full:assert possible;viable+=1
   elif possible:leak+=1
 assert viable and leak
 return [cnt,viable,leak]

import io,zipfile,xml.etree.ElementTree as ET,unicodedata as ud
from bisect import bisect_left
from functools import lru_cache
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
 return [tuple(b)for b in books],d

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
 def solve(self,a,keep=None):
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
  if keep is not None:roots&=sum(1<<j for j in keep)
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


def candidates(l,r,cols,L):
 # Backward projection, allow all future starts supported by any later path.
 t=None
 for s,positions in reversed(cols):
  if t is None:P=[x for x in positions if x<=L-r+s]
  else:
   P=[];d=t-s
   for x in positions:
    z=bisect_left(nextp,x+d)
    if z<len(nextp)and nextp[z]<=x+2*d:P.append(x)
  if not P:return []
  t=s;nextp=P
 d=t-l
 return sorted({a for p in P for a in range(max(1,p-2*d),p-d+1)})
def prep99(orig,gz,avic):
 assert len(avic)==22367133
 books,refsig=latin27(avic)
 idx,blocks,inner,hits=index99(orig,gz)
 assert fp(idx)=='d6ca1e561208c1bf317287ae9c0ec4d0651f2e7463a4bc19c05e9f6837d4f842'
 old=results(blocks,inner,hits)
 assert fp(old)=='26a9656bb9d500f80850c0ee4ea882f96898bd27e2821c2366942b5b6fea1e3b'
 jobs={};pub={}
 for t,stats in sorted(old.items()):
  v,d=t[:-1],t[-1];B=blocks[v]
  jobs[t]=[];pub[t]=[]
  for k,_,_,_,c,m,_ in stats[1:-1]:
   todo={};allstarts=[];nwindows=0
   for i,(b,l,r)in enumerate(minima(B,k),1):
    L=inner[v,b]
    U=[(s,h,z) for s,p,h,z in L[bisect.bisect_left(L,(l,)):bisect.bisect_left(L,(r+1,))]if p<=r]
    cols=[(s,hits.get((v,d,h,z),{}))for s,h,z in U]
    if not all(o for s,o in cols):continue
    seen=False
    for j in sorted(set.intersection(*(set(o)for s,o in cols))):
     cand=candidates(l,r,[(s,o[j])for s,o in cols],lengths[j])
     if cand:
      assert cand==sorted(set(cand)) and cand[-1]+r-l<=lengths[j]
      seen=True
      todo[i,j]=([t for _,t in B[b][l:r+1]],cand)
      allstarts.extend([i,j,u]for u in cand)
    nwindows+=seen
   assert nwindows==c and len(todo)==m and allstarts==sorted(allstarts)
   pub[t].append([k,c,m,len(allstarts),fp(allstarts)])
   jobs[t].append((k,todo))
 return [fp(idx),fp(old),refsig,pub],jobs,books
def grouped99(a,b,starts):
 # Chunk in Latin start space. Even at a chunk end 2*n readable words
 # remain available (unless the true book boundary intervenes).
 parts=defaultdict(list)
 for pos in starts:parts[(pos-1)//512].append(pos-1)
 out={}
 for part in parts.values():
  off=part[0]
  chunk=b[off:part[-1]+2*len(a)]
  sol,_=Judge(chunk).solve(a,[v-off for v in part])
  for j,path in sol.items():
   pos=off+j;assert pos in part
   res=apply(a,b,pos,path);assert res
   end,dic=res
   cnt=Counter(a)
   out[pos+1]=[1,len(a),int(None not in a),end-pos,sum(len(x)==2 for x in dic.values()),len(set(dic.values())),len({s for w,s in dic.items()if cnt[w]>1}),digest(path)]
 return out
def score99(jobs,books):
 back=[a[::-1]for a in books]
 results={}
 for tag in sorted(jobs):
  refs=books if tag[-1]=='+'else back
  out=[];best=16
  for k,items in reversed(jobs[tag]):
   rows=[];ok=[]
   for (i,j),(a,starts)in sorted(items.items()):
    sol=grouped99(a,refs[j-1],starts)
    for start in starts:
     row=[i,j,start]+sol.get(start,[0])
     rows.append(row)
     if row[3]:ok.append(row)
   ranges=[]
   for z in [8,9]:
    vals=[r[z]for r in ok]or[-1]
    ranges.extend([min(vals),max(vals)])
   out.append([k,len(rows),len(ok),len({r[0]for r in ok}),len({tuple(r[:2])for r in ok}),sum(r[5]for r in ok),*ranges,fp(rows)])
   if ok:
    best=k;break
  results[tag]=[best,out]
 return results
def test99b():
 a=toys();b=toys27()
 rg=random.Random(2404)
 ctr=0
 for i in range(500):
  l=rg.randrange(4);r=l+rg.randint(1,10);L=rg.randint(7,17)
  cols=sorted([(rg.randint(l,r),sorted(rg.sample(range(1,L+1),rg.randint(1,4))))for k in range(rg.randint(1,6))])
  ce=candidates(l,r,cols,L)
  direct=[]
  for st in range(1,max(1,L+1)):
   ok=False
   for p in product(*(ls for _,ls in cols)):
    ctr+=1
    u=cols[0][0]-l
    if not u<=p[0]-st<=2*u or p[-1]+r-cols[-1][0]>L:continue
    if all(cols[j+1][0]-cols[j][0]<=p[j+1]-p[j]<=2*(cols[j+1][0]-cols[j][0])for j in range(len(p)-1)):ok=True
   if ok:direct.append(st)
  assert direct==ce
 assert candidates(0,3,[(0,[1,2]),(0,[2,3]),(3,[6,8])],10)==[2]
 z=['x',None,'y','z','x','z']
 r=tuple(rg.randrange(4) for j in range(1100))
 for t in (r,r[::-1]):
  starts=[1,3,509,511,512,513,514,1024,1025,1095]
  got=grouped99(z,t,starts)
  for p in starts:
   legal=[bytes(w)for w in product(b'12',repeat=len(z))if apply(z,t,p-1,w)]
   assert bool(legal)==(p in got)
   if legal:assert got[p][-1]==digest(min(legal))
 return [a,b,ctr]
def source():
 return {v:(Path(sys.argv[1])/f).read_bytes()for v,f in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))},Path(sys.argv[2]).read_bytes(),(Path(sys.argv[1])/"alcorpus_0.4.0.zip").read_bytes()

assert test99b()==[[30133,372,95],[400,681],312160]
orig,gz,avic=source()
entry,blocks,inner,hits=index99(orig,gz)
chain=results(blocks,inner,hits)
assert fp(entry)=='d6ca1e561208c1bf317287ae9c0ec4d0651f2e7463a4bc19c05e9f6837d4f842' and fp(chain)=='26a9656bb9d500f80850c0ee4ea882f96898bd27e2821c2366942b5b6fea1e3b'
print(ser(entry).decode(),end='')
print(ser(chain).decode(),end='')
del entry,blocks,inner,hits,chain
pre,_,_=prep99(orig,gz,avic)
print(ser(pre).decode(),end='',flush=True)
assert fp(pre)=='ef7aae00f3d3e8406ee13b4fea43eb478a98cad300621d5e98ba8881e2a56607'
again,jobs,books=prep99(orig,gz,avic)
assert again==pre
print(ser(score99(jobs,books)).decode(),end='',flush=True)
