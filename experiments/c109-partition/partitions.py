"""Verified sibling dependency plus local replay. No network, data or key output."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/'c106-gaps/intervals.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='f4328ba3358db34f92ea286e26af5eef0794f491dc00e9b5c95f630a19b98cbb'
spec=importlib.util.spec_from_file_location('_verified109',src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
tags=prev.tags
ser=prev.ser
fp=prev.fp
choose105=prev.choose105
pre106c=prev.pre106c
prep=prev.prep
replay106c=prev.replay106c
graph106b=prev.graph106b
domains106c=prev.domains106c
direct106c=prev.direct106c
positions106b=prev.positions106b
support106b=prev.support106b
key105b=prev.key105b
f106=prev.f106

# C109-P. Uses the already sealed C106-C implementation, see README.
def pre109(raw):
 a,J,pc=pre106c(raw)
 assert fp(pc)=='d789964970c1ab790a86f76cd1b3eb30ab1472e0adc67a44fc1dc30ca662a50e'
 words=[w for _,_,w in prep(raw[0])[0]['W1']]
 n,top,pos=choose105(words);assert n==318 and top==[('味','主治')] and len(words)==359
 pn=[None if t is None else (t[0],t[1],len(w)-sum(t)-3)for t,w in zip(pos,words)]
 triples=set(filter(None,pn))
 assert all(min(x,z,y)>=0 for x,z,y in triples)
 assert {(x,y) for x,z,y in triples if z==2}==set(a[4])
 lengths={v:list(map(len,a[0][v]))for v in tags}
 assert all(len(q)==23 and sum((t+6)//7 for t in q)<=330<=sum(q)for q in lengths.values())
 return a,J,sorted(triples),[fp(pc),fp(pn),len(triples),sum(z!=2 for x,z,y in triples),lengths]

def replay109(a,J):
 accepted=replay106c(a,J)
 old_decision=prev.decision106c
 stream=[]
 def gate(*args):
  r=old_decision(*args);stream.append(r[0]);return r
 prev.decision106c=gate
 try: C=prev.score106c(a,J,accepted)
 finally:prev.decision106c=old_decision
 common=C[0];assert fp(common)=='abca9fc7cd128f2d2ba4413a076d6346328920fd1c5ed358e8fc8a8fd566328e'
 assert fp(C)=='8f8c0f2e7bee9504169e450d78d20116e755b110b4d76cb66cfe6803b5a3963c'
 t=iter(stream)
 sel={v:[p for p in accepted[v] if next(t)==1]for v in tags}
 assert next(t,None)is None
 for v in tags:assert fp(sel[v])==common[0][v][-2]
 return sel,[fp(common),{v:[len(sel[v]),fp(sel[v])]for v in tags}]

def index109(pages,J,triples,pairs):
 # One bit per distinct length triple. Individual entry multiplicities
 # are preserved in C106, not deduplicated in those constraints.
 starts=defaultdict(list)
 first,mid,last=[defaultdict(int)for _ in range(3)]
 ztwo=oth=0;mt=0;gm=defaultdict(int)
 for keyno,(x,z,y)in enumerate(triples):
  m=1<<keyno
  for table,width in zip((first,mid,last),(x,z,y)):
   for k in range(width,8*width+1):table[k]|=m
  if z==2:
   ztwo|=m
   for g,xy in J.items():
    if any((p,s)==(x,y)for p,s in xy):gm[g]|=m
  else:oth|=m
  mt=max(mt,z*8)
 A={a for a,b in pairs}
 lengths=sorted({len(x)for x in A})
 choices=sorted(first.items());serial=0
 for lines in pages:
  body=''.join(lines);cum=[0]
  for line in lines:cum.append(cum[-1]+len(line))
  for l in range(len(lines)):
   ends=cum[l+1:l+8]
   for p,m in choices:
    begin=cum[l]+p
    if begin+2>ends[-1]:break
    for w in lengths:
     if begin+w+1>ends[-1]:break
     a=body[begin:begin+w]
     if a in A:starts[a].append((serial*8,body,begin+w,m,ends))
   serial+=1
 return starts,mid,last,ztwo,oth,mt,gm

def admit109(idx,pair,data):
 a,b=pair;starts,mid,last,ztwo,oth,mt,gm=idx
 O=set();T=set();I={(g,G):set()for g,d in data.items()for G,f,n in d}
 required=defaultdict(list)
 for g,G in I:required[G].append((I[g,G],gm[g]))
 for rid,s,u,mb,ends in starts[a]:
  stop=min(ends[-1],u+mt+len(b))
  j=s.find(b,u,stop)
  while j>=0:
   m=mb&mid.get(j-u,0)
   if m:
    v=j+len(b)
    where=required.get(s[u:j],())if m&ztwo else ()
    for k in range(bisect.bisect_left(ends,v),len(ends)):
     bits=m&last.get(ends[k]-v,0)
     if bits&oth:O.add(rid+k)
     if bits&ztwo:
      T.add(rid+k)
      for t,mask in where:
       if bits&mask:t.add(rid+k)
   j=s.find(b,j+1,stop)
 for g,rows in data.items():
  for G,f,n in rows:assert I[g,G]<=T and f106(I[g,G])==f
 return O,T,I

def admission109(O,T,I):
 return [fp(sorted(O)),fp(sorted(T)),fp([[g,G,sorted(S)]for (g,G),S in sorted(I.items())])]

def dp109(L,N,H,O,a,b,lam):
 # Forward dynamic programming over all legal full row partitions.
 # Zero value intervals can fill any gaps but still pay lambda.
 n=sum(L)
 if lam==0 and a in (0,1) and b in (0,1):
  return f106((H if a else set()) | (O if b else set()))
 base=0;ans=N*lam
 for z in L:
  best=[0]
  for k in range(z):
   val=-10**8
   for d in range(min(7,k+1)):
    e=(base+k-d)*8+d
    gain=a if e in H else 0
    if b>gain and e in O:gain=b
    v=best[k-d]+gain
    if v>val:val=v
   best.append(val-lam)
  ans+=best[z];base+=z
 return ans

def check109(L,N,H,O,a,b,lam):
 # Independent backwards calculation for a witness.
 offset=0;ans=N*lam
 for n in L:
  V=[0]*(n+1)
  for j in reversed(range(n)):
   V[j]=max(V[j+d+1]+max(a*(8*(j+offset)+d in H),b*(8*(j+offset)+d in O))-lam for d in range(min(7,n-j)))
  ans+=V[0];offset+=n
 return ans

params109=((1,0),(0,1),(1,1),(2,1),(1,2))
def lower109(a,b,q,t=225,r=93,free=29):
 return a*(t-q)+b*r-free*max(a,b)
def chosen109(A,I):
 keys=[]
 for (g,G) in I:
  x,y=A[0,g[0]],A[1,g[1]]
  if x and y and x+y==G:keys.append((g,G))
 return sorted(keys)

def decision109(data,cap,I,O,L,N,gt,ot,exempt,limit,dp_limit):
 mat=graph106b(data);D=domains106c(mat);keys=sorted(D)
 goal=gt-exempt;need=goal-len(mat)
 gains={g:v-1 for g,v in cap.items()}
 rows=[((0,i),(1,j),m)for (i,j),m in sorted(mat.items())]
 nodes=0;cut=0;calls=0;answer=None;memo={};cnt=Counter()
 def enough(active,q,leaf):
  # active is a superset on partial assignments. q need only be an
  # upper bound there; in particular this relaxes availability coupling.
  nonlocal calls
  H=set()
  for edge in active:H.update(I[edge])
  idx=tuple(sorted(H));allvals={}
  for a,b in params109:
   low=lower109(a,b,q,gt,ot,exempt)
   for lam in range(max(a,b)+1):
    key=(idx if a else (),a,b,lam)
    if key not in memo:
     if leaf:
      if calls>=dp_limit:return 2
      calls+=1
     else:cnt['partial']+=1
     if len(memo)>6000:memo.clear()
     memo[key]=dp109(L,N,H,O,a,b,lam)
    allvals[a,b,lam]=memo[key]
    if memo[key]<low:return 0
  if leaf:
   for a,b in params109:
    for lam in range(max(a,b)+1):
     if calls>=dp_limit:return 2
     calls+=1
     assert check109(L,N,H,O,a,b,lam)==allvals[a,b,lam]>=lower109(a,b,q,gt,ot,exempt)
  return 1
 def solve(used,d,fixed):
  nonlocal nodes,cut,answer
  number=math.prod(map(len,d.values()))
  if not d:
   v=direct106c(data,cap,fixed)
   assert v==len(data)+used
   if v>=goal:
    chosen=chosen109(fixed,I)
    b=enough(chosen,len(mat)-len(chosen),True)
    if b==1:answer=fixed.copy()
    if b:return b
   cut+=1;return 0
  if nodes>=limit:return 2
  nodes+=1
  touched=Counter();potential={k:Counter()for k in d};pending=[]
  total=used;fixed_active=[];possible=set()
  for i,j,edges in rows:
   free=i in d,j in d;g=i[1]+j[1]
   if not any(free):
    p,s=fixed[i],fixed[j]
    if (p,s)in edges:fixed_active.append((g,p+s))
    continue
   l={};r={};offs=0;mask=[]
   for (p,s),w in edges.items():
    if (p not in d[i] if free[0]else p!=fixed[i])or(s not in d[j] if free[1]else s!=fixed[j]):continue
    # Gain may already have been exhausted by another pair. Such
    # edges still affect H and q even if residual weight is zero.
    mask.append((p,s))
    weight=min(w,gains[p+s])
    if free[0]:l[p]=max(l.get(p,0),weight)
    if free[1]:r[s]=max(r.get(s,0),weight)
    offs=max(offs,weight)
   total+=offs
   if free[0]:touched[i]+=offs;potential[i].update(l)
   if free[1]:touched[j]+=offs;potential[j].update(r)
   if mask:pending.append((i,j,edges,mask))
  if total<need:
   cut+=number;return 0
  alt={};bounds=[0,0]
  for k,vals in d.items():
   mov=potential[k];best=max(mov.values(),default=0)
   bounds[k[0]]+=touched[k]-best;alt[k]=best
  if total-max(bounds)<need:
   cut+=number;return 0
  pool={k:frozenset(p for p in vals if total-bounds[k[0]]-alt[k]+potential[k][p]>=need) for k,vals in d.items()}
  remain=math.prod(map(len,pool.values()))
  cut+=number-remain
  if not remain:return 0
  for i,j,edges,mask in pending:
   for p,s in mask:
    if (i not in pool or p in pool[i])and(j not in pool or s in pool[j]):
     possible.add((i[1]+j[1],p+s))
  if not enough(possible.union(fixed_active),len(mat)-len(fixed_active),False):
   cut+=remain;return 0
  opts={k:sorted(vals,key=lambda p:(-potential[k][p],p))for k,vals in pool.items()}
  v=min(pool,key=lambda k:(len(pool[k]),-alt[k],k))
  left=dict(pool);del left[v]
  for p in opts[v]:
   fixed[v]=p;st=[];now=used
   for i,j,m,mask in pending:
    if i in left or j in left:continue
    x,y=fixed[i],fixed[j];w=m.get((x,y),0)
    if w:
     q=x+y;gain=min(w,gains[q]);gains[q]-=gain;now+=gain;st.append((q,gain))
   b=solve(now,left,fixed)
   for q,gain in st:gains[q]+=gain
   del fixed[v]
   if b:return b
  return 0
 status=solve(0,{k:frozenset(v)for k,v in D.items()},{})
 domain=math.prod(len(v)for v in D.values())
 assert 0<=cut<=domain and nodes<=limit and calls<=dp_limit
 if status==0:assert cut==domain
 if status==1:assert direct106c(data,cap,answer)>=goal
 return status,[domain,cut,nodes,calls,cnt['partial']]

def score109(a,J,triples,accepted):
 book=a[0];base={};logs={};reg=[];yes=[];maybe=[]
 for v in tags:
  pairs=accepted[v];L=list(map(len,book[v]))
  index=positions106b(book[v],J,pairs);idx=index109(book[v],J,triples,pairs)
  budget=1000000;dp_limit=100000
  records=[];rtest=[];states=[];counts=[];rr=[];x=[];y=[]
  for pair in pairs:
   data,cap=support106b(index,pair,True)
   O,T,I=admit109(idx,pair,data);records.append(admission109(O,T,I))
   rtest.append([dp109(L,330,T,O,1,1,t)for t in (0,1)])
   domain=math.prod(map(len,domains106c(graph106b(data)).values()))
   if min(rtest[-1])<289:status,c=0,[domain,domain,0,0,0]
   else:
    rr.append(pair)
    status,c=decision109(data,cap,I,O,L,330,225,93,29,min(200000,budget),min(10000,dp_limit))
   if status==0:assert domain==c[0]==c[1]
   budget-=c[2];dp_limit-=c[3]
   states.append(status);counts.append(c)
   if status==1:x.append(pair)
   if status:y.append(pair)
  base[v]=[len(pairs),fp(records),fp(rtest),len(rr),fp(rr),fp(states)]+[states.count(b)for b in range(3)]+[fp(x),fp(y)]
  reg.append(set(rr));yes.append(set(x));maybe.append(set(y))
  logs[v]=[1000000-budget,100000-dp_limit,sum(z[4]for z in counts),fp(counts)]
 common=[]
 for pool in (reg,yes,maybe):
  q=sorted(set.intersection(*pool),key=key105b)
  common.extend([len(q),fp(q)])
 return [[base,common],logs]

def toy109():
 rng=random.Random(109)
 def parts(n,off):
  if n==0:return [()]
  return [(off*8+k-1,)+x for k in range(1,min(n,7)+1)for x in parts(n-k,off+k)]
 def allparts(L):
  return [sum(t,())for t in product(*(parts(k,sum(L[:j]))for j,k in enumerate(L)))]
 def brute(P,N,H,O,a,b,lam):
  return N*lam+max(sum(max(a*(r in H),b*(r in O))-lam for r in t)for t in P)
 n=0
 for L in [[1,2],[7],[8,1],[1,3,3],[3,1,2]]:
  P=allparts(L);vals=sorted(set(r for t in P for r in t))
  for turn in range(12):
   H={r for r in vals if rng.randrange(2)}
   O={r for r in vals if rng.randrange(2)}
   N=len(rng.choice(P))
   if not turn:H=O=set(vals)
   for a,b in params109:
    for lam in range(max(a,b)+1):
     assert dp109(L,N,H,O,a,b,lam)==check109(L,N,H,O,a,b,lam)==brute(P,N,H,O,a,b,lam)
     n+=1
 # Empty lines are still mandatory; starts/ends may have identical offsets.
 pages=[['','a','xybb','axybb','baxybbr','abb','a#zbb','a#zbb','a','yybb'],['axybb','axybb','axbb','a','bb']]
 J={'ax':[(0,0),(0,0),(1,1)],'ay':[(0,0),(0,0)]}
 triples=[(0,0,0),(0,1,0),(0,2,0),(1,2,1),(0,2,0)]
 p=('a','bb')
 data,cap=support106b(positions106b(pages,J,[p]),p,True)
 O,T,I=admit109(index109(pages,J,triples,[p]),p,data)
 U=set();V=set();E={k:set()for k in I};s=0
 for page in pages:
  for i in range(len(page)):
   for w in range(1,min(7,len(page)-i)+1):
    r=8*(s+i)+w-1;word=''.join(page[i:i+w])
    for j in range(len(word)):
     if word[j]!='a':continue
     for k in range(j+1,len(word)):
      if not word.startswith('bb',k):continue
      G=word[j+1:k]
      for x,z,y in triples:
       if x<=j<=8*x and z<=len(G)<=8*z and y<=len(word)-k-2<=8*y:
        if z!=2:U.add(r)
        else:
         V.add(r)
         for g in J:
          if (x,y)in J[g]and(g,G)in I:E[g,G].add(r)
  s+=len(page)
 assert U==O and V==T and E==I and any('#'in t[1]for t in I)and O&T
 # Exact assignment enumeration under the five weighted relaxations.
 c=0
 for turn in range(40):
  L=[4,2];P=allparts(L);N=4
  data={g:[] for g in ('ac','ad','bd')}
  I={};cap={};O={r for t in P for r in t if rng.randrange(5)==0}
  for G in ('tw','twz','uw'):
   cells=set(r for t in P for r in t if rng.randrange(2))
   f=f106(cells)
   if f<2:continue
   cap[G]=f
   for g in data:
    if rng.randrange(2):
     data[g].append([G,f,rng.randint(2,5)]);I[g,G]=cells
  D=domains106c(graph106b(data));goal=rng.randint(3,6);ans=0
  for vals in product(*D.values()):
   A=dict(zip(D,vals))
   if direct106c(data,cap,A)<goal:continue
   H=set();q=len(data)
   for (g,G),cells in I.items():
    x=A[0,g[0]];y=A[1,g[1]]
    if x and y and x+y==G:H.update(cells);q-=1
   valid=all(brute(P,N,H,O,a,b,lam)>=lower109(a,b,q,goal+1,1,1) for a,b in params109 for lam in range(max(a,b)+1))
   ans=max(ans,int(valid))
  st,cnt=decision109(data,cap,I,O,L,N,goal+1,1,1,100000,100000)
  assert st==ans
  c+=math.prod(map(len,D.values()))
 data={'ax':[['xy',2,2]]}
 args=(data,{'xy':2},{('ax','xy'):{0,8}},set(),[2],2,2,0,0)
 assert decision109(*args,100,50)[0]==1
 assert decision109(*args,100,0)[0]==decision109(*args,0,50)[0]==2
 return [n,c,40]

def main():
 assert toy109()==[720,3974,40]
 if sys.argv[1:]==['--toys']:
  print('C109 and C106 synthetic checks passed');return
 assert len(sys.argv)==3, 'arguments: HTML_PATH IVTFF_DIR (or --toys)'
 raw=prev.source()
 a,J,triples,pre=pre109(raw)
 assert pre109(raw)==(a,J,triples,pre)
 pool,old=replay109(a,J)
 score=score109(a,J,triples,pool)
 expected=Path(__file__).with_name('expected.jsonl').read_bytes()
 assert b''.join(map(ser,(pre,old,score)))==expected
 print('Input, prior C106 replay and C109 aggregates reproduced.')
if __name__=='__main__':main()
