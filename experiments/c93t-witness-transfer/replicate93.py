"""C93-T: leave-one-witness-out transfer of a growth substitution in BDD I.
Run from an isolated interpreter with one argument: directory of three BDD XML files.
Only aggregate counts and digests go to stdout. No external retrieval.
"""
from urllib.parse import unquote
import re,hashlib,json,sys,itertools,unicodedata as ud
from collections import defaultdict,Counter
from pathlib import Path
import xml.etree.ElementTree as et
ids=[["B","bamberg-sb-c-6-01-v1.xml","https://gitlab.rlp.net/api/v4/projects/38735/repository/files/tei%2Fmss%2Fbamberg-sb-c-6%2Fbamberg-sb-c-6-01-v1.xml/raw?ref=8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8","0ad9b8b7a1145a24b96ee95b841d5e1a5ea558a7c7e092c210406886bebae120"],["F","frankfurt-ub-b-50-01-v1.xml","https://gitlab.rlp.net/api/v4/projects/38735/repository/files/tei%2Fmss%2Ffrankfurt-ub-b-50%2Ffrankfurt-ub-b-50-01-v1.xml/raw?ref=8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8","65e2cac7c277f828f6c16fa53b0bdd4709d5d5ca7412a2a8f7389dc81c35ff8e"],["Va","vatican-bav-pal-lat-585-01-v1.xml","https://gitlab.rlp.net/api/v4/projects/38735/repository/files/tei%2Fmss%2Fvatican-bav-pal-lat-585%2Fvatican-bav-pal-lat-585-01-v1.xml/raw?ref=8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8","3182752dcd2b02e397336793e56b484c18aa0a2cf5e7294bbcb37dca933fd143"]]
def h(x):return hashlib.sha256(x).hexdigest()
def fetch71(url):
 [nm]=[nm for w,nm,u,d in ids if u==url]
 return (Path(sys.argv[1])/nm).read_bytes()
def read71():
 out={}
 for w,name,url,d in ids:
  raw=fetch71(url)
  assert h(raw)==d
  t=et.fromstring(raw)
  for x in t.iter():x.tag=x.tag.split('}')[-1]
  out[w]=t.find('.//body')
 return out

def dump(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n'
def fp(x):return h(dump(x).encode('ascii'))
def anchors(books):
 allids={}
 refs={}
 for w,book in books.items():
  sel={};ptr={}
  for d in book.iter('div'):
   if d.get('type')!='chapter':continue
   k=d.get('{http://www.w3.org/XML/1998/namespace}id')
   assert k and k not in sel
   sel[k]=d
   ptr[k]={unquote(s.rsplit('#',1)[1])if '#'in s else s for s in d.get('corresp','').split()}
  allids[w]=sel;refs[w]=ptr
 def matches(x,y,id):return refs[x][id]&allids[y].keys()
 tuples=[]
 for bid in allids['B']:
  f=matches('B','F',bid);v=matches('B','Va',bid)
  if len(f)!=1 or len(v)!=1:continue
  t=(bid,next(iter(f)),next(iter(v)))
  names=dict(zip(('B','F','Va'),t))
  if all(matches(x,y,names[x])=={names[y]}for x in names for y in names if x!=y):tuples.append(t)
 return allids,tuples
def normal(s):
 return ud.normalize('NFD',s.lower())
def letter(c):
 v=ud.category(c)
 return v.startswith(('L','M')) or v=='Co'

barrier=(None,None,0)
split=('','',0)
def inside(t):
 if t.tag=='g' and not len(t) and not t.text:return '\x00'
 if t.tag in ('lb','cb','pb'):return ''if t.get('break')=='no' else ' '
 return (t.text or '')+''.join(inside(u)+(u.tail or '')for u in t)
def choice(t):
 if sorted(u.tag for u in t)!=['abbr','expan']:return barrier
 if any(u.get('cert','').lower()not in ('','high','certain','1','1.0')for u in t.iter()):return barrier
 if any(z.tag not in ('g','hi','seg','lb','cb','pb')for u in t for v in u for z in v.iter()):return barrier
 a,e=(normal(inside(t.find(z)).strip())for z in ('abbr','expan'))
 if not a or not e or not all(map(letter,a+e)):return barrier
 return a,e,1

def markers(txt):
 for c in normal(txt or ''):
  yield (c,c,0)if letter(c)else split
def events(t):
 yield from markers(t.text)
 for u in t:
  if u.tag=='choice':yield choice(u)
  elif u.tag=='g' and not u.text and not len(u):yield barrier
  elif u.tag in ('g','hi','seg','sic','orig','abbr'):yield from events(u)
  elif u.tag in ('lb','cb','pb'):
   if u.get('break')!='no':yield split
  elif u.tag in ('pc','num','fw','label','head'):yield split
  elif u.tag not in ('anchor','handShift'):yield barrier
  yield from markers(u.tail)
def slots(p):
 assert all(z is p for z in p.iter('p'))
 group=[];out=[]
 for evt in itertools.chain(events(p),[split]):
  if evt!=split:group.append(evt);continue
  if group:
   if barrier in group:out.append(None)
   else:
    a,e,c=zip(*group);out.append([''.join(a),''.join(e),sum(c)])
   group=[]
 return out
def remove_gold(data):
 return [[[q and q[0]for q in par]for par in sect] for sect in data]
def flat71(data):return [q for sect in data for par in sect for q in par]
def census(xs,T=None):
 ok=[x for x in flat71(xs)if x]
 unq={x[0]for x in ok}
 h=None if T is None else [x for x in ok if x[0] not in T]
 return [len(xs),sum(map(len,xs)),len(flat71(xs)),len(ok),len(unq),sum(len(a)for a,e,c in ok),sum(len(e)for a,e,c in ok),sum(c>0 for a,e,c in ok),sum(a!=e for a,e,c in ok),
  None if h is None else len(h),None if h is None else sum(a!=e for a,e,c in h),fp(remove_gold(xs)),fp(xs)]
def extract71():
 doc,trip=anchors(read71())
 assert list(map(len,doc.values()))==[234,237,234]
 assert len(trip)==233 and fp(sorted(trip))=='9c622ec000d7dab7fcfa27e1aaaddb642b28cdf61034b4e41b57ca73b7587d3f'
 out={'anchors':fp(trip)}
 corp={}
 for j,w in enumerate(('B','F','Va')):
  frames=[[slots(p) for p in doc[w][r[j]].iter('p')]for r in trip]
  t,y=frames[::2],frames[1::2]
  corp[w]=(t,y)
  out[w+'T']=census(t)
  out[w+'Y']=census(y,{v[0]for v in flat71(t)if v})
 return out,corp

def toys71():
 unit=lambda t:slots(et.fromstring('<p>'+t+'</p>'))
 assert unit('Ab<hi>C</hi>d<lb break="no"/>E<lb/>f')==[['abcde','abcde',0],['f','f',0]]
 assert unit('A<choice><expan>DE</expan><abbr><g>x</g></abbr></choice>b')==[['axb','adeb',1]]
 assert unit('n<choice><abbr> o </abbr><expan>j<lb break="no"/>k</expan></choice>P')==[['nop','njkp',1]]
 assert unit('m<note/>n  u<g/>b <supplied>op</supplied> k<anchor/>q')==[None,None,None,['kq','kq',0]]
 assert unit('a<choice><abbr> </abbr><expan>b</expan></choice>u')==[None]
 assert unit('a<choice><abbr>x<choice/></abbr><expan>w</expan></choice>')==[None]
 assert unit('É,\ue057<pc>z</pc>d')==[['e\u0301','e\u0301',0],['\ue057','\ue057',0],['d','d',0]]
 assert unit('abc<!--g-->d<lb break="no"/><g>\u0301</g>')==[['abcd\u0301','abcd\u0301',0]]
 r={x:et.fromstring('<body><div type="chapter" xml:id="'+x+'" corresp="#B #F #Va"/></body>')for x in ('B','F','Va')}
 assert anchors(r)[1]==[('B','F','Va')]
 r['F'][0].set('corresp','Va')
 assert not anchors(r)[1]
 return [10,ud.unidata_version]


from fractions import Fraction
def index71(corpus):
 split={};pre={}
 for w,(t,y)in corpus.items():
  V={a for c in remove_gold(t)for p in c for a in p if a}
  idx=[(i,a)for i,c in enumerate(remove_gold(y))for p in c for a in p if a and a not in V]
  assert len(y)==116
  pre[w]=[len(V),fp(sorted(V)),len(idx),len({a for i,a in idx}),fp(idx)]
  split[w]=V,idx
 return pre,split

def discover(V):
 windows=defaultdict(set);occ=Counter();match=defaultdict(list)
 for word in V:
  pieces=set()
  for i in range(len(word)):
   for n in range(1,min(4,len(word)-i)+1):
    a,x,b=word[:i],word[i:i+n],word[i+n:]
    pieces.add(x)
    if len(a)+len(b)>=3:windows[a,b].add(x)
  occ.update(pieces)
 for (a,b),values in windows.items():
  for x in values:
   if len(x)>1:continue
   for y in values:
    if x not in y:match[x,y].append((a,b))
 cand=[]
 for (x,y),rows in sorted(match.items()):
  m=len(rows);h=occ[x];k=occ[y]
  l=len({a[-1:] for a,b in rows});r=len({b[:1] for a,b in rows})
  good=(m>=4 and l>=2 and r>=2 and k>=2*h and m*20>=h)
  cand.append([x,y,m,h,k,l,r,int(good)])
 return cand

def pick71(cand):
 options=defaultdict(list)
 for x,y,m,h,k,l,r,ok in cand:
  if ok:options[x].append((Fraction(m*m,k),y))
 key={}
 for x,arr in sorted(options.items()):
  scores=sorted(arr,reverse=True)
  if len(scores)<2 or scores[0][0]!=scores[1][0]:key[x]=scores[0][1]
 return key

def run71(key,idx):
 ys=list(key.values());rot=dict(zip(key,ys[1:]+ys[:1]))
 def versions(a):
  full=''.join(key.get(c,c)for c in a)
  if sum(c in key for c in a)==1:
   return [full,full,''.join(rot.get(c,c)for c in a)]
  return [a,full,a]
 return [versions(a)for i,a in idx]

def train71(split):
 fit={};pred={}
 for w,(V,idx)in split.items():
  cand=discover(V);key=pick71(cand);p=run71(key,idx)
  pred[w]=p
  fit[w]=[len(cand),fp(cand),sum(q[-1]for q in cand),len(key),fp(sorted(key.items())),fp(p)]
 return fit,pred

def stats71(col,n=116):
 N=len(col)
 s=[[int(a!=e),int(a!=p),int(p==e)]for i,a,e,p in col]
 changes={};chap=[0]*n
 for i,a,e,p in col:
  if a not in changes:changes[a]=(p,set())
  assert changes[a][0]==p
  changes[a][1].add(e)
  chap[i]+=(e==p)-(e==a)
 def triple(t):
  c=w=h=0
  for x,y,z in t:
   c+=y*z;w+=y*(1-z);h+=y*(1-x)
  return [c,w,h]
 c,w,h=triple(s);j=c-h;assert j==sum(chap)
 single=[[int(e!=a),int(a!=p),int(e==p)]for a,(p,es)in changes.items()if len(es)==1 for e in es]
 pos=sum(x>0 for x in chap);neg=sum(x<0 for x in chap)
 den=1<<(pos+neg)
 up=sum(math.comb(pos+neg,x)for x in range(pos,pos+neg+1))
 return [fp(s),N,sum(x[0]for x in s),c,w,h,j,j-max(chap),pos,n-pos-neg,neg,up,den,len(single),len(changes)-len(single),*triple(single)]

def gate71(row,n,ref):
 _,N,X,C,W,H,J,g,p,z,t,a,b,un,mul,c,w,h=row
 return n>=2 and C>=30 and C>=W and 20*C>=X and g>0 and p+t>=12 and a*200<=b and J>ref and c>=10 and c>=w

def test71out(corpus,split,fit,pred):
 scored={}
 for w,(t,y)in corpus.items():
  V,idx=split[w]
  actual=[(i,x[0],x[1])for i,c in enumerate(y)for para in c for x in para if x and x[0]not in V]
  assert [(i,a)for i,a,e in actual]==idx
  arr=[stats71([(i,a,e,p[j])for (i,a,e),p in zip(actual,pred[w],strict=True)])for j in range(3)]
  scored[w]=[arr,*[gate71(arr[j],fit[w][3],arr[2][6])for j in [0,1]]]
 return scored
import math,random

def brute71(V):
 rows=defaultdict(set)
 for v,u in itertools.product(V,repeat=2):
  z=len(u)-len(v)+1
  if len(v)<4 or not 1<=z<=4:continue
  for i,x in enumerate(v):
   y=u[i:i+z]
   if x not in y and u==v[:i]+y+v[i+1:]:rows[x,y].add((v[:i],v[i+1:]))
 ans=[]
 for (x,y),pairs in sorted(rows.items()):
  a,b=zip(*pairs)
  h,k=[sum(t in word for word in V)for t in (x,y)]
  m=len(pairs);L=len({v[-1:]for v in a});R=len({v[:1]for v in b})
  ans.append([x,y,m,h,k,L,R,int(min(L,R)>=2 and k>=h+h and m>=max(4,(h+19)//20))])
 return ans

def toys71b():
 rng=random.Random(710024)
 voc=[{'abxc','wizx','axbd','fxda','abmnoc','wizmno','amnobd','fmnoda','qmno','zmno','fmno','imno','mmno'}]
 for _ in range(80):
  voc.append({''.join(rng.choices('abxy',k=rng.randrange(1,9)))for _ in range(34)})
 for v in voc:assert discover(v)==brute71(v)
 assert pick71(discover(voc[0])).get('x')=='mno'
 a=['b','x',5,6,20,2,2,1];b=['b','y',10,6,80,2,2,1]
 assert pick71([a,b])=={}
 assert pick71([a])=={'b':'x'}
 table={'q':'y','y':'ab'}
 assert run71(table,[(0,x)for x in ('tq','xya','qzq','uqy','tt')])==[
  ['ty','ty','tab'],['xaba','xaba','xya'],['qzq','yzy','qzq'],['uqy','uyab','uqy'],['tt','tt','tt']]
 assert run71({},[(3,'abc')])==[['abc']*3]
 for _ in range(75):
  seq=[(rng.randrange(7),rng.choice('abcde'),rng.choice('abcde'),None)for _ in range(16)]
  lut={a:rng.choice('abcde')for a in 'abcde'}
  seq=[(i,a,e,lut[a])for i,a,e,p in seq]
  row=stats71(seq,n=8)
  def sums(seq):
   return [sum(a!=p and p==e for _,a,e,p in seq),sum(p!=a and p!=e for _,a,e,p in seq),sum(p!=a and a==e for _,a,e,p in seq)]
  def net(seq):return sum(int(p==e)-int(a==e)for _,a,e,p in seq)
  assert sums(seq)==row[3:6]and net(seq)==row[6]
  assert min(net([x for x in seq if x[0]!=h])for h in range(8))==row[7]
  allvals=[net([x for x in seq if x[0]==h])for h in range(8)]
  p,z,n=(sum(((u>0)-(u<0))==x for u in allvals)for x in [1,0,-1])
  assert [p,z,n]==row[8:11]
  assert sum(sum(d)>=p for d in itertools.product((0,1),repeat=p+n))==row[11]
  assert row[12]==2**(p+n)
  singleton={}
  for _,a,e,r in seq:
   if all(a!=b or e==f for _,b,f,v in seq):singleton[a]=(0,a,e,r)
  assert row[13:]==[len(singleton),len({x[1]for x in seq})-len(singleton),*sums(list(singleton.values()))]
 return [len(voc),sum(len(v) **2 for v in voc),75,5]


def rule71(a,s):
 u=[(j,t)for j,t in enumerate(a)if t in s]
 if len(u)!=1:return
 j,x=u[0]
 return (x,a[:j],a[j+1:])
def middle71(rule,e):
 x,u,v=rule
 if not e.startswith(u) or not e.endswith(v) or len(e)<len(u)+len(v) or e==u+x+v:return
 return e[len(u):len(e)-len(v)]
def strict71(rule,e):
 y=middle71(rule,e)
 if not y or len(y)>4 or rule[0]in y:return
 return y

def frames76(V):
 F=defaultdict(set)
 for w in V:
  for i in range(len(w)):
   for j in range(i+1,min(len(w),i+4)+1):
    if len(w)-j+i>=3:F[w[i:j]].add((w[:i],w[j:]))
 return F

def data76(V):
 F=frames76(V)
 N=len(set().union(*F.values()))
 z=discover(V);key=pick71(z)
 cuts=[q for q in z if q[0]in key]
 vals=[[x,y,len(F[x]),len(F[y]),len(F[x]&F[y])]for x,y,*_ in cuts]
 assert all(q[2]==r[4]and q[:2]==r[:2]for q,r in zip(cuts,vals,strict=True))
 shape=fp([[x,sorted(U)]for x,U in sorted(F.items())])
 return [len(V),N,len(F),shape,len(key),len(vals),fp(vals)],(N,key,cuts,vals)

def pre76(split):
 inputs={};info={}
 for label,(V,idx) in split.items():inputs[label],info[label]=data76(V)
 return inputs,info

def comb76(n,k):return 0 if k>n or k<0 else math.comb(n,k)

# Count the complement. Choose the smaller set given the larger.
def upper76(N,a,b,m):
 a,b=sorted((a,b))
 N0=math.comb(N,a)
 if not m:return Fraction(1)
 if m>min(a,b):return Fraction(0)
 i=max(a+b-N,0)
 rest=0;weight=math.comb(b,i)*math.comb(N-b,a-i)
 while i<m:
  rest+=weight
  p=weight*(b-i)*(a-i);d=(i+1)*(N-b-a+i+1)
  weight,r=divmod(p,d)
  assert r==0
  i+=1
 return Fraction(N0-rest,N0)

def top76(scores):
 n=0;winner=None
 for y,q in scores:
  if winner is None or q>best:winner=y;best=q;n=1
  elif q==best:n+=1;winner=min(winner,y)
 return winner,n>1

def learn76(info,idx):
 N,key,cuts,vals=info
 evidence=[];by=defaultdict(list)
 for row,z in zip(cuts,vals,strict=True):
  x,y,m,h,k,l,r,g=row
  t,u,a,b,m1=z
  assert (x,y,m)==(t,u,m1)
  p=upper76(N,a,b,m)
  assert 0<p<=1
  evidence.append([x,y,str(p.numerator),str(p.denominator)])
  by[x].append((y,[b,m,Fraction(m*m,b),Fraction(m*m,k),-p]))
 tables=[];lut={};ties=[0]*5
 for x,s in sorted(key.items()):
  out=[s]
  for j in range(5):
   z,b=top76([(y,qs[j])for y,qs in by[x]])
   ties[j]+=b
   out.append(z)
  lut[x]=out;tables.append([x,*out])
 pred=[]
 for i,a in idx:
  active=[t for t in a if t in key]
  pred.append([a.replace(active[0],t)for t in lut[active[0]]]if len(active)==1 else[a]*6)
 return [fp(evidence),fp(tables),fp(pred),ties],pred

def fit76(per,split):
 fit={};pred={}
 for w,(V,idx) in split.items():fit[w],pred[w]=learn76(per[w],idx)
 return fit,pred

def why76(columns,lookup):
 a=[0]*6
 for x,y in columns:
  if (x,y)not in lookup:continue
  _,_,m,h,k,l,r,g=lookup[x,y]
  row=[1,int(m<4),int(l<2),int(r<2),int(k<2*h),int(20*m<h)]
  assert int(not sum(row[1:]))==g
  a=[a0+v for a0,v in zip(a,row)]
 return a

def flags76(rows):
 def check(row):
  _,N,X,C,W,H,J,g,p,z,t,a,b,un,mul,c,w,h=row
  return C>=30 and C>=W and 20*C>=X and J>rows[0][6] and g>0 and p+t>=12 and a*200<=b and c>=10 and c>=w
 base=list(map(check,rows[1:]))
 return base,base[-1]and rows[-1][6]>rows[1][6]

def held76(corpus,split,info,pred,old):
 out={}
 for w,(t,y) in corpus.items():
  V,idx=split[w];N,key,cuts,vals=info[w]
  lut={(x,y):r for r in cuts for x,y in [r[:2]]}
  truth=[(i,c[0],c[1])for i,a in enumerate(y)for p in a for c in p if c and c[0]not in V]
  assert [(i,a)for i,a,e in truth]==idx
  cols=[]
  for i,a,e in truth:
   r=rule71(a,key)
   if r:
    u=strict71(r,e)
    if u:cols.append((r[0],u))
  counts=why76(cols,lut)
  rows=[stats71([(i,a,e,z[j])for(i,a,e),z in zip(truth,pred[w],strict=True)])for j in range(6)]
  assert rows[0]==old[w][0][0]
  out[w]=[rows,counts,*flags76(rows)]
 return out

def toys76():
 tests=0;rng=random.Random(76131)
 for N in range(1,10):
  for a,b in itertools.product(range(N+1),repeat=2):
   freq=Counter(sum(i<a for i in p)for p in itertools.combinations(range(N),b))
   for m in range(min(a,b)+2):
    p=Fraction(sum(z for r,z in freq.items()if r>=m),sum(freq.values()))
    assert p==upper76(N,a,b,m)
    tests+=1
 for j in range(48):
  V={''.join(rng.choices('aqxy',k=rng.randrange(1,9)))for z in range(27)}
  V.update(['xaa','xaaa','yaaa','xxaaa','xqaa','xqaaa','a','xyab'])
  F=frames76(V)
  vals={w[i:j]for w in V for i in range(len(w))for j in range(i+1,min(i+4,len(w))+1)}
  brute=defaultdict(set)
  for f in V:
   for t in vals:
    if len(f)-len(t)<3:continue
    for l in range(len(f)+1):
     if f.startswith(t,l):brute[t].add((f[:l],f[l+len(t):]))
  assert F==brute
  assert data76(V)[0][1]==len(set().union(*brute.values()))
 assert top76([('a',7),('b',3),('c',8)])==('c',False)
 assert top76([('ag',7),('b',3),('a',7)])==('a',True)
 assert top76([('ab',2),('a',1),('b',2)])==('ab',True)
 ex=[['x','yz',2,10,2,1,1,0],['x','a',6,121,250,3,7,0],['x','b',4,13,26,2,2,1]]
 assert why76([('x','yz'),('x','yz'),('x','aa'),('x','a'),('x','b')],{tuple(q[:2]):q for q in ex})==[4,2,2,2,2,1]
 return [tests,48,3]


def dec88(n):
 if n.bit_length()<=3000:return str(n)
 hi,lo=divmod(n,10**900)
 return dec88(hi)+str(lo).zfill(900)

def prep88(split,expose):
 targets={};ready={}
 for t,(V,idx)in split.items():
  F=frames76(V)
  N=len(set().union(*F.values()))
  rows=[]
  for x,y,m,*_ in discover(V):
   assert len(x)==1 and 1<=len(y)<=4 and x not in y and m==len(F[x]&F[y])>=1
   rows.append([x,y,len(F[x]),len(F[y]),m])
  ready[t]=N,rows
  targets[t]=[fp(expose[t]),N,len(rows),sum(len(z[1])>1 for z in rows),fp(rows)]
 return targets,ready

def keys88(N,rows):
 by=defaultdict(list);ranked=[]
 for x,y,a,b,m in rows:
  p=upper76(N,a,b,m)
  assert 0<p<=1
  ranked.append([x,y,dec88(p.numerator),dec88(p.denominator)])
  by[x].append((p,y,a,b,m))
 result=[{}for _ in range(4)]
 for x,options in sorted(by.items()):
  wider=[v for v in options if len(v[1])>=2]
  if not wider:continue
  common=min(wider,key=lambda t:(-t[3],t[1]))[1]
  for j,pool in [(0,options),(2,wider)]:
   top=sorted(pool)
   p,y,a,b,m=top[0]
   if len(top)>1 and p==top[1][0]:continue
   if len(y)>1 and m>=3 and 10*m>=a and N*m>=4*a*b:
    result[j][x]=y
    result[j+1][x]=common
 return ranked,result

def emit88(rule,x):
 hits=[(i,c)for i,c in enumerate(x)if c in rule]
 if len(hits)!=1:return x
 j,c=hits[0]
 return x[:j]+rule[c]+x[j+1:]

def learn88(split,ready):
 stats={};allpred={}
 for t,(V,idx)in split.items():
  ranked,keys=keys88(*ready[t])
  pred=[[emit88(tbl,u)for tbl in keys]for _,u in idx]
  stats[t]=[fp(ranked),len(keys[0]),len(keys[2]),[fp(sorted(r.items()))for r in keys],fp(pred)]
  allpred[t]=pred
 return stats,allpred

def single88(A,E):
 if not 1<=len(E)-len(A)<=3:return
 j=0
 while j<len(A)and A[j]==E[j]:j+=1
 if j==len(A):return
 v=E[j:j+len(E)-len(A)+1]
 if A[j]not in v and A[j+1:]==E[j+len(v):]:
  return A[j],v

def ceiling88(c):
 ctr=Counter()
 for (x,y),v in c.items():ctr[x]=max(ctr[x],v)
 return [sum(c.values()),len(ctr),sum(ctr.values())]

def yes88(stats,n,ref,Z):
 _,N,X,C,W,H,J,g,p,z,t,a,b,un,mul,c,w,h=stats
 assert C<=Z<=X
 return n>=2 and C>=30 and C>=W and 20*C>=Z and g>0 and p+t>=12 and a*200<=b and J>ref and c>=10 and c>=w

def assess88(corpus,split,ready,fit,pred):
 out={}
 for t,(_,y)in corpus.items():
  V,idx=split[t]
  true=[(j,u[0],u[1])for j,c in enumerate(y)for para in c for u in para if u and u[0]not in V]
  assert [(j,a)for j,a,e in true]==idx
  m={(x,r):n for x,r,_,_,n in ready[t][1]}
  z=sum(len(a)<len(e)for j,a,e in true)
  matches=Counter(r for j,a,e in true if (r:=single88(a,e))is not None)
  upper=[ceiling88({pair:v for pair,v in matches.items()if m.get(pair,0)>=lim})for lim in (0,1,3)]
  assert all(z>=p>=a>=b for p,a,b in zip(*upper))
  rows=[]
  for i in range(4):
   c=[(j,a,e,s[i])for (j,a,e),s in zip(true,pred[t],strict=True)]
   assert all(a==p or len(p)>len(a)for j,a,e,p in c)
   results=stats71(c)
   assert results[3]<=upper[2 if i%2==0 else 1][2]
   rows.append(results)
  flags=[yes88(rows[j],fit[t][1+j//2],rows[j+1][6],z)for j in (0,2)]
  out[t]=[rows,z,*upper,*flags]
 return out

def toys88():
 rows=[['a','b',5,5,5],['a','cd',5,9,4],['a','ce',5,11,1],
       ['e','fg',5,5,5],['e','hj',5,5,5],['j','fg',9,11,6]]
 _,keys=keys88(100,rows)
 assert keys==[{'j':'fg'},{'j':'fg'},{'a':'cd','j':'fg'},{'a':'ce','j':'fg'}]
 assert [emit88(keys[2],u)for u in ['a','ja','xaa','xaj','ay','j','yj','x']]==['cd','ja','xaa','xaj','cdy','fg','yfg','x']
 for n in (0,1,10**400+7,10**3500+12):assert dec88(n)==str(n)
 test=0;freq=Counter()
 parts=lambda t:[''.join(w)for n in range(1,t+1)for w in itertools.product('abc',repeat=n)]
 for u,v in itertools.product(parts(3),parts(5)):
  row=single88(u,v)
  allhits=[]
  for j,x in enumerate(u):
   for t in range(2,5):
    y=v[j:j+t]
    if len(y)==t and x not in y and u[:j]+y+u[j+1:]==v:
     allhits.append((x,y))
  assert allhits==([]if row is None else [row])
  if row:freq[row]+=1
  test+=1
 smaller=Counter({('a','bc'):2,('a','xyz'):3,('b','er'):5,('b','rty'):4,('c','ae'):1})
 choices=[[x for x in smaller if x[0]==t]for t in 'abc']
 assert ceiling88(smaller)==[15,3,max(sum(smaller[z]for z in pick)for pick in itertools.product(*choices))]
 stats=stats71([(i,'a','bc','bc')for i in range(15)]+[(15,'d','d','er'),(16,'jk','jkl','jko')])
 assert stats[1:13]==[17,16,15,2,1,14,13,15,100,1,17,65536]
 return [toys71(),toys71b(),toys76(),test,ceiling88(freq)]

def enter88(corpus):
 pre,split=index71(corpus)
 previous,pp=train71(split)
 assert fp(previous)=='35997ee5ccb6c1aa273c2c1007b11149424469002776679a01e89d097be16f4c'
 prev,info=pre76(split)
 assert fp(prev)=='aa6580c33361dd1e08b4bdcd6b5b717abcca023c0a59e0d306a7336e8439a38b'
 receipt,ready=prep88(split,pre)
 return receipt,(split,previous,pp,info,ready)
def predict88(data):
 split,previous,pp,info,ready=data
 legacy,preds=fit76(info,split)
 assert fp(legacy)=='9a2cc329087cb6ee8d13400756f19ee737e01876eb7287b210efc25cbd536d9c'
 stats,pred=learn88(split,ready)
 return stats,pred,preds

def views89(data):
 rec={};src={}
 for label,(t,y)in data.items():
  for v in (0,1):
   k=label+'AE'[v]
   T={q[v]for q in flat71(t)if q}
   yy=[(i,q[v])for i,c in enumerate(y)for p in c for q in p if q]
   U={s for i,s in yy}
   V=U-T
   lines=[(i,s)for i,s in yy if s not in T]
   rec[k]=[len(T),len(U),len(V),len(lines),fp([sorted(T),sorted(U),sorted(V)]),fp(lines)]
   src[k]=(T,U,V,lines)
 return rec,src

def common89(u,v):
 return {x:y for x,y in u.items()if v.get(x)==y}
def model89(V):
 f=frames76(V)
 total=len(set().union(*f.values()))
 rows=[[x,y,len(f[x]),len(f[y]),m]for x,y,m,*_ in discover(V)]
 return keys88(total,rows)[1][0]
def train89(src,fit88):
 rows={};payload={}
 for label,(T,U,V,lines)in src.items():
  t,u,v=map(model89,(T,U,V))
  if label[-1]=='A':assert fp(sorted(t.items()))==fit88[label[:-1]][3][0]
  s=common89(t,u);nn=common89(t,v)
  raw=t,u,v,s,nn
  methods=[t,s,nn]
  pred=[[emit88(dic,a)for dic in methods]for _,a in lines]
  rows[label]=[list(map(len,raw)),[fp(sorted(x.items()))for x in raw],fp(pred),
               len(set(s.values())),len(set(nn.values()))]
  payload[label]=methods,pred
 return rows,payload

def gates89(r,ctrl,dic,z):
 _,na,xa,c,w,h,j,g,pos,_,neg,num,den,_,_,a,b,_=r
 _,ne,xe,ce,we,he,*_=ctrl
 assert xe==ce==0 and we==he and c<=z<=xa
 diverse=len(dic)>=2 and len(set(dic.values()))>=2
 I=diverse and c>=30 and c>=w and 20*c>=z>0 and g>0 and pos+neg>=12 and 200*num<=den and a>=10 and a>=b
 II=na>0 and ne>0 and diverse and c+w>=30 and (c+w)*ne>2*we*na
 return [I,II]

def score89(corpus,src,payload):
 rec={}
 for label,(_,y)in corpus.items():
  a=label+'A';e=label+'E'
  t,_,_,ix=src[a];ixE=src[e][3]
  truth=[(i,q[0],q[1])for i,chap in enumerate(y)for para in chap for q in para if q and q[0]not in t]
  assert [(j,w)for j,w,z in truth]==ix
  z=sum(len(y)>len(w)for j,w,y in truth)
  methods,pa=payload[a];pe=payload[e][1]
  sub=[]
  for k,dic in enumerate(methods):
   ar=stats71([(j,w,y,p[k])for (j,w,y),p in zip(truth,pa,strict=True)])
   er=stats71([(j,w,w,p[k])for (j,w),p in zip(ixE,pe,strict=True)])
   sub.append([ar,z,er,*gates89(ar,er,dic,z)])
  rec[label]=sub
 return rec

def toys89():
 t={'a':'xy','b':'xyz','g':'xy'}
 u={'a':'xy','b':'xy','g':'ab'}
 q=common89(t,u)
 assert q=={'a':'xy'} and emit88(t,'ab')=='ab' and emit88(q,'ab')=='xyb'
 assert emit88(q,'aa')=='aa'
 z=stats71([(0,'ab','xyb','ab'),(1,'ef','ef','ef')])
 assert z[2:7]==[1,0,0,0,0]
 a={'B':([[[('a','xx'),('a','xy')]]],[[[('a','xx'),('b','xy'),('c','xx'),('c','yy'),None]]])}
 p,src=views89(a)
 assert p['BA'][:4]==[1,3,2,3] and p['BE'][:4]==[2,3,1,1]
 assert not model89({'a','aa','b'})
 assert model89({'xxx'+c for c in 'jk'})=={}
 assert not keys88(30,[['m','xx',3,3,3],['m','xy',3,3,3]])[1][0]
 ar=stats71([(i,str(i)+'a',str(i)+'xy',str(i)+'xy')for i in range(30)]+[(i,str(i)+'b',str(i)+'xyz',str(i)+'xyz')for i in range(30)])
 neg=lambda k:stats71([(i,str(i),str(i),str(i)+'r'*(i<k))for i in range(40)])
 assert gates89(ar,neg(20),t,60)==[True,False]
 assert gates89(ar,neg(19),t,60)==[True,True]
 assert gates89(ar,neg(19),{'a':'xy','g':'xy'},60)==[False,False]
 zero=stats71([(i,'ac','ac','xyc')for i in range(60)])
 assert gates89(zero,neg(19),t,0)==[False,True]
 return [toys88(),fp(p),fp(ar),fp(neg(20))]


WITS=('B','F','Va')
def unseen93(src,wc):
 union=set().union(*(src[w+wc[-1]][0]for w in WITS))
 ix=[(i,t)for i,t in src[wc][-1]if t not in union]
 return union,ix
def pre93(src):
 result={};tasks={}
 for wc in src:
  U,ix=unseen93(src,wc)
  result[wc]=[len(U),len({t for i,t in ix}),len(ix),len({i for i,t in ix}),fp(sorted(U)),fp(ix)]
  tasks[wc]=U,ix
 return result,tasks
def source93(T):
 f=frames76(T)
 n=len(set().union(*f.values()))
 rows=[[x,y,len(f[x]),len(f[y]),m]for x,y,m,*_ in discover(T)]
 rule=keys88(n,rows)[1][0]
 B={(x,y):b for x,y,a,b,m in rows if 2<=len(y)<=4}
 assert all(t in B for t in rule.items())
 return rule,B

def combine93(left,right,own):
 a,d=left;b,e=right
 x=common89(a,b)
 j={k:v for k,v in {**a,**b}.items()if a.get(k,v)==b.get(k,v)}
 vals=Counter(d);vals.update(e)
 f={k:min((w for t,w in vals if k==t),key=lambda w:(-vals[k,w],w))for k in x}
 assert set(f)==set(x) and all(j[t]==w for t,w in x.items())
 return [x,j,a,b,f,own[0]]
def train93(src,tasks):
 docs={wc:source93(s[0])for wc,s in src.items()}
 out={};final={}
 for wc,(U,ix)in tasks.items():
  peers=[docs[e+wc[-1]]for e in WITS if e!=wc[:-1]]
  methods=combine93(*peers,docs[wc]);pred=[];stats=[]
  for d in methods:
   assert all(len(t)==1 and len(v)>=2 and t not in v for t,v in d.items())
   ys=[emit88(d,a)for _,a in ix]
   stats.append([len(d),len(set(d.values())),fp(sorted(d.items())),fp(ys)])
   pred.append(ys)
  assert [a==p for (_,a),p in zip(ix,pred[0])]==[a==p for (_,a),p in zip(ix,pred[4])]
  out[wc]=stats;final[wc]=(methods,pred)
 return out,final

def quality93(ar,er,d,z,ctrl):
 return [*gates89(ar,er,d,z),ar[6]>ctrl[6]]
def held93(corpus,tasks,final):
 out={}
 for w,(_,y)in corpus.items():
  ca=w+'A';ce=w+'E'
  U,ix=tasks[ca];E,xe=tasks[ce]
  docs=[(i,q[0],q[1])for i,chap in enumerate(y)for para in chap for q in para if q]
  raw=[(i,t,o)for i,t,o in docs if t not in U]
  assert [(i,t)for i,t,o in raw]==ix and [(i,o)for i,t,o in docs if o not in E]==xe
  z=sum(len(o)>len(t)for i,t,o in raw)
  def score(data,p):
   return stats71([(i,t,o,y)for (i,t,o),y in zip(data,p,strict=True)])
  A=[score(raw,p)for p in final[ca][1]]
  X=[score([(i,o,o)for i,o in xe],p)for p in final[ce][1]]
  assert A[0][3]+A[0][4]==A[4][3]+A[4][4] and A[0][5]==A[4][5]
  out[w]=[[q,z,r,*quality93(q,r,d,z,A[4])]for q,r,d in zip(A,X,final[ca][0],strict=True)]
 return out
def tests93():
 T={a:({str(i)},None,None,[(j,str(j))for j in range(6)if i!=j])for i,a in enumerate(['BA','FA','VaA'])}
 assert all(unseen93(T,a)[1]==[(j,str(j))for j in (3,4,5)]for a in T)
 l={'a':'xy','b':'zzq','e':'rs','f':'yy'}
 r={'a':'xy','b':'xz','d':'xy','e':'rs'}
 X,J,L,R,F,O=combine93((l,{('a','xy'):4,('a','uv'):5,('e','rs'):3,('b','uv'):100}), (r,{('a','xy'):1,('e','rs'):1,('e','ab'):5}),({},{}))
 assert X=={'a':'xy','e':'rs'}and set(J)==set('adef')
 assert F=={'a':'uv','e':'ab'} and O=={}
 assert emit88(X,'aaz')==emit88(F,'aaz')=='aaz'
 assert emit88(X,'ae')=='ae'and emit88(F,'a')=='uv'
 assert combine93(({},{}),({},{}),({},{}))==[{}]*6
 st=stats71([(i,str(i)+'x',str(i)+'zz',str(i)+'zz')for i in range(30)])
 ne=stats71([(i,str(i),str(i),str(i))for i in range(30)])
 assert quality93(st,ne,X,30,ne)==[True,True,True]
 assert quality93(st,ne,X,30,st)==[True,True,False]
 low=stats71([(i,str(i)+'x',str(i)+'zz',str(i)+'zz')for i in range(29)])
 assert quality93(low,ne,X,29,ne)==[False,False,True]
 return [toys89(),fp(st),fp(ne)]

def main93():
 toy=tests93()
 c,corpus=extract71()
 assert fp(c)=='03be3744b7f678e81cd135c622cb30fb74c537e83807f80725ea171fe034c6b5'
 receipt,old_inputs=enter88(corpus)
 assert fp(receipt)=='366994a1c8ad0360e17efa0a44808ff8e151574c66bc85c8a47adc364be6386a'
 data,src=views89(corpus)
 assert fp(data)=='fa3d3e4076dd43e02317d8a224ab862ef7a58459cda468fbfe06de80a31ae387'
 new,tasks=pre93(src)
 pre=[toy,new]
 print(dump(pre),end='',flush=True)
 assert fp(pre)=='83dcea78b62bc50ca888f4cfe3229f6cb0cca6d2e47dabd0eacb9ba70a290cc2'
 old,prev,old76=predict88(old_inputs)
 assert fp(old)=='2338f4543ec4ae324d442c9b2401e38ab9237ff68429b55357afaf62c06d8a21'
 former,payload=train89(src,old)
 assert fp(former)=='b26eef3869b25a2337ad844af8b8e91e1ce5ac658e50c7f286dc58554eb71929'
 fit,pred=train93(src,tasks)
 for wc,v in fit.items():assert v[-1][2]==former[wc][1][0]
 print(dump(fit),end='',flush=True)
 assert fp(fit)=='0114dc596a661228134cc8bf3c1b0eeac5be760addff018b02132f7882563dc3'
 d2,s2=views89(corpus)
 rec2,t2=pre93(s2)
 assert data==d2 and rec2==new and train93(s2,t2)==(fit,pred)
 split,previous,pp,info,ready=old_inputs
 base=test71out(corpus,split,previous,pp)
 assert fp(base)=='c3617027c964d93fffe0d45c198742a46df7da7f63dc56ca916602fca3d0bff1'
 z76=held76(corpus,split,info,old76,base)
 assert fp(z76)=='d51135c715bf4d14bcded344192d9a9489e289793d8ed3ecd0fb822d6eed1c82'
 oldheld=assess88(corpus,split,ready,old,prev)
 assert fp(oldheld)=='b65fdb6aa497b8558cd31b62d1600764f2b272c4e3a10cb52ee7895de74dbf47'
 assert fp(score89(corpus,s2,payload))=='c460decfc097cc64457c2c8799fb95c5003d9d9e693d34f0d9dd46d55f7dfd54'
 print(dump(held93(corpus,tasks,pred)),end='',flush=True)
main93()
