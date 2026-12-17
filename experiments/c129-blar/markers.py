"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c127-distance/distance.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="e6bae433ffacd0d33747008108231b39db87e157e08234e9bb86f287b39203f3"
spec=importlib.util.spec_from_file_location("_verified129prev",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp,ser,tags,digest,input99=prev.fp,prev.ser,prev.tags,prev.digest,prev.input99

import re,random,math
from decimal import Decimal,localcontext
from functools import lru_cache
from itertools import combinations
BLAR129='99d0d1ea1656571bbba25c31f21015330d9cb3a65d1779866f45879859a4b1aa'
PRE127={"IT":[6930,362,0,15,5,"39c82cb8dfe82e23a1f4ae59e87069a2599f005eb2d1fe458af31e0c01379d1c","083afb27196d7480f99f889ea8b4950e240f837eb3bddd8ac1fa6300ded0715e","b59c77cdc817bd805c694f2bf323b2a913d3b35338217121b57c9265b05fd446"],"P":[1,361,0,15,5,"5806279960c90fd28cda076f4989deef32a967cff0fa40c036eac4a360bf2b68","5264a9487af6c36e297e6c17de41519ff19512d614d1fe668b27e8dd8db68c86","9669e8a336f9188916832526dfba9f0e21ad72e7bf9a7c70171d41c88115cd93"],"RF":[6937,361,0,15,5,"c71585b239f956d1f20ef8ae619aea42538b34660b7944b519b69f7a719624bc","5264a9487af6c36e297e6c17de41519ff19512d614d1fe668b27e8dd8db68c86","1d50c56b0b8c0e37ba1b791a57ce678e844b9c28dbc0f294f5430ad69b42c058"],"ZL":[6937,361,0,15,5,"35b9d81b4277c9aa81a3bdcdc8375dd23a225647e73fcde84fe57c419898acff","5264a9487af6c36e297e6c17de41519ff19512d614d1fe668b27e8dd8db68c86","36232c9570da1258b8603437e137d656a4c7255308ee81857407b10340b95089"]}
tokens129={t:int(t!='daiin')for t in prev.VOC127}
tokens129.update(cheody=2,cheydy=2,chdy=3,chedy=4)
def parse129(s):
 m=[]
 for t,k in tokens129.items():
  m.extend((u.start(),u.start()+len(t),k) for u in re.finditer('(?='+t+')',s))
 return sorted(m)
def pre129(raw,blar):
 assert len(blar)==236 and digest(blar.encode())==BLAR129
 book,_=prev.prev.replayB(raw)
 def emit(k):
  if k=='P':
   yield 'P',[],blar
   return
  for page,lines in book[k+'L0']:
   for a,b,y in prev.prev.bseg(lines):yield page,[n for n,v in lines[a:b]],y
 cases={};sig={}
 for v in ['P',*tags]:
  old=[];obs=[];native=[];goalB=[];goalF=[];q127=[]
  for p,n,s in emit(v):
   if v!='P':
    x=prev.marks127(s)
    old.append([p,n,len(s),s.count('#'),x])
    if p=='f105v' and n==list(range(32,39)):
     assert not q127
     q127.extend([len(s),s.count('#'),len(x),sum(y[2]for y in x),digest(s.encode()),fp(x)])
   m=parse129(s)
   r=[p,n,len(s),s.count('#'),m];obs.append(r)
   if v=='P'or p=='f114r'and n[0]==4:goalB.append(r)
   if p=='f112v'and n[0]==35:goalF.append(r)
   native.append((p,n[0]if n else 0,s,m))
  if v!='P':assert [len(old),*q127,fp(old)]==PRE127[v]
  sig[v]=[len(obs),fp(old)if old else '',fp(obs),[len(goalB),fp(goalB)],[len(goalF),fp(goalF)]]
  cases[v]=native
 return cases,sig

@lru_cache(None)
def loss129(e,h,bee):
 if e==0:return None
 assert e>0 and 0<h<=25
 def scaled(pr):
  with localcontext()as ctx:
   ctx.prec=pr
   v=(Decimal('5.338')if bee else Decimal(5))*h
   if e==v:return 0
   return int((v.ln()-Decimal(e).ln())**2*10**9)
 v=scaled(56)
 assert v==scaled(97)
 return v
def labels129(k):
 D=(0,);A=(0,1)
 if k in 'DA':
  return [D if k=='D'else A]*3,[2,25,12,2],[13,131,62,15]
 if k in 'MG':
  r=D if k=='M'else A
  return [r,(3,)if k=='M' else (2,3),r,(4,),r],[2,12,12,8,3,2],[13,64,63,40,17,15]
 return [(1,)],([2,5] if k=='F'else[1,4]),[8,22]
def value129(s,m,k):
 bee=k in 'DAMG'
 if bee and not 199<=len(s)<=251:return 0,-1
 labels,H,Y=labels129(k)
 # Exact counts and optimal logarithmic distance both propagate by ending index.
 ways={0:1};cost={0:0}
 for j,allowed in enumerate(labels):
  nxt={};cnt={}
  for i,b,a in m:
   if a not in allowed or (not bee and s[i:b]!='dain'):continue
   v=ways.get(i-Y[j],0)
   if v:cnt[b]=cnt.get(b,0)+v
   for pos,z in cost.items():
    if pos>=i:continue
    c=z+loss129(i-pos,H[j],bee)
    if c<nxt.get(b,10**22):nxt[b]=c
  ways,cost=cnt,nxt
  if not cost:break
 assert not ways or cost
 return ways.get(len(s)-Y[-1],0),min((z+loss129(len(s)-p,H[-1],bee)for p,z in cost.items()if p<len(s)),default=-1)

def summarize129(cases):
 out={}
 for v,rows in cases.items():
  for k in ('DAMG'if v=='P'else 'DAMGFI'):
   bee=k in 'DAMG'
   loc=('f114r',4)if bee else('f112v',35)
   scored=[];groups=[[],[],[]];ident=0
   for page,n,s,m in rows:
    a,l=value129(s,m,k)
    scored.append([a,l])
    rec=[int(not bee or 199<=len(s)<=251),a,l]
    if v=='P'or (page,n)==loc:
     groups[0].append(rec)
     if bee and digest(s.encode())==BLAR129:ident+=1
    else:
     groups[1].append(rec)
     if page!=loc[0]:groups[2].append(rec)
   best=min((c for b,a,c in groups[0] if c>=0),default=-1);res=[]
   for g in groups:
    cc=[c for b,a,c in g if c>=0]
    entry=[len(g),sum(b for b,a,c in g),sum(a>0 for b,a,c in g),sum(a for b,a,c in g),len(cc),min(cc,default=-1)]
    if best<0:entry+=[-1]*3
    else:entry+=[sum(c<best for c in cc),cc.count(best),sum(c>best for c in cc)]
    res.append(entry)
   out[v+k]=[fp(scored),res,ident if bee else -1]
 return out

def toys129():
 def simple(s,k):
  bee=k not in 'FI'
  if bee and not 199<=len(s)<=251:return (0,-1)
  allowed,H,Y=labels129(k)
  m=[(i,i+len(t),a)for i in range(len(s))for t,a in tokens129.items() if s.startswith(t,i)]
  assert sorted(m)==parse129(s)
  exact=0;good=[]
  for sub in combinations(sorted(m),len(allowed)):
   if any(t[2]not in a for t,a in zip(sub,allowed)):continue
   if not bee and s[sub[0][0]:sub[0][1]]!='dain':continue
   gaps=[j-i for i,j in zip([0]+[b for a,b,c in sub],[a for a,b,c in sub]+[len(s)])]
   if min(gaps)<=0:continue
   exact+=int(gaps==Y)
   good.append(sum(loss129(e,h,bee)for e,h in zip(gaps,H)))
  return (exact,min(good,default=-1))
 rng=random.Random(7129)
 samples=['x'*8+'dain'+'x'*22,'daiin'+'x'*33,'','x'*50+'daindain']
 for k in 'DM':
  _,_,gaps=labels129(k)
  words=['daiin']*3 if k=='D'else['daiin','chdy','daiin','chedy','daiin']
  y=''.join('x'*n+w for n,w in zip(gaps,words+['']))
  samples.append(y);assert value129(y,parse129(y),k)[0]==1
 for i in range(70):
  t=''.join(rng.choice(list(tokens129))+'x'*rng.randrange(0,35)for j in range(i%9+1))
  samples.append(t+'x'*rng.randrange(0,180))
 q=0
 for s in samples:
  for k in 'DAMGFI':
   assert simple(s,k)==value129(s,parse129(s),k)
   q+=1
 return q

def audit129(p,s):
 assert fp(p)=='461652bf3cacfc31efd0a33a5e4cdae4a5dc23d180945876851e822a33fbc346'
 assert fp(s)=='1acf7f797a84b7ef030ab798c5663a03b18b249b80d20b551e65f39252e32397'
 assert len(p)==4 and len(s)==22
 for k,(sh,(a,b,c),z) in s.items():
  v=k[:-1];j=k[-1]
  assert len(sh)==64 and a[0]+b[0]==p[v][0] and c[0]<=b[0]
  assert a[0]==p[v][3+int(j in 'FI')][0]
  for r in (a,b,c):
   n,l,have,total,ok,m,lo,eq,hi=r
   assert n>=l>=ok>=have>=0 and total>=have
   assert (ok==0)==(m<0) and ((lo,eq,hi)==(-1,-1,-1) if a[5]<0 else min(lo,eq,hi)>=0 and lo+eq+hi==ok)
  if j in 'FI':
   assert z==-1 and a[2]==0 and s[v+'F'][1][0][5]<s[v+'I'][1][0][5]
   continue
  assert a[1:5]==[1,1,1,1] and z==int(v=='P')
  assert a[5]==s['P'+j][1][0][5]
  if v!='P':
   assert c[2]==c[3]==0 and c[4]>0
   if j in 'DMG':assert c[5]>a[5] and c[6:8]==[0,0]
   else:assert c[5]<a[5]
 assert [s[v+'A'][1][2][6]for v in tags]==[8,9,8]
def main():
 assert toys129()==456
 if sys.argv[1:]==['--toys']:
  print('456 exhaustive reference comparisons passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit129(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('All rows and primary comparison checked.');return
 assert len(sys.argv)==3,'use BLAR_236 IVTFF_DIR'
 blar=Path(sys.argv[1]).read_text(encoding='utf-8').strip()
 raw={v:(Path(sys.argv[2])/f).read_bytes()for v,f in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 a,z=pre129(raw,blar)
 assert z==p and pre129(raw,blar)==(a,z)
 assert summarize129(a)==s
 print('All position and score digests matched.')
if __name__=='__main__':main()
