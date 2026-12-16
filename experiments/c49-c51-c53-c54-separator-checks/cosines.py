"""C51-P: exact cosine screens in disjoint halves, after the C49 intake."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 3:
    raise SystemExit('cosines.py INPUTS COPIALE')
R = Path(sys.argv[1])

def h5(x):
    return hashlib.sha256(x.encode('ascii') if isinstance(x, str) else x).hexdigest()

def stable(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':')) + '\n'
FNS = {'ZL': 'ZL3b-n.txt', 'IT': 'structure/IT2a-n.txt', 'RF': 'calendar/RF1b-er.txt'}
for e, h in zip(FNS, ['bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc', '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5', 'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2']):
    assert h5((R / FNS[e]).read_bytes()) == h
import os, unicodedata as ud, zipfile
import xml.etree.ElementTree as xml

def letters(w):
    return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|[a-z]', w))
H = {}
for ln in (R / 'ZL3b-n.txt').read_text().splitlines():
    a = re.match('^<(f\\d+[rv]\\d*)>\\s+<!', ln)
    if a:
        H[a[1]] = dict(re.findall('\\$(\\w)=([\\w?@]+)', ln))
import itertools
def substr38(w,d):
 if d=='R':return tuple(w)
 if d=='G':return letters(w)
 if d=='P':return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|iiin|iin|in|eee|ee|[a-z]',w))
 raise ValueError

def fp(x):return h5(stable(x))
def source_cop(b):
 assert len(b)==242736 and h5(b)=='10a1d03ae1c85bf06ef1aa7c7ace604bb45e0011263b80b9a4b2333ec0c9f537'
 runs=[];pages=[]
 for line in b.decode('utf-8-sig').splitlines():
  t=line.strip()
  name=re.fullmatch(r'##\s*PAGE\s+(\d+)',t)
  if name:
   pages.append(int(name[1]))
   continue
  if t.startswith('#')or not t:continue
  y=[]
  for tok in t.lower().split()+['']:
   if tok==':'or re.fullmatch('[a-z]+[.]{0,2}',tok):
    y.append(tok)
   elif y:
    runs.append([pages[-1],y]);y=[]
 assert pages==list(range(1,106)),(len(pages),pages)
 return runs

def make_run(tok,prefix,d,syn):
 res=[]
 for j,w in enumerate(tok+['']):
  if re.fullmatch('[a-z]+',w):
   if res:
    n=int(h5('C49|'+prefix+str(j)),16)%5 if syn else 0
    res.append('@'+str(n))
   res.extend(substr38(w,d))
  elif res:
   yield res
   res=[]

def source_ms(edi,d,syn):
 res=[]
 for line in (R/FNS[edi]).read_text().splitlines():
  m=re.match(r'^<(f\d+[rv]\d*)[.]([^.,]+),.P0>(.*)',line)
  if not m:continue
  f,n,y=m.groups()
  toks=[t for t in re.split(r'[.\s]+',re.sub(r'<[^>]*>','',re.sub(r'<[-~]>','.',y)))if t]
  b=int(H[f]['B'])
  res.extend([b,r]for r in make_run(toks,f+'.'+n+'.w',d,syn))
 return res
def census(rows):
 total=Counter();nei=Counter();ctx=defaultdict(lambda:[Counter(),Counter()])
 for j,r in rows:
  for a,b,c in zip(r,r[1:],r[2:]):
   total[b]+=1;nei[a]+=1;nei[c]+=1
   ctx[b][0][a]+=1;ctx[b][1][c]+=1
 return total,nei,ctx
def collapse(ctx,M,targets,total):
 out=[]
 for t in targets:
  both=[]
  for q in ctx[t]:
   row=[q[k]for k in M]
   row.append(sum(q.values())-sum(row))
   assert sum(row)==total[t] and row[-1]>=0
   both.append(row)
  out.append(both)
 return out
def prep49(cop):
 pre={};learning={};hold={}
 def split(name,anchor,rows):
  parts=[[r for r in rows if r[0]%2==p]for p in (0,1)]
  h0=[fp(k)for k in parts]
  data=[census(k)for k in parts]
  for x in (0,1):
   c=name+str(x)
   (f,u,a),(g,v,b)=data[x],data[1-x]
   cand=[k for k in f if f[k]>=60 and g[k]>=30 and k!=anchor]
   cand.sort(key=lambda k:(-f[k],k))
   M=sorted(u,key=lambda k:(-u[k],k))[:16]
   assert len(M)==16 and f[anchor]>=60 and g[anchor]>=30
   keys=[anchor]+cand
   A=collapse(a,M,keys,f)
   B=collapse(b,M,keys,g)
   pre[c]=[h0[x],h0[1-x],fp(M),fp(keys),sum(f.values()),sum(g.values()),len(cand),fp(A),fp(B)]
   learning[c]=A
   hold[c]=B,cand
 split('C','z',source_cop(cop))
 for ed in FNS:
  for d in 'RGP':
   for syn in (False,True):
    split(ed+d+('Y'if syn else 'N'),'@0',source_ms(ed,d,syn))
 assert len(pre)==38
 return pre,learning,hold

def prep51(cop):
 pre={};learning={};hold={}
 p,_,__=prep49(cop)
 assert fp(p)=='0838939d5ffd455b4153c70d15eb3fba4b28187467272956312f90289d78251d'
 def split(name,anchor,rows):
  parts=[[r for r in rows if r[0]%2==p]for p in (0,1)]
  h0=[fp(k)for k in parts]
  data=[census(k)for k in parts]
  whole=sorted({c for _,seq in rows for c in seq})
  for x in (0,1):
   c=name+str(x)
   assert [h0[x],h0[1-x]]==p[c][:2]
   (f,_,a),(g,_,b)=data[x],data[1-x]
   K=sorted((k for k in f if f[k]>=60 and g[k]>=30),key=lambda k:(-f[k],k))
   assert fp([anchor]+[k for k in K if k!=anchor])==p[c][3]
   A,B=[[list(itertools.chain.from_iterable([[m[w]for w in whole]for m in tbl[k]]))for k in K]for tbl in (a,b)]
   for vec,cp in ((A,f),(B,g)):
    assert all(sum(v[:len(whole)])==sum(v[len(whole):])==cp[k]for k,v in zip(K,vec))
   pre[c]=list(map(fp,[K,whole,A,B]))
   learning[c]=A
   hold[c]=(K,B)
 split('C','z',source_cop(cop))
 for ed in FNS:
  for d in 'RGP':
   for syn in (False,True):
    split(ed+d+('Y'if syn else 'N'),'@0',source_ms(ed,d,syn))
 assert len(pre)==38
 return pre,learning,hold

def cos51(a,b):
 num=sum(x*y for x,y in zip(a,b))**2
 denom=sum(x*x for x in a)*sum(x*x for x in b)
 assert len(a)==len(b) and denom>0 and 0<=num<=denom
 h=math.gcd(num,denom)
 return num//h,denom//h
def levels51(n,d):
 return [int(10000*n>=t*t*d)for t in (90,80,95)]
def matrix51(V):
 out=[]
 for i,j in itertools.combinations(range(len(V)),2):
  n,d=cos51(V[i],V[j])
  out.append([i,j,n,d,*levels51(n,d)])
 return out
def fit51(T):
 mats={k:matrix51(v)for k,v in T.items()}
 return {k:fp(v)for k,v in mats.items()},mats
def auc51(m,classes):
 W=T=N=0
 for i,p in enumerate(classes):
  if not p:continue
  for j,g in enumerate(classes):
   if g:continue
   n,d=m[i];r,s=m[j]
   W+=n*s>r*d;T+=n*s==r*d;N+=1
 assert N==sum(classes)*(len(classes)-sum(classes))
 return [W,T,N]
def joint51(a,b):
 assert len(a)==len(b)
 return [[i,j,*[p*q for p,q in zip(x[4:],y[4:])]]for x,y in zip(a,b)for i,j in [x[:2]]if y[:2]==[i,j]]
def summary51(sel,truth,wt):
 n=sum(sel);v=sum(w for w,s in zip(wt,sel)if s)
 if truth is None:return [n,-1,-1,v,-1,-1]
 assert len(sel)==len(truth)==len(wt)
 tp=[s*g for s,g in zip(sel,truth)]
 return [n,sum(truth),sum(tp),v,sum(w*g for w,g in zip(wt,truth)),sum(w*g for w,g in zip(wt,tp))]
def accept51(z,m):
 n,s,t,b,v,w=z
 return s>=m and n and 5*t>=4*n and 2*t>=s and 5*w>=4*b and 2*w>=v
def anchor51(K,B,A,E,both,anchor,syn):
 if anchor not in K:return None
 pos=K.index(anchor)
 use=[i for i in range(len(A))if pos in A[i][:2]]
 I=[sum(A[i][:2])-pos for i in use]
 assert I==[i for i in range(len(K))if i!=pos]
 keys=[K[i]for i in I]
 wt=[sum(B[i])//2 for i in I]
 if anchor=='z':
  truth=[int(len(w)==1 and 'a'<=w<='z')for w in keys];m=10
 elif anchor=='ah':
  truth=[int(w in ['eh','ih','oh','uh'])for w in keys];m=4
 elif syn:
  truth=[int(w in ['@1','@2','@3','@4'])for w in keys];m=4
 else: truth=None
 profile=[]
 for q in range(3):
  a=[A[i][4+q]for i in use]
  b=[both[i][2+q]for i in use]
  sig=fp(sorted(k for k,y in zip(keys,b)if y))
  profile.append([summary51(a,truth,wt),summary51(b,truth,wt),sig])
 if truth is None:return [profile,None,-1]
 p=[A[i][2:4]for i in use];r=[E[i][2:4]for i in use]
 t=[x if x[0]*y[1]<=x[1]*y[0]else y for x,y in zip(p,r)]
 ok=all((u[:3]==[4,4,4] if syn else accept51(u,m))for u in profile[0][:2])
 return [profile,[auc51(v,truth)for v in (p,r,t)],int(ok)]
def shared51(bags,universes):
 out=[]
 intr=set.intersection(*universes)
 assert '@0'in intr
 for q in range(3):
  js=set.intersection(*(g[q] for g in bags))
  assert all(set(t)<=intr for t in js)
  spac=sorted(''.join(w for w in t if w!='@0')for t in js if '@0'in t)
  pairs=sorted([list(t)for t in js if '@0'not in t])
  out.append([len(intr),len(spac),fp(spac),len(pairs),fp(pairs)])
 return out
def held51(hold,predict):
 results={};aliases={};stable_results={};dec={}
 for k,(K,B)in hold.items():
  a=predict[k];e=matrix51(B)
  both=joint51(a,e)
  assert len(both)==len(a)
  ans={t:anchor51(K,B,a,e,both,t,'Y'in k) for t in (['z','ah']if k[0]=='C'else ['@0'])}
  results[k]=[fp(e),fp(both),ans]
  if 'N'in k:
   aliases[k]=[{tuple(sorted([K[i],K[j]]))for i,j,*v in both if v[q]}for q in range(3)]
 def gate(names,anchor):
  return int(all(results[k][2][anchor] and results[k][2][anchor][2]==1 for k in names))
 for d in 'RGP':
  n=[k for k in aliases if k[2]==d]
  y=[k for k in hold if k[2:4]==d+'Y']
  assert len(n)==len(y)==6
  s=shared51([aliases[k]for k in n],[set(hold[k][0])for k in n])
  stable_results[d]=s
  r=gate(['C0','C1'],'z');h=gate(['C0','C1'],'ah');a=gate(y,'@0')
  dec[d]=[r,h,a,r*a*s[0][1]]
 return [results,stable_results,dec]

def toy51():
 from fractions import Fraction
 import random
 g=random.Random(48811)
 a,b,ctx=census([(3,['oh']),(2,['u','v']),(5,['eh','f','ah','f','ih'])])
 assert a==Counter({'f':2,'ah':1}) and b==Counter({'eh':1,'ih':1,'ah':2,'f':2})
 assert ctx['f'][0]==Counter(['ah','eh']) and ctx['f'][1]==Counter(['ah','ih'])
 k=[list(q)for q in itertools.product(range(3),repeat=4)if any(q)]
 mat=matrix51(k)
 assert len(mat)==3160
 for (m,n),(i,j,h,d,*ok)in zip(itertools.combinations(range(80),2),mat):
  assert (i,j)==(m,n)
  a,b=k[m],k[n]
  sq=lambda v:sum(x*x for x in v)
  numerator=(sq([x+y for x,y in zip(a,b)])-sq(a)-sq(b))**2
  val=Fraction(numerator,4*sq(a)*sq(b))
  assert (h,d)==(val.numerator,val.denominator)
  assert ok==[int(val>=Fraction(z,20)**2)for z in (18,16,19)]
 assert cos51([1,2,0,0],[3,6,0,0])==(1,1)
 assert cos51([1,2,0,0],[0,0,1,2])==(0,1)
 for i,z in enumerate((90,80,95)):
  assert levels51(z*z,10000)[i] and not levels51(z*z-1,10000)[i]
 ex=[(0,1),(1,2),(1,1),(2,4)]
 assert auc51(ex,[0,1,1,0])==[3,1,4]
 for q in range(90):
  g.shuffle(ex)
  vals=[Fraction(*z) for z in ex]
  for cats in itertools.product(range(2),repeat=4):
   pairs=[(a,b)for (a,x),(b,y)in itertools.product(zip(vals,cats),repeat=2)if x>y]
   assert auc51(ex,cats)==[sum(a>b for a,b in pairs),sum(a==b for a,b in pairs),len(pairs)]
 I=['@0','@1','@2','@3','@4','b']
 a=[1,0,2,0]
 b=[0,1,0,2]
 u=[a]*5+[b]
 v=[a]*4+[b,b]
 t=matrix51(u);s=matrix51(v)
 g=anchor51(I,u,t,t,joint51(t,t),'@0',True)
 j=anchor51(I,v,t,s,joint51(t,s),'@0',True)
 assert g[2]==1 and j[2]==0 and g[0][0][:2]==[[4,4,4,4,4,4]]*2
 assert j[0][0][1][:3]==[3,4,3]
 assert anchor51(I,v,t,s,joint51(t,s),'ah',False)is None
 assert anchor51(I,u,t,t,joint51(t,t),'@0',False)[2]==-1
 assert not accept51([0,20,0,0,40,0],10)
 assert accept51([10,16,8,10,16,8],10)and not accept51([11,16,8,10,16,8],10)
 r1={('@0','c'),('@0','a'),('bc','d')};r2={('@0','a'),('bc','d'),('e','g')}
 assert shared51([[r1]*3,[r2]*3],[{'@0','a','c','bc','d'},{'@0','a','bc','d','e','g'}])==[[4,1,fp(['a']),1,fp([['bc','d']])]]*3
 return [len(mat),fp(mat),fp([j,g]),1440]

if __name__=='__main__':
 pre,learn,hold=prep51(Path(sys.argv[2]).read_bytes())
 a=[pre,toy51()]
 assert fp(a)=='29bed82082dd30cee8dbb622a3287803c28628e107dd64e65efe1ad6a1230eb2'
 sig,rows=fit51(learn)
 assert fp(sig)=='7e5c90ded444e5bc5c602fcc82196dcdd940d1b24435e5c7883bd6f69ea326cd'
 check,repeated=fit51(learn)
 assert check==sig and repeated==rows
 final=held51(hold,repeated)
 assert fp(final)=='398ff60da4c9ba387c89720f75290052d45ff27a01995245645142d2a041f600'
 print(stable(a)+stable(sig)+stable(final),end='')
