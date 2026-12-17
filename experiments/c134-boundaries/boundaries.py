"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c132-millet/millet.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="aed655a4dfc8a0716b1dd2da4e488d6792ea17da1a8d009c45319ff2bd690123"
spec=importlib.util.spec_from_file_location("_verified134m",src)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
prev=m.prev
fp,digest,ser,tags,PRE127=m.fp,m.digest,m.ser,m.tags,m.PRE127
words132,change132=m.words132,m.change132

import itertools as it, re
from functools import lru_cache
from bisect import bisect_left,bisect_right
FRAME134={
 'F':['f107v',20,[4,2,6,2,7],[18,12,34,10,41],['kaiin','chedy','chedy','kaiin']],
 'B':['f114r',4,[2,12,12,8,3,2],[13,64,63,40,17,15],['daiin','chdy','daiin','chedy','daiin']],
 'J':['f114r',4,[2,25,12,2],[13,131,62,15],['daiin']*3],
 'R':['f105v',32,[3,21,3,3,7,4,8,5,10],[],[]]}
def gaps134(n,markers):
 return [(b,a)for b,a in zip([0]+[y for x,y in markers],[x for x,y in markers]+[n])]
def sse134(n,h,marks):
 return sum((b-a-5*k)**2 for (a,b),k in zip(gaps134(n,marks),h))
def prep134(raw):
 book,_=prev.prev.replayB(raw)
 obj={};sig={}
 for v in tags:
  origin={}
  for row in raw[v].splitlines():
   m=re.fullmatch(rb'<(f\d+[rv])\.(\d+),(.P0)>(.*)',row)
   if m:origin[m[1].decode(),int(m[2])]=m[4].decode('ascii')
  mat=[];wins=[]
  for page,ls in book[v+'L0']:
   for u,w,t in prev.prev.bseg(ls):
    ns=[j for j,_ in ls[u:w]]
    mat.append([page,ns,len(t),t.count('#'),prev.marks127(t)])
    if any(page==a and ns[0]==b for a,b,*_ in FRAME134.values()):
     wins.append((page,ns,ls[u:w],t))
  assert fp(mat)==PRE127[v][-1]
  for key,(a,b,h,gaps,toks) in FRAME134.items():
   for kind in 'CD':
    rows=[];ready=[]
    for page,ns,pairs,text in wins:
     if page!=a or ns[0]!=b or key=='R'and ns!=list(range(32,39)):continue
     words=[]
     for j,s in pairs:
      w=words132(origin[page,j],'L',kind)
      assert ''.join(w)==s
      words.extend(w)
     assert ''.join(words)==text
     if key=='F':words=[v0 for t in words if (v0:=change132(t,'X'))]
     z=''.join(words);n=len(z);lens=tuple(map(len,words))
     if key=='R':
      m=prev.marks127(z)
      assert len(m)==15 and fp(m)==PRE127[v][-2]
      masks=list(it.combinations([r[:2]for r in m],8))
     else:
      here=0;rec=[]
      for e,t in zip(gaps,toks):
       here+=e
       if not z.startswith(t,here):break
       rec.append((here,here+len(t)));here+=len(t)
      if len(rec)!=len(toks) or here+gaps[-1]!=n:continue
      masks=[tuple(rec)]
     losses=[sse134(n,h,m)for m in masks]
     val=min(losses)
     rows.append([ns,n,digest(z.encode()),lens,fp(masks),len(masks),val,losses.count(val)])
     ready.append((n,lens,h,list(zip(losses,masks)),val))
    obj[v+key+kind]=ready
    sig[v+key+kind]=[len(rows),fp(rows)]
 assert len(obj)==24
 return obj,sig
def local134(a,b,k,C):
 # closed endpoints of a nonempty gap with k required pieces.
 if b-a<k:return None
 inside=C[bisect_right(C,a):bisect_left(C,b)]
 P=(a,)+inside+(b,);m=len(P)-1
 lo=a not in C;hi=b not in C
 good=set(range(m))
 if lo:good.discard(0)
 if hi:good.discard(m-1)
 if m==k:R=P;u=len(good)
 elif m>k:
  # Merge everything in excess in the first group unless only the last is partial.
  R=P[:k]+(b,)if hi and not lo else(a,)+P[m-k+1:]
  u=max(0,k-1-int(lo and hi))
 else:
  # Split partial pieces first, then whole pieces by descending spare room.
  spare=k-m;extra=[];u=len(good)
  for i in sorted(range(m),key=lambda i:(i in good,P[i]-P[i+1],i)):
   add=min(spare,P[i+1]-P[i]-1)
   if add:
    extra.extend(range(P[i]+1,P[i]+1+add))
    if i in good:u-=1
    spare-=add
    if spare==0:break
  assert spare==0
  R=tuple(sorted(P+tuple(extra)))
 assert len(R)==k+1 and R[0]==a and R[-1]==b
 assert len(set(inside)^set(R[1:-1]))==abs(m-k)
 assert u==len(set(zip(R,R[1:]))&{(P[i],P[i+1])for i in good})
 return abs(m-k),u
def evaluator134(n,C,h):
 assert tuple(sorted(set(C)))==C and C[0]==0 and C[-1]==n
 S=set(C);W=set(zip(C,C[1:]))
 @lru_cache(None)
 def gap(x,y,k):return local134(x,y,k,C)
 @lru_cache(None)
 def marker(x,y):
  return int(x not in S)+int(y not in S)+bisect_left(C,y)-bisect_right(C,x),int((x,y)in W)
 def run(m):
  assert len(h)==len(m)+1
  got=[gap(a,b,k)for (a,b),k in zip(gaps134(n,m),h)]
  if None in got:return [-1,-1]
  got.extend(marker(x,y)for x,y in m)
  return [sum(x)for x in zip(*got)]
 return run
def summary134(q):
 good=[(e,u)for s,e,u in q if e>=0]
 if not good:return [len(q),0,-1,0,-1,0,0,-1]
 a=min(e for e,u in good);b=max(u for e,u in good)
 return [len(q),len(good),a,sum(e==a for e,u in good),b,sum(u==b for e,u in good),good.count((a,b)),min(e for e,u in good if u==b)]
def width134(n,lens,h,states,fix):
 view=tuple(it.accumulate(lens,initial=0))
 go=evaluator134(n,view,h)
 q=[[s,*go(m)]for s,m in states]
 b=summary134(q)
 a=summary134([x for x in q if x[0]==fix])
 rotation=[]
 if a[1]:
  r=[]
  for k in range(n-1):
   cuts=(0,)+tuple(sorted(1+(j-1+k)%(n-1)for j in view[1:-1]))+(n,)
   check=evaluator134(n,cuts,h)
   eu=[check(m)for s,m in states if s==fix]
   assert sum(e>=0 for e,u in eu)==a[1]
   r.append(max(([u,e]for e,u in eu),key=lambda v:(v[0],-v[1])))
  U,E=r[0]
  assert U==a[4] and E==a[7]
  rotation=[fp(r),len(r),sum(u>U or u==U and e<E for u,e in r),r.count([U,E]),sum(u>=U for u,e in r),sum(e<=E for u,e in r)]
 return [n,len(lens),sum(h)+len(h)-1,fp(q),a,b,rotation]
def score134(data):return {key:[width134(*obj)for obj in seq]for key,seq in data.items()}
def toys134():
 count=0
 for n in range(3,10):
  for mask in range(1<<(n-1)):
   C=tuple([0]+[i for i in range(1,n)if mask>>(i-1)&1]+[n]);A=set(C)
   W=set(zip(C,C[1:]))
   for a,b in it.combinations(range(n+1),2):
    for k in range(1,b-a+2):
     actual=[]
     for mid in it.combinations(range(a+1,b),k-1):
      R=(a,)+mid+(b,)
      actual.append((len(set(mid)^(set(range(a+1,b))&A)),len(W&set(zip(R,R[1:])))))
     obs=local134(a,b,k,C)
     if not actual:assert obs is None
     else:
      expected=(min(e for e,u in actual),max(u for e,u in actual))
      assert obs==expected and obs in actual
     count+=1
   for a,b in it.combinations(range(1,n),2):
    h=[max(1,a-1),min(2,n-b)]
    useful=[]
    goal=sum(h)+1
    for t in it.combinations(range(1,n),goal-1):
     D=(0,)+t+(n,)
     if (a,b)!=(D[h[0]],D[h[0]+1]):continue
     useful.append((len(A^set(D)),len(W&set(zip(D,D[1:])))))
    ans=evaluator134(n,C,h)([(a,b)])
    assert tuple(ans)==(min(e for e,u in useful),max(u for e,u in useful))and tuple(ans)in useful
    count+=1
 f=evaluator134(6,(0,1,2,3,4,5,6),[2,2])
 assert f([(1,5)])==[-1,-1]
 return count
def audit134(p,s):
 assert fp(p)=='b38f1fc8ad0a7ef8d5ea6978bd114aa997b08aa1cb924b299500c993059a4f6a'
 assert fp(s)=='6791f3360543a2e676a3fb029ac84387ffa5be38232317790de4dad624e256b9'
 assert set(s)==set(p)=={v+a+b for v in tags for a in 'FBJR' for b in 'CD'}
 for k in s:
  assert len(s[k])==p[k][0]==1
  n,w,c,h,a,b,r=s[k][0]
  assert c==dict(F=25,B=44,J=44,R=72)[k[-2]]
  assert b[0]==(6435 if k[-2]=='R'else 1) and a[0]==a[1]==1
  for t in a,b:
   N,g,e,ne,u,nu,both,eu=t
   assert N>=g>=ne>=both>=1 and g>=nu>=both and 0<=u<=min(c,w)
   assert e==eu and e>=abs(w-c)and (w+c-e)%2==0
  assert r[1]==n-1 and r[3]>=1 and r[4]>=r[2]+r[3]
  if k[-1]=='C'and k[-2]!='J':
   assert 2*a[4]>=c and 20*(r[2]+r[3])<=r[1]
def main():
 assert toys134()==95724
 if sys.argv[1:]==['--toys']:
  print('95,724 exhaustive geometry checks plus an impossible case passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit134(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('24 summaries checked, all nine primary cells pass.');return
 assert len(sys.argv)==2,'use IVTFF_DIR containing all three fixed files'
 raw={v:(Path(sys.argv[1])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 ready,pre=prep134(raw)
 assert pre==p and prep134(raw)==(ready,p)
 assert score134(ready)==s
 print('All position, geometry and phase summaries reproduced.')
if __name__=='__main__':main()
