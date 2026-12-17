"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c107-budgets/necessary.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="1a2bb2ae3399d50709554e01215c9daf88978d398105265858c2f72c6caeedec"
spec=importlib.util.spec_from_file_location("_verified120",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
tags=prev.tags
scan=prev.scan
prepare=prev.prepare
from collections import defaultdict
from fractions import Fraction
import math

def paper120(f):return int(re.match(r'f([0-9]+)',f)[1])
def anchors120(rows):
 groups=defaultdict(list);ordered=[]
 for f,k,w in rows:
  if len(w)<2:continue
  t=['^']+w+['$']
  for i,x in enumerate(w):
   if t[i] is None or t[i+2]is None:continue
   z=f,k,t[i],t[i+2]
   groups[z].append(x);ordered.append(z)
 return groups,ordered
def candidate120(ra,rb,x):
 # A third file is not an argument of this step.
 train=Counter(w for rows in (ra,rb)for f,k,seq in rows if paper120(f)%2==x for w in seq if w)
 G,ix=anchors120(ra);H,_=anchors120(rb);pairs=[]
 for k in ix:
  if paper120(k[0])%2==x or len(G[k])!=1 or len(H.get(k,()))!=1:continue
  a,b=G[k][0],H[k][0]
  if not(a and b)or not(2<=len(a)==len(b)):continue
  if sum(i!=j for i,j in zip(a,b))!=1:continue
  pairs.append([*k,a,b])
 desc=[sum(train.values()),len(train),len(pairs),len({paper120(z[0])for z in pairs}),
       fp(sorted(train.items())),fp(pairs)]
 assert len(set(tuple(q[:4])for q in pairs))==len(pairs)
 return train,pairs,desc

def sides120(raw):
 return {v[0]:scan(raw[v])[0]for v in tags}
def pre120(raw):
 _,old=prepare(raw)
 assert fp(old)=='0628ea188255067b2b49663f90ddb6325551da689e8708ee8430c0b78c515bcc'
 W=sides120(raw);inputs={};pre={}
 for ab in ('ZI','ZR','IR'):
  for x in (0,1):
   name=ab+str(x)
   f,p,d=candidate120(W[ab[0]],W[ab[1]],x)
   inputs[name]=f,p;pre[name]=d
 return inputs,[fp(old),pre]
def cc120(hist):
 c=Counter();n=Counter()
 for w,amt in hist.items():
  r='^^^'+w+'$'
  for i in range(3,len(r)):
   h=r[i-3:i];z=r[i]
   c[h,z]+=amt;n[h]+=amt
 assert sum(n.values())==sum(c.values())==sum((len(w)+1)*cnt for w,cnt in hist.items())
 return c,n
def prob120(w,model):
 c,n=model;t='^^^'+w+'$';a=b=1
 for i in range(3,len(t)):
  h=t[i-3:i];z=t[i]
  a*=c[h,z]+1;b*=n[h]+27
 return a,b
def predict120(hist,queries):
 c,n=cc120(hist)
 def bet(x,y):return 0 if x>y else 1 if x<y else 2
 tab={w:prob120(w,(c,n))for w in sorted(set(v for q in queries for v in q))}
 out=[]
 for a,b in queries:
  p,q=tab[a];r,s=tab[b]
  v=bet(p*s,r*q);f=bet(hist[a],hist[b])
  out.append([v,f,f if f!=2 else v,int(not(hist[a]or hist[b]))])
 return out,[fp(sorted((h,z,cnt)for (h,z),cnt in c.items())),fp(out)]

def fit120(inputs):
 guesses={};fit={}
 for k,(hist,pairs)in inputs.items():
  q=[row[4:]for row in pairs]
  guesses[k],fit[k]=predict120(hist,q)
 return guesses,fit

def response120(k,q,a,b):
 m=k.get(tuple(q),[])
 if not m:return 3
 if len(m)>1:return 4
 z=m[0]
 if z is None:return 5
 if z==a:return 0
 if z==b:return 1
 return 6

def summarize120(selected):
 J=[[0]*3 for _ in range(3)]
 G=Counter()
 for num,(v,f,c,new),w in selected:
  assert w<=1 and ((f==2 and c==v)or(f!=2 and c==f))and(not new or f==2)
  G[num]+=0 if v==2 else(1 if v==w else -1)
  for z,t in zip(J,(v,f,c)):z[2 if t==2 else int(w!=t)]+=1
 n=len(selected);a=sum(y==0 for k,m,y in selected);b=n-a
 assert all(sum(row)==n for row in J)
 g=sum(G.values());assert g==J[0][0]-J[0][1]
 p=sum(j>0 for j in G.values());d=sum(j!=0 for j in G.values())
 tail=sum(math.comb(d,j)for j in range(p,d+1));rem=g-max(G.values(),default=0)
 gate=[n>=100,g>abs(a-b),g>J[1][0]-J[1][1],rem>0,200*tail<=2**d]
 return [n,a,b,*J,g,p,d,tail,2**d,rem,fp(sorted(G.items())),gate]
def score120(raw,inputs,guesses):
 W=sides120(raw);out={}
 for k,(tt,pairs)in inputs.items():
  held,=set(W)-set(k[:2])
  g,_=anchors120(W[held])
  y=[response120(g,t[:4],*t[4:])for t in pairs]
  report=[y.count(i)for i in (3,4,5,6,0,1)]
  assert sum(report)==len(y)
  keep=[(paper120(row[0]),j,a)for row,j,a in zip(pairs,guesses[k],y,strict=True)if a<=1]
  seq=[keep,[r for r in keep if r[1][3]],[r for r in keep if r[1][1]==2]]
  summary=list(map(summarize120,seq))
  assert summary[0][1:3]==report[4:]and summary[1][0]<=summary[2][0]<=summary[0][0]
  out[k]=[report,fp(y),summary]
 return out
def toys120():
 rows=[('f12r','8',['t','ba','x','t',None,'x']),('f11r2','12',['ss']),
       ('f07v','10',[None,'m','xx','a','bb','d']),('f11r','13',['bb','cc'])]
 z,ids=anchors120(rows);assert len(ids)==11
 assert z['f12r','8','t','x']==['ba',None]and all(t[1]!='12'for t in ids)
 for i,(q,a) in enumerate([([],3),([None,'b'],4),([None],5),(['d'],6),(['a'],0),(['b'],1)]):
  assert response120({('k',):q},['k'],'a','b')==a
 a=rows
 b=[('f12r','8',['t','bc','x']), ('f07v','10',['z','m','xy','a','cb','d']),
    ('f11r','13',['ab','cc']),('f11v','14',['aa','m','b'])]
 hist,pairs,_=candidate120(a,b,0)
 assert [q[4:]for q in pairs]==[['xx','xy'],['bb','cb'],['bb','ab']]
 assert hist==Counter({'t':3,'x':3,'ba':1,'bc':1})
 assert candidate120(a,b,1)[1]==[]
 trials=0
 for T in (Counter(),hist,Counter({'zzz':1,'abcde':5,'cde':1,'abcdfe':10,'abababa':8})):
  C=cc120(T)
  q=[]
  for s in ['ab','cc','abcde','aaaaa','ababc','abababa']:
   for j in range(len(s)):
    t=s[:j]+'z'+s[j+1:];q.append([s,t])
  pred,_=predict120(T,q)
  for (s,t),(v,f,r,nov)in zip(q,pred):
   x=next(i for i in range(len(s))if s[i]!=t[i])
   def part(w):
    R='^^^'+w+'$'
    return math.prod(Fraction(C[0][R[i:i+3],R[i+3]]+1,C[1][R[i:i+3]]+27)
                    for i in range(x,min(x+4,len(w)+1)))
   def tri(a,b):return 2 if a==b else int(a<b)
   assert v==tri(part(s),part(t))and f==tri(T[s],T[t])and r==(v if f==2 else f)
   assert nov==int(not(s in T or t in T));trials+=1
 X=[(i,[0,2,0,1],0)for i in range(10)]+[(11,[2,1,1,0],1),(12,[1,0,0,0],0)]
 row=summarize120(X)
 assert row[3:6]==[[10,1,1],[2,0,10],[12,0,0]] and row[6:12]==[9,10,11,12,2048,8]
 assert summarize120([])[9:12]==[1,1,0]
 return [len(ids),trials]

def audit120(p,f,s):
 assert p[0]=='0628ea188255067b2b49663f90ddb6325551da689e8708ee8430c0b78c515bcc'
 assert set(p[1])==set(f)==set(s)=={ab+t for ab in ('ZI','ZR','IR')for t in '01'}
 for k,(response,sha,rows)in s.items():
  assert sum(response)==p[1][k][2]and rows[0][1:3]==response[-2:]
  assert rows[1][0]<=rows[2][0]<=rows[0][0] and len(rows)==3
  assert all(len(v)==64 for v in [sha,*p[1][k][-2:],*f[k]])
  for n,a,b,v,h,c,g,u,r,t,z,j,digest,flags in rows:
   assert all(sum(y)==n for y in (v,h,c)) and n==a+b
   assert g==v[0]-v[1] and 0<=u<=r<=p[1][k][3] and z==2**r
   assert t==sum(math.comb(r,i)for i in range(u,r+1)) and len(digest)==64
   assert flags==[n>=100,g>abs(a-b),g>h[0]-h[1],j>0,200*t<=z]
def main():
 assert toys120()==[11,78]
 if sys.argv[1:]==['--toys']:
  print('Anchor, answer and ranking toys passed.');return
 p,f,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit120(p,f,s)
 if sys.argv[1:]==['--aggregates']:
  print('Recorded arithmetic passed, no real inputs used.');return
 assert len(sys.argv)==2,'argument: IVTFF_DIR, --toys or --aggregates'
 raw={v:(Path(sys.argv[1])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 inputs,p0=pre120(raw)
 assert p0==p and pre120(raw)==(inputs,p)
 guesses,f0=fit120(inputs)
 assert f0==f
 t1,p1=pre120(raw);assert t1==inputs and p1==p
 pred1,f1=fit120(t1);assert pred1==guesses and f1==f
 assert score120(raw,inputs,guesses)==s
 print('All two-input versus third-version checks matched.')
if __name__=='__main__':main()
