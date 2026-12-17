"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c102-capacity/capacity.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="0aeabe49ff4ef287393738afa07c06167515ad8ce6029879dbebe9b59ed9797e"
spec=importlib.util.spec_from_file_location("_verified127prev",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
src=Path(__file__).resolve().parents[1]/"c126-selection/choices.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="c6584853c101e82bd9fbeb5cb995375cf7d12ebd7aac53a4ef5f2427b5ad8e29"
spec=importlib.util.spec_from_file_location("_verified127prior",src)
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
fp,ser,tags,digest,input99=prev.fp,prev.ser,prev.tags,prev.digest,prev.input99

from functools import lru_cache
from decimal import Decimal, localcontext
from itertools import combinations as cmb127
from collections import Counter as Counter127
import math

VOC127=sorted(('daiin','dair','daim','dain','kaiin','laiin'))
def marks127(s):
 q=[(i,i+len(c),int(c=='daiin')) for i,a in enumerate(s) if a in 'dlk'
    for c in VOC127 if c[0]==a and s.startswith(c,i)]
 assert all(a[1]<=b[0]for a,b in zip(q,q[1:]))
 return q

def pre127(raw,h,row):
 obs,p=prior.parse(h,row)
 assert fp(p)=='98652e1c00c25f1ddd1d571ecb762e68ffd68ea917b48c82cc9ca253da6412d8'
 row=row.removeprefix('<f105v.32>').strip().replace('[','').replace(']','')
 assert marks127(row)==obs[1]
 book,_=prev.replayB(raw)
 def gen(v):
  if v=='P':
   yield 'P',[],row,True,False
   return
  for page,lines in book[v+'L0']:
   for i,j,x in prev.bseg(lines):
    ns=[u for u,_ in lines[i:j]]
    isgoal=page=='f105v' and ns==list(range(32,39))
    other=page!='f105v'or not any(32<=u<=38 for u in ns)
    yield page,ns,x,isgoal,other
 cases={};sig={}
 for v in ('P','ZL','IT','RF'):
  obs0=[];allrows=[];ix=None
  for page,ns,x,goal,other in gen(v):
   m=marks127(x);k=len(x);u=x.count('#')
   if goal:
    assert ix is None
    ix=len(allrows);summary=[k,u,len(m),sum(q[-1]for q in m),digest(x.encode()),fp(m)]
   obs0.append([page,ns,k,u,m]);allrows.append((k,m,len(ns)==7,other,u==0))
  assert ix is not None
  cases[v]=[ix,allrows]
  sig[v]=[len(allrows),*summary,fp(obs0)]
 return cases,sig
INF127=10**17
@lru_cache(None)
def penalty127(size,h):
 assert size>=0 and h>=1 and size<10000
 a=(size-5*h)**2
 if size==0:return a,INF127
 if not a:return 0,0
 def score(prec):
  with localcontext()as ctx:
   ctx.prec=prec
   b=(Decimal(size).ln()-Decimal(5*h).ln())**2
   return int(b*1000000000)
 x=score(55)
 assert x==score(90) and 0<=x<INF127//100
 return a,x
def options127(h,j,n):
 if j==1 or j==n:return [h,h+2]
 return [h]
@lru_cache(None)
def arc127(e,h,flex):
 a,b=penalty127(e,h)
 if not flex:return (a,b,a,b)
 c,d=penalty127(e,h+2)
 return a,b,min(a,c),min(b,d)
def min127(n,m,gaps=(3,21,3,3,7,4,8,5,10),exact=4):
 # Four independent paths per state: NS, NL, VS, VL.
 t=len(gaps)-1;N=len(m);big=[INF127]*4
 if N<t:return [-1]*8
 last={}
 for j in range(t):
  now={}
  for i in range(j,N-t+j+1):
   l,r,b=m[i]
   if not j:
    now[i]={b:arc127(l,gaps[0],False)}
    continue
   vals={}
   for pre in range(j-1,i):
    for k,base in last[pre].items():
     w=arc127(l-m[pre][1],gaps[j],j==1)
     old=vals.get(k+b,big)
     vals[k+b]=[min(a+c,o)for a,c,o in zip(base,w,old)]
   now[i]=vals
  last=now
 aft=[INF127]*8
 for i,R in last.items():
  w=arc127(n-m[i][1],gaps[-1],True)
  for k,base in R.items():
   for q,(a,c)in enumerate(zip(base,w)):
    aft[q]=min(a+c,aft[q])
    if k==exact:aft[q+4]=min(a+c,aft[q+4])
 return [-1 if x>=INF127 else x for x in aft]

def summarize127(ix,rows):
 groups=[[]for _ in range(6)]
 scores={k:[]for k in ('NAS','NAL','VAS','VAL','NBS','NBL','VBS','VBL','D')}
 for i,(n,m,w,other,c)in enumerate(rows):
  vals=min127(n,m)+[abs(n-360)]
  for k,val in zip(scores,vals,strict=True):scores[k].append(val)
  for g,b in zip(groups,(True,other,w,w and other,c,c and other)):
   if b:g.append(i)
 out={}
 for k,data in scores.items():
  tgt=data[ix]
  result=[]
  for group in groups:
   selected=Counter127(data[i]for i in group)
   miss=selected.pop(-1,0);valid=len(group)-miss
   row=[len(group),valid]
   if tgt==-1:row.extend([-1]*3)
   else:
    better=sum(v for r,v in selected.items()if r<tgt)
    row.extend([better,selected[tgt],valid-better-selected[tgt]])
   result.append(row)
  out[k]=[tgt,fp(data),result]
 return out
def score127(cases):
 out={}
 for v,(ix,rows)in cases.items():
  for name,result in summarize127(ix,rows).items():out[v+name]=result
 assert len(out)==36 and out['PNAS'][0]==out['PNBS'][0]==106
 return out
def toys127():
 rng=random.Random(70127);tests=0;combs=0
 for rep in range(85):
  count=rng.randrange(2,10);used=rng.randrange(2,6)
  gaps=[rng.randrange(1,6)for _ in range(used+1)]
  exact=rng.randrange(used+1)
  n=rng.randrange(4);mm=[]
  for j in range(count):
   k=rng.randint(1,4);mm.append((n,n+k,rng.randint(0,1)))
   n+=k+rng.randrange(5)
  best=[[]for _ in range(8)]
  for w in cmb127(mm,used):
   e=[w[0][0]]+[b[0]-a[1]for a,b in zip(w,w[1:])]+[n-w[-1][1]]
   for p,q in product((0,2),(0,2)):
    new=gaps[:];new[1]+=p;new[-1]+=q
    sq=sum((a-5*b)**2 for a,b in zip(e,new))
    ln=sum(penalty127(a,b)[1]for a,b in zip(e,new))if min(e) else None
    for off in [0,4]:
     if off and sum(b for i,j,b in w)!=exact:continue
     for alt in [0,2]:
      if alt==0 and p+q>0:continue
      best[off+alt].append(sq)
      if ln is not None:best[off+alt+1].append(ln)
    combs+=1
  assert min127(n,mm,gaps,exact)==[min(x,default=-1)for x in best]
  tests+=1
 assert len(marks127('#'.join(VOC127)))==6 and not marks127('t#aiin')
 assert penalty127(5,1)==(0,0) and penalty127(6,1)[1]==33241150
 r=summarize127(0,[(350,[],True,False,True),(360,[],True,True,False),(342,[],False,True,True)])
 assert r['D'][2][0]==[3,3,1,1,1] and r['D'][2][5]==[1,1,0,0,1]
 assert r['NAL'][2][0]==[3,0,-1,-1,-1]
 return [tests,combs]

def audit127(p,s):
 assert fp(p)=='fd6053b6debc76568ff02a4b8fcf8517e31f6509f1f4faf71b94fe9ea7cf792d'
 assert fp(s)=='614c3ea21f92a4cdec903e86b48b1fb53c29aad6b5547606f786f95599e16e31'
 assert len(p)==4 and len(s)==36
 for v in ('P','ZL','IT','RF'):
  n,l,u,m,k,y,j,allh=p[v]
  assert all(len(t)==64 for t in (y,j,allh)) and m==15 and k==5 and u==0
  for c in ('D','NAS','NAL','NBS','NBL','VAS','VAL','VBS','VBL'):
   t,sh,a=s[v+c]
   assert len(sh)==64 and len(a)==6 and a[0][0]==n
   for z in a:
    assert z[0]>=z[1]>=0
    if t<0:assert z[2:]==[-1]*3
    else:assert sum(z[2:])==z[1]and min(z)>=0
   if c=='D':assert t==abs(l-360)and all(x[0]==x[1]for x in a)
   if c.startswith('V'):assert t==s[v+'N'+c[1:]][0]
 assert [s[v+'NAL'][2][3][2:]for v in tags]==[[0,0,267],[1,0,252],[1,0,262]]
 assert [s[v+'D'][2][3][2]for v in tags]==[8,35,7]
 assert [s[v+'NAS'][2][3][2:4]for v in tags]==[[0,0]]*3
def main():
 assert toys127()==[85,7644]
 if sys.argv[1:]==['--toys']:
  print('Variable marker, DP and distance checks passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit127(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('Denominators and matched-width ranks verified.');return
 assert len(sys.argv)==3,'use LOCAL_TWO_LINES IVTFF_DIR'
 h,row=(v.strip()for v in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines()if v.strip())
 raw={v:(Path(sys.argv[2])/f).read_bytes()for v,f in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 a,z=pre127(raw,h,row)
 assert z==p and pre127(raw,h,row)==(a,z)
 assert score127(a)==s
 print('All preflight and scored windows verified.')
if __name__=='__main__':main()
