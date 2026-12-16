"""C98-C: necessary conditions on the already published alignment. Not a translation."""
from itertools import combinations,product
from collections import Counter
import hashlib,json,sys
def J(x):return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def grouped(h,mode):
 return [(j,j+1+(mode=='D'or(mode in 'BC'and h[j+1]=='治')))for j,c in enumerate(h)if c=='主'and(mode!='B'or h[j+1]=='治')]
def hits(v,scope):
 return sorted((i,i+len(w))for i in range(len(v))for w in scope if v.startswith(w,i))
def editcost(events):
 rows={}
 for a,b in events:
  rows.setdefault(a,Counter())[b]+=1
 return sum(sum(c.values())-max(c.values())for c in rows.values())
def fee(h,v,ha,va):
 h0=v0=0
 r,p=[],[]
 for (a,b),(c,d)in zip(ha+[(len(h),)*2],va+[(len(v),)*2],strict=True):
  if a<h0 or c<v0 or c-v0<a-h0 or (a==h0 and c!=v0):return [-1,-1]
  if a!=h0:
   r.append((h[h0],v[v0]));p.append((h[a-1],v[c-1]))
  h0,v0=b,d
 return [editcost(r),editcost(p)]
def row(h,v,ha,vv):
 ys=[[pick,*fee(h,v,ha,[vv[i]for i in pick])]for pick in combinations(range(len(vv)),len(ha))]
 fees=[(r,p)for _,r,p in ys if r>=0]
 return [len(ha),len(vv),len(ys),len(fees),sum(r==0 for r,p in fees),sum(p==0 for r,p in fees),fees.count((0,0)),*(min((v[i] for v in [(r,p,r+p)for r,p in fees]),default=-1)for i in range(3)),sha(J(ys))]
def toys():
 assert grouped('主治主下','A')==[(0,1),(2,3)]and grouped('主治主下','B')==[(0,2)]and grouped('主治主下','C')==[(0,2),(2,3)] and grouped('主治主下','D')==[(0,2),(2,4)]
 assert row('主治主下','dairlaiin',grouped('主治主下','D'),hits('dairlaiin',['dair','laiin']))[3:7]==[1]*4
 assert row('主治主下','dair',grouped('主治主下','D'),hits('dair',['dair']))[2:5]==[0]*3
 assert fee('axbxc','aaxxbxc',[(1,2),(3,4)],[(3,4),(5,6)])==[0,0]
 assert fee('axaxa','yxzxz',[(1,2),(3,4)],[(1,2),(3,4)])==[1,1]
 assert fee('xab','cz',[(0,1)],[(0,1)])==[-1,-1]
 assert fee('ax','azc',[(1,2)],[(1,2)])==[-1,-1]
 d=0
 for k in range(1,5):
  for h0 in product('ab',repeat=k):
   h='#'.join(h0)
   for x,y in product(['p','q','pp','qp','pq','qq'],repeat=2):
    v='#'.join(x if w=='a'else y for w in h0)
    assert fee(h,v,hits(h,['#']),hits(v,['#']))==[0,0];d+=1
 return d
assert __debug__ and toys()==1080
def scan(h,v):
 assert sha(h)=='494c43f77ece41cc6e1be844a59b599e3b474c657a6eaab7905481a288776a44'
 assert sha(v)=='e4dfb716e6c41c89ecfaa9d3ca36aaefe2fa90787a0d6669606800ee333d8aad'
 return {str(i)+m+s:row(g,v,grouped(g,m),hits(v,['daiin']+(['dair','laiin']if s=='V'else [])))for i,g in enumerate((h,h[:3]+h[7:],h[:3]+h[7:-3]))for m in 'ABCD'for s in 'SV'}

from functools import lru_cache
def project98(h,v,ha,va):
 g=[];l=r=0
 for (a,b),(c,d)in zip(ha+[(len(h),)*2],va+[(len(v),)*2],strict=True):
  assert a>=l and c>=r
  g.append((h[l:a],v[r:c]));l=b;r=d
 return g
def need98(g):
 if any((not s and t) or len(t)<len(s)for s,t in g):return -1
 return max(((len(t)+len(s)-1)//len(s)for s,t in g if s),default=0)
def prepare98(h,v):
 assert sha(J(scan(h,v)))=="c078f7071bb8848c3744f61d7f27bd7597c89c290f72b25288d8709dad61a855"
 jobs={};pre={}
 for i,text in enumerate((h,h[:3]+h[7:],h[:3]+h[7:-3])):
  for mode,sc in product('ABCD','SV'):
   key=str(i)+mode+sc;hpos=grouped(text,mode)
   ev=hits(v,['daiin']+(['dair','laiin']if sc=='V'else []))
   records=[];work=[]
   for pick in combinations(range(len(ev)),len(hpos)):
    va=[ev[j] for j in pick]
    g=project98(text,v,hpos,va);W=need98(g)
    seen={};ok=True
    for (a,b),(c,d)in zip(hpos,va,strict=True):
     if seen.setdefault(text[a:b],v[c:d])!=v[c:d]:ok=False
    c=fee(text,v,hpos,va)
    assert (W<0)==(c[0]<0)
    r=[pick,int(ok),W,int(c==[0,0])]
    records.append(r);work.append((r,g))
   pre[key]=[len(records),sum(r[2]>=0 for r in records),sum(r[3]for r in records),min((r[2]for r in records if r[2]>=0),default=-1),min((r[2]for r in records if r[3]),default=-1),sha(J(records))]
   jobs[key]=work
 return pre,jobs
def splat98(z,n):
 r=1
 while n>0:
  d=min(r,n)
  z|=z<<d;r+=d;n-=d
 return z
def weight98(g):
 # Locally infeasible slots were settled before this stage.
 need=need98(g)
 assert need>=0
 if not need:return 0
 stop=max(len(t)-len(s)+1 for s,t in g if s)
 cnt=Counter(k for s,t in g for k in s)
 xs=sorted(k for k in cnt if cnt[k]>1)
 # Whole nonoverlapping matches in each row are necessary. An arbitrary
 # substring of its shortest row includes every possible value for x.
 domains={}
 for x in xs:
  parts=[(t,s.count(x))for s,t in g if x in s]
  seed=min((t for t,m in parts),key=len)
  cand={seed[i:j]for i in range(len(seed))for j in range(i+1,min(len(seed),i+stop)+1)}
  domains[x]=sorted((w for w in cand if all(t.count(w)>=n for t,n in parts)),key=lambda w:(len(w),w))
  if not domains[x]:return -1
 blocks=[]
 for s,t in g:
  mask=(1<<(len(t)+1))-1;trace=[];q=0;start={}
  for i,k in enumerate(s):
   if k in domains:
    if i>q:trace.append(i-q)
    trace.append(k);q=i+1
    for w in domains[k]:
     if w not in start:
      z=0;pos=t.find(w)
      while pos>=0:z|=1<<pos;pos=t.find(w,pos+1)
      start[w]=z
  if len(s)>q:trace.append(len(s)-q)
  blocks.append((s,t,trace,start,mask))
 def valid(T):
  def advance(z,m,mask):return (splat98(z,m*(T-1))<<m)&mask
  def back(z,m):return splat98(z,m*(T-1))>>(m*T)
  def consistent(state):
   while True:
    shrunk=False
    for s,t,trace,start,mask in blocks:
     direct=[1]
     for slot in trace:
      if type(slot)is int:active=advance(direct[-1],slot,mask)
      else:
       active=0
       for word in state[slot]:active|=(direct[-1]&start[word])<<len(word)
      if not active:return None
      direct.append(active)
     reach=1<<len(t)
     if not reach&direct[-1]:return None
     for j in reversed(range(len(trace))):
      slot=trace[j]
      if type(slot)is int:reach=back(reach,slot)&direct[j]
      else:
       allow=[];active=0
       for word in state[slot]:
        sk=direct[j]&start[word]&(reach>>len(word))
        if sk:active|=sk;allow.append(word)
       if not active:return None
       if len(allow)<len(state[slot]):state[slot]=allow;shrunk=True
       reach=active
     assert reach==1
    if not shrunk:break
   key=min((x for x in xs if len(state[x])>1),key=lambda x:len(state[x]),default=None)
   if key is None:return {x:y[0]for x,y in state.items()}
   for w in state[key]:
    res=consistent(dict(state,**{key:[w]}))
    if res is not None:return res
   return None
  init={x:[w for w in c if len(w)<=T]for x,c in domains.items()}
  if not all(init.values()):return False
  ans=consistent(init)
  if ans is None:return False
  # A separate left-to-right witness with all singleton lengths explicit.
  for s,t in g:
   @lru_cache(None)
   def fill(j,p):
    if j==len(s):return ()if p==len(t)else None
    x=s[j]
    widths=(len(ans[x]),)if x in ans else range(1,min(T,len(t)-p)+1)
    for n in widths:
     if x in ans and not t.startswith(ans[x],p):continue
     sub=fill(j+1,p+n)
     if sub is not None:return (n,)+sub
    return None
   widths=fill(0,0)
   assert widths is not None and len(widths)==len(s) and sum(widths)==len(t)
   p=0
   for k,n in zip(s,widths,strict=True):
    assert 0<n<=T and t[p:p+n]==ans.setdefault(k,t[p:p+n]);p+=n
   assert ''.join(ans[k]for k in s)==t
   fill.cache_clear()
  return True
 lo=need;hi=stop+1
 if valid(lo):return lo
 while hi>lo+1:
  mid=(lo+hi)//2
  if valid(mid):hi=mid
  else:lo=mid
 return hi if hi<=stop else -1
def exact98(jobs):
 tab={};cache={}
 for key,work in sorted(jobs.items()):
  records=[]
  for r,g in work:
   if not r[3]:v=-1
   else:
    t=tuple(g)
    if t not in cache:cache[t]=weight98(g)
    v=cache[t]
    assert v<0 or v>=r[2]
   records.append(r+[v])
  def summary(p):
   ok=[r[-1]for r in records if r[-1]>=0 and (not p or r[1])]
   m=min(ok,default=-1)
   return [len(ok),m,ok.count(m)]
  tab[key]=[len(records),*summary(0),*summary(1),sha(J(records))]
 return tab
def testsD():
 assert weight98([('a','q'*9),('aza','q'*9+'rs'+'q'*9)])==9
 assert weight98([('a','pqz'),('a','prz')])==-1
 assert weight98([('xaby','pqpq')])==1 and weight98([('xyxy','pppp')])==1
 assert weight98([('','')])==0 and weight98([('bb','abcabc'),('','')])==3
 assert need98([('','p')])==-1
 assert need98([('aa','xy'),('','')])==1
 import random
 g0=random.Random(307664)
 tested=possible=0;cases=0
 for j in range(420):
  case=[(''.join(g0.choice('abcz')for _ in range(g0.randrange(1,4))),''.join(g0.choice('pqr')for _ in range(g0.randrange(1,8))))for _ in range(g0.randrange(1,4))]
  if need98(case)<0:continue
  def options(s,t):
   for ends in combinations(range(1,len(t)),len(s)-1):
    out=[];p=0
    for e in ends+(len(t),):out.append(t[p:e]);p=e
    yield list(zip(s,out,strict=True))
  best=None
  for rows in product(*(options(s,t)for s,t in case)):
   tested+=1
   d={}
   if all(d.setdefault(x,v)==v for row in rows for x,v in row):
    score=max(map(len,d.values()));possible+=1
    best=min(best,score) if best else score
  check=weight98(case)
  assert check==(best or -1)
  cases+=1
 return [tested,possible,cases]

import hashlib,itertools,collections,sys,re,json,math,unicodedata,fitz
from pathlib import Path
url='https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf'
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()
b=Path(sys.argv[1]).read_bytes()
assert len(b)==1853132 and sha(b)=='0bc5c02e427307514eaa049f7f264869ae85f20827eb719fbc847ddac5fa5160'
doc=fitz.open(stream=b,filetype="pdf")
def spans(p):
 return [s for t in p.get_text('dict',flags=fitz.TEXT_PRESERVE_WHITESPACE)['blocks'] if 'lines'in t for l in t['lines']for s in l['spans']]
def audit98():
 p=doc[7]; groups=collections.defaultdict(list); eva=[]
 for t in spans(p):
  if t['font']=='F58':eva.append((t['origin'][-1],''.join(t['text'].split())))
  if t['font'].startswith('gkaiu'):
   for c in t['text']:
    if 0x4e00<=ord(c)<=0x9fff:groups[round(t['origin'][1])].append((t['origin'][0],c))
    elif not(c.isspace()or unicodedata.category(c)[0]=='P'):raise ValueError(ord(c))
 hs=[''.join(c for _,c in sorted(g,key=lambda item:item[0]))for _,g in sorted(groups.items())]
 es=[v for _,v in sorted(eva)]
 assert len(es)==len(hs)==8 and all(re.fullmatch(r'[a-zA-Z]+',v)for v in es)
 h=''.join(hs);raw=''.join(es);v=raw.lower()
 return h,v

assert testsD()==[4515,348,323]
h,v=audit98()
print(J(scan(h,v)),end='')
p,_=prepare98(h,v)
print(J(p),end='',flush=True)
assert sha(J(p))=='7bdb7c48fa25a4a567747d02aaf644892e7abf1f23d88c32f8ddfbe261d6caff'
a,items=prepare98(h,v)
assert a==p
print(J(exact98(items)),end='',flush=True)
