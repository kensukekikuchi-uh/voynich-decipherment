"""C49-S: anchors and putative exchangeability of context roles."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 3:
    raise SystemExit('context.py INPUTS COPIALE')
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

def Dodd(n,memo):
 if n not in memo:
  def mul(l,r):
   if r-l<40:return math.prod(range(2*l+1,2*r+1,2))
   h=(l+r)//2
   return mul(l,h)*mul(h,r)
  i=memo['_']
  while i+512<=n:
   memo[i+512]=memo[i]*mul(i,i+512);i+=512
  memo['_']=i
  w=n//512*512
  memo[n]=memo[w]*mul(w,n)
 return memo[n]
def plus49(a,b):
 assert len(a)==len(b)
 return [x+y for x,y in zip(a,b)]
def D49(a,memo):
 assert len(a)==17
 return math.prod(Dodd(k,memo)for k in a)*Dodd(8,memo),Dodd(sum(a)+8,memo)
def odds49(a,b,memo):
 p,q=D49(plus49(a,b),memo)
 r,s=D49(a,memo);t,u=D49(b,memo)
 return p*s*u,q*r*t
def fl49(n,d):
 assert n>0 and d>0
 k=n.bit_length()-d.bit_length()
 return k-int((n<<max(-k,0))<(d<<max(k,0)))
def qualifies49(L,R):
 return int(L>=0 and R>=0 and L+R>=5)
def get49(A):
 memo={0:1,'_':0};Y=[]
 for a in A[1:]:
  x,y=[fl49(*odds49(r,s,memo))for r,s in zip(A[0],a)]
  Y.append([x,y,qualifies49(x,y)])
 return Y
def fk49(S):
 rows={c:get49(A)for c,A in S.items()}
 return {c:fp(v)for c,v in rows.items()},rows
def judge49(n):
 a,b,c,d,e,f=n
 return a>0 and b>=10 and 5*c>=4*a and 2*c>=b and 5*f>=4*d and 2*f>=e
def delta49(u,v,x,y,memo):
 a,b=odds49(plus49(u,x),plus49(v,y),memo)
 c,d=odds49(u,v,memo)
 return fl49(a*d,b*c)
def score49(A,B,cand,row,mode):
 chosen=[];full=[];pos=right=pa=po=pr=0
 assert len(A)==len(B)==1+len(cand)==1+len(row)
 memo={0:1,'_':0}
 for t,f,z,a in zip(cand,row,A[1:],B[1:]):
  b=sum(z[0]);k=sum(a[0])
  l,r=[delta49(u,v,x,y,memo)for u,v,x,y in zip(A[0],z,B[0],a)]
  yes=int(f[2]and l+r>0)
  gold=int(len(t)==1 and 'a'<=t<='z')if mode=='C'else int(t in ('@1','@2','@3','@4'))if mode=='Y'else -1
  full.append([b,k,*f,l,r,yes,gold])
  if yes:
   chosen.append(t);pa+=k
  if gold==1:
   pos+=1;po+=k;right+=yes;pr+=k*yes
 out=[len(chosen),pos,right,pa,po,pr] if mode!='N'else [len(chosen),-1,-1,pa,-1,-1]
 assert len(set(chosen))==len(chosen)
 return full,chosen,out
def final49(A,H,R):
 signs={};sets={};report={};accept={};common={}
 for c,grid in A.items():
  B,W=H[c]
  full,Y,r=score49(grid,B,W,R[c],c[-2])
  signs[c]=[fp(full),fp(Y)]
  sets[c]=set(Y)
  report[c]=r
  if c[-2]=='C':accept[c]=judge49(r)
  if c[-2]=='Y':accept[c]=r[:3]==[4,4,4]
 for d in 'RGP':
  ms=[e+d+'N'+x for x in '01'for e in FNS]
  shared=set.intersection(*(sets[c]for c in ms))
  common[d]=[len(shared),fp(sorted(shared))]
  accept[d]=bool(shared)and all(accept['C'+x] for x in '01')and all(accept[c[:-2]+'Y'+c[-1]]for c in ms)
 return [signs,report,common,accept]
def toy49():
 import random
 from fractions import Fraction as F
 def Ddirect(a):
  f=F(1)
  i=0
  for m in a:
   for j in range(m):f*=F(2*j+1,17+2*i);i+=1
  return f
 def bf(r,s):return Ddirect(plus49(r,s))/(Ddirect(r)*Ddirect(s))
 rng=random.Random(11849);memo={0:1,'_':0}
 for i in range(220):
  a,b,c,d=[[rng.randrange(i%5+1)for _ in range(17)]for _ in range(4)]
  p=bf(a,b);q=bf(plus49(a,c),plus49(b,d))/p
  assert F(*odds49(a,b,memo))==p
  assert F(2)**delta49(a,b,c,d,memo)<=q<F(2)**(delta49(a,b,c,d,memo)+1)
 for k in range(101):
  n=13<<k
  assert fl49(n-1,13)==k-1 and fl49(n,13)==k and fl49(n+1,13)==k
  assert fl49(13,n-1)==-k and fl49(13,n)==-k and fl49(13,n+1)==-k-1
 for m in (512,1030,4121,1024):
  assert Dodd(m,memo)==math.prod(range(1,2*m,2))
 assert list(make_run(['sy','ch','?','sh','ee','!'],'g.w','G',0))==[['s','y','@0','ch'],['sh','@0','e','e']]
 assert list(make_run(['sy','ch','?','sh','ee','!'],'g.w','P',1))[1]==['sh','@'+str(int(h5('C49|g.w4'),16)%5),'ee']
 h,u,g=census([(0,['z','x','a','b']),(1,['p']),(2,['u','v'])])
 assert h==Counter('xa')and u==Counter('zaxb')and g['x'][0]['z']==1 and g['a'][1]['b']==1
 assert qualifies49(0,5)and not qualifies49(-1,8)and not qualifies49(2,2)
 assert judge49([10,16,8,50,80,40])and not judge49([10,17,8,50,80,40])and not judge49([0,16,0,0,80,0])
 x=[90]+[0]*16;y=[0,90]+[0]*15
 A=[[x,x],[x,x],[y,y]];B=[[x,x],[y,y],[x,x]]
 r=get49(A)
 assert r[0][2] and not r[1][2]
 F0,Y0,o0=score49(A,B,['a','rh'],r,'C')
 F1,Y1,o1=score49(A,A,['@1','z'],r,'Y')
 assert Y0==[] and Y1==['@1']and F0[0][5]<0 and o1==[1,1,1,90,90,90]
 return [220,606,fp([r,F0,F1])]

if __name__=='__main__':
 pre,learn,hold=prep49(Path(sys.argv[2]).read_bytes())
 assert fp(pre)=='0838939d5ffd455b4153c70d15eb3fba4b28187467272956312f90289d78251d'
 a=[pre,toy49()]
 assert fp(a)=='b0803d505cf85c9fc09cfe16da53f253e1e0cd4a0f23c0e7c55f1892be66e972'
 sig,rows=fk49(learn)
 assert fp(sig)=='99fb19b544c31ed0fdd18865ad6920341a1bd7b1241ac303438938a204fef293'
 check,repeated=fk49(learn)
 assert check==sig and repeated==rows
 final=final49(learn,hold,repeated)
 assert fp(final)=='57ab3c68ff831044f4179992c377c365e1e173f6385647a9e6846106b6e21a7b'
 print(stable(a)+stable(sig)+stable(final),end='')
