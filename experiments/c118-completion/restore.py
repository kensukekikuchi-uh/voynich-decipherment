"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c107-budgets/necessary.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="1a2bb2ae3399d50709554e01215c9daf88978d398105265858c2f72c6caeedec"
spec=importlib.util.spec_from_file_location("_verified118",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
tags=prev.tags
scan=prev.scan
prepare=prev.prepare
# Blind central-pair completion, fixed dictionaries and an order-three baseline.
from collections import defaultdict
import math
from string import ascii_lowercase as letters118
digits118=[x+y for x in letters118 for y in letters118]
def visible118(Y):
 return [[f,w[:(len(w)-2)//2],w[(len(w)-2)//2+2:]]for f,w in Y]
def data118(rows,x,answers=False):
 counts=Counter();Y=[]
 for f,_,ss in rows:
  a=int(re.match('^f([0-9]+)',f)[1])
  for w in ss:
   if w is None:continue
   if a%2==x:counts[w]+=1
   elif len(w)>=4:Y.append((a,w))
 if answers:return Y
 X=visible118(Y)
 for dummy in ('aa','zz'):
  assert visible118([(n,l+dummy+r)for n,l,r in X])==X
 queries=sorted(set((l,r)for _,l,r in X))
 assert all(len(r)-len(l)in (0,1)and l for l,r in queries)
 pre=[sum(counts.values()),len(counts),len(X),len({a for a,l,r in X}),len(queries),
      fp(sorted(counts.items())),fp(X),fp(queries)]
 return counts,queries,pre
def pre118(raw):
 _,old=prepare(raw)
 assert fp(old)=='0628ea188255067b2b49663f90ddb6325551da689e8708ee8430c0b78c515bcc'
 tasks={};desc={}
 for v in tags:
  rows=scan(raw[v])[0]
  for x in (0,1):
   c,q,p=data118(rows,x);k=v+str(x)
   tasks[k]=(c,q);desc[k]=p
 return tasks,[fp(old),desc]

def learn118(counts,budget=156):
 def top(C):return set(sorted(C,key=lambda s:(-C[s],s))[:budget])
 U=top(counts);left=Counter();right=Counter();C=Counter();N=Counter()
 for w,n in counts.items():
  assert n>0 and w
  if w not in U:
   for i in range(1,len(w)):
    left[w[:i]]+=1;right[w[i:]]+=1
  r='^^^'+w+'$'
  for i in range(len(w)+1):
   h=r[i:i+3];N[h]+=n;C[h,r[i+3]]+=n
 P=top(left);S=top(right);D=U|{p+s for p in P for s in S};L=set(counts)
 assert U<=D and U<=L and all(''not in x for x in (U,P,S,D,L))
 assert sum(C.values())==sum(N.values())==sum((len(w)+1)*n for w,n in counts.items())
 desc=[len(U),len(P),len(S),len(D),len(D-L),*[fp(sorted(Z))for Z in (U,P,S,D)],
       fp(sorted((h,c,n)for (h,c),n in C.items()))]
 table={h+c:(m+1,N[h]+27)for (h,c),m in C.items()}
 default={h:(1,n+27)for h,n in N.items()}
 return D,L,table,default,desc

def choose118(l,r,model):
 D,L,table,fail,_=model
 # Every candidate has the same score outside this window.
 a=('^^^'+l)[-3:];b=(r+'$')[:3]
 m=[0]*3;n=[1]*3;ans=['']*3;hits=[0]*3
 for t in digits118:
  x=a+t+b;u=d=1
  for j in range(len(x)-3):
   key=x[j:j+4];f=table.get(key)
   if f is None:f=fail.get(key[:3],(1,27))
   u*=f[0];d*=f[1]
  word=l+t+r
  for j,inside in enumerate((True,word in D,word in L)):
   if inside:
    hits[j]+=1
    if u*n[j]>m[j]*d:
     ans[j]=t;m[j]=u;n[j]=d
 assert hits[0]==676 and ans[0]
 return [ans[0],ans[1]or ans[0],ans[2]or ans[0],hits[1],hits[2]]
def fit118(tasks):
 predictions={};fit={}
 for key,(cnt,query)in tasks.items():
  model=learn118(cnt)
  result=[choose118(l,r,model)for l,r in query]
  predictions[key]=(model[0],model[1],dict(zip(query,result,strict=True)))
  fit[key]=model[-1]+[fp(result)]
 return predictions,fit

def gate118(row,groups):
 n,_,_,_,_,v,d,l,*_=row
 delta=d-v
 assert sum(t for k,t in groups)==delta
 signed=sum(t!=0 for k,t in groups);pos=sum(t>0 for k,t in groups)
 tail=sum(math.comb(signed,i)for i in range(pos,signed+1))
 minout=delta-max((t for k,t in groups),default=0)
 return [n>=300,100*delta>=n,d>l,minout>0,200*tail<=2**signed],[signed,pos,tail,2**signed,minout]
def heldone118(Y,pred):
 D,L,mapping=pred
 rows=[[0]*12 for _ in range(5)]
 forms=[set()for _ in rows];group=Counter();flags=[]
 for (f,w),(_,a,b) in zip(Y,visible118(Y),strict=True):
  new=w not in L;within=w in D
  pv,pd,pl,cd,cl=mapping[a,b]
  v,d,l=[a+t+b==w for t in (pv,pd,pl)]
  assert (not within or cd>0)and (new or cl>0)
  assert cd or v==d
  assert cl or v==l
  flags.append(list(map(int,[new,within,v,d,l])))
  if new:group[f]+=d-v
  vals=(1,0,within,cd>0,cl>0,v,d,l,d and not v,v and not d,d and not l,l and not d)
  for i in ([0,1,3 if within else 4]if new else [0,2]):
   forms[i].add(w)
   for j,z in enumerate(vals):rows[i][j]+=z
 for i,s in enumerate(forms):
  rows[i][1]=len(s)
  n,_,rc,dc,lc,v,d,l,w,x,y,z=rows[i]
  assert d-v==w-x and d-l==y-z and rc<=dc<=n and lc<=n
 assert all(a==b+c and b==e+f for a,b,c,e,f in zip(*rows))
 assert rows[3][0]==rows[3][2]and rows[4][2]==0
 groups=sorted(group.items())
 gate,aux=gate118(rows[1],groups)
 return [rows,fp(groups),fp(flags),gate,aux]
def score118(raw,pred,pre):
 scores={}
 for k,p in pred.items():
  rows=scan(raw[k[:2]])[0];Y=data118(rows,int(k[-1]),True)
  assert fp(visible118(Y))==pre[-1][k][-2]
  scores[k]=heldone118(Y,p)
  assert scores[k][0][0][0]==pre[-1][k][2]
 return scores
def toys118():
 from fractions import Fraction
 from itertools import product
 def brute(counts,budget,l,r):
  order=sorted(counts,key=lambda t:(-counts[t],t));U=order[:budget]
  parts={a:set()for a in (0,1)}
  for w in order[budget:]:
   for i in range(1,len(w)):
    parts[0].add(w[:i]);parts[1].add(w[i:])
  P=sorted(parts[0],key=lambda z:(-sum(w!=z and w.startswith(z)for w in order[budget:]),z))[:budget]
  S=sorted(parts[1],key=lambda z:(-sum(w!=z and w.endswith(z)for w in order[budget:]),z))[:budget]
  D=set(U+[a+b for a,b in product(P,S)])
  V=[]
  for m in reversed(digits118):
   w=l+m+r;a='^^^'+w+'$';p=Fraction(1)
   for k in range(3,len(a)):
    h=a[k-3:k];c=a[k]
    num=1;den=27
    for t,j in counts.items():
     z='^^^'+t+'$'
     for b in range(3,len(z)):
      if z[b-3:b]==h:num+=j*(z[b]==c);den+=j
    p*=Fraction(num,den)
   V.append((-p,m,w))
  V.sort()
  d=[i for i in V if i[2]in D];q=[i for i in V if i[2]in counts]
  assert len(V)==676
  return D,[V[0][1],(d or V)[0][1],(q or V)[0][1],len(d),len(q)]
 calls=0
 for C in (Counter(),Counter({'a':1,'b':1,'abcb':1,'bcca':2,'abba':2}),
           Counter({'a':8,'abbc':20,'alba':1,'abca':1,'aabc':2,'af':3,'ab':1,'bbbc':1})):
  for B in (0,2,156):
   model=learn118(C,B)
   for l,r in [('a','c'),('b','a'),('a','bc'),('b','bc'),('a','a'),('ab','ba'),('aaa','aaaa'),('wxyz','xyzz')]:
    D,ref=brute(C,B,l,r);res=choose118(l,r,model);calls+=1
    assert model[0]==D and res==ref
 z=[['f001v2',1,['abca',None,'abca','a']],['f2r',2,['abca','abc','axxab']],
    ['f4r',3,['aaxa','axaa']],['f03r',1,['abdd','axab','ggg']]]
 c,q,p=data118(z,1)
 assert c==Counter({'abca':2,'a':1,'abdd':1,'axab':1,'ggg':1})and p[:5]==[6,5,4,2,2]
 assert q==[('a','a'),('a','ab')]
 pred,f=fit118({'X':(c,q)})
 out=heldone118(data118(z,1,True),pred['X'])
 assert out[0][0][:2]==[4,4]and out[0][1][:2]==[3,3]and out[0][2][:2]==[1,1]
 a,b=gate118([300,0,0,0,0,11,20,15],[(i,x)for i,x in enumerate([1]*10+[-1,0])])
 assert b==[11,10,12,2048,8]and a==[True,True,True,True,False]
 a,b=gate118([300,0,0,0,0,0,9,0],[(i,1)for i in range(9)])
 assert b==[9,9,1,512,8]and all(a)
 a,b=gate118([0]*12,[]);assert not any(x for i,x in enumerate(a)if i!=1)and b==[0,0,1,1,0]
 return [calls,calls*676]

def arithmetic118(p,f,s):
 assert p[0]=='0628ea188255067b2b49663f90ddb6325551da689e8708ee8430c0b78c515bcc'
 assert set(p[1])==set(f)==set(s)=={v+e for v in tags for e in '01'}
 for k,(rows,group,flags,gate,aux) in s.items():
  assert p[1][k][2]==rows[0][0]
  assert all(a==b+c and b==x+y for a,b,c,x,y in zip(*rows))
  assert rows[3][0]==rows[3][2]and not rows[4][2]
  for n,w,rc,dc,lc,v,d,l,gv,hv,gl,hl in rows:
   assert 0<=w<=n and 0<=rc<=dc<=n and 0<=lc<=n
   assert 0<=max(v,d,l)<=n and d-v==gv-hv and d-l==gl-hl
  n,w,rc,dc,lc,v,d,l,*_=rows[1]
  a,b,t,z,j=aux
  assert 0<=b<=a<=p[1][k][3]and t==sum(math.comb(a,i)for i in range(b,a+1))and z==2**a
  assert gate==[n>=300,100*(d-v)>=n,d>l,j>0,200*t<=z]
  u,pr,su,dif,new,*shas=f[k]
  assert max(u,pr,su)<=156 and new<=dif<=u+pr*su
  assert all(len(a)==64 for a in shas+[group,flags])

def main():
 assert toys118()==[72,48672]
 if sys.argv[1:]==['--toys']:
  print('Mask and exhaustive 676-candidate toy tests passed.');return
 p,f,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 arithmetic118(p,f,s)
 if sys.argv[1:]==['--aggregates']:
  print('Recorded arithmetic passed, no real inputs used.');return
 assert len(sys.argv)==2,'argument: IVTFF_DIR, --toys or --aggregates'
 r={v:(Path(sys.argv[1])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 tasks,p0=pre118(r)
 assert p0==p and pre118(r)==(tasks,p)
 pred,f0=fit118(tasks)
 assert f0==f
 t1,p1=pre118(r);assert t1==tasks and p1==p
 pred1,f1=fit118(t1)
 assert pred1==pred and f1==f
 assert score118(r,pred,p)==s
 print('All six mask, dictionary, prediction and score rows matched.')
if __name__=='__main__':main()
