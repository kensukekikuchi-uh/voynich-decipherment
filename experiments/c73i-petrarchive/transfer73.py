"""C73-I: Petrarchive within-work transfer, no access to external XML resources.
Read the upstream files only after matching the committed blob and the
independently recorded per-file SHA256; retain no original text.
"""
from xml.parsers import expat
from xml.etree import ElementTree as et
from collections import Counter,defaultdict
from pathlib import Path
import sys, re, hashlib, json, math, random, itertools, unicodedata as ud
if not __debug__:raise RuntimeError('Run with assertions enabled')
def h(b):return hashlib.sha256(b).hexdigest()
def dump(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n'
def fp(x):return h(dump(x).encode('ascii'))
def normal(x):return ud.normalize('NFD',x.lower())

def xml73(blob):
 root=et.TreeBuilder()
 def begin(tag,att):
  name=tag.rsplit('}',1)[-1]
  if depth[0]:
   assert 'http://www.w3.org/2001/XInclude}'not in tag
  if name=='body':depth[0]+=1
  root.start(name,dict(att))
 def end(tag):
  name=tag.rsplit('}',1)[-1]
  if name=='body':depth[0]-=1
  root.end(name)
 def put(data):
  depth[1]+=len(data)
  assert depth[1]<2000000
  root.data(data)
 def inert(*args):
  assert depth[0]==0
  return 1
 depth=[0,0];p=expat.ParserCreate(namespace_separator='}')
 p.StartElementHandler=begin;p.EndElementHandler=end;p.CharacterDataHandler=put
 p.ExternalEntityRefHandler=inert
 assert p.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)
 p.Parse(blob,True)
 doc=root.close()
 body,=doc.iter('body')
 return body

def letters73(c,mode):
 if mode=='B':return not c.isspace()
 kind=ud.category(c)
 return kind[0]in 'LM'or kind=='Co'

def walk73(t,mode):
 def tok(s):
  for c in normal(s or ''):yield (c,c,0)if letters73(c,mode)else ()
 yield from tok(t.text)
 for u in t:
  good=(u.tag=='choice' and [j.tag for j in u] in (['orig','reg'],['abbr','expan'])
   and not any(len(z) or (z.tail or '').strip()for z in u)and not(u.text or '').strip()
   and all(z.get('cert','').lower()in ('','high','certain','1','1.0')for z in u.iter()))
  if u.tag=='hi':yield from walk73(u,mode)
  elif good:
   a,b=[normal((z.text or '').strip())for z in u]
   if u[0].tag=='orig'and a:yield from tok(a)
   elif u[0].tag=='abbr'and a and b and all(letters73(c,mode)for c in a+b):yield (a,b,1)
   else:yield None
  else:yield None
  yield from tok(u.tail)

def slots73(t,mode):
 cur=[];out=[]
 for atom in itertools.chain(walk73(t,mode),[()]):
  if atom!=():cur.append(atom);continue
  if cur:
   if None in cur:out.append(None)
   else:
    a,b,c=zip(*cur);out.append([''.join(a),''.join(b),sum(c)])
   cur=[]
 return out

def faces73(path):
 ns=[]
 for n,ch in re.findall(r'c(\d{3})([rv])',path):ns.append(2*int(n)+int(ch=='v'))
 assert len(ns)in [1,2]
 return ['c%03d%s'%(i//2,'rv'[i%2]) for i in range(ns[0],ns[-1]+1)]

def face73(t):
 x=t.get('http://www.w3.org/XML/1998/namespace}id','')
 face=x if re.fullmatch('c[0-9]{3}[rv]',x) else ''
 n=re.fullmatch(r'charta\s+0*(\d+)\s+(recto|verso)',t.get('n',''),flags=re.I)
 via='c%03d%s'%(int(n[1]),n[2][0].lower())if n else ''
 if face and via:assert face==via
 assert face or via
 return face or via,not bool(face)

def inventory73(body,path):
 pbs=[];rows=[];bad=[]
 def go(t):
  if t.tag=='pb':
   face,missing=face73(t)
   pbs.append(face);bad.append(missing)
  elif t.tag=='l':
   if next(t.iter('pb'),None) is None:
    assert pbs;rows.append(t)
  elif t.tag in ('body','ab','div','lg'):
   for u in t:go(u)
 go(body)
 assert faces73(path)==pbs
 return pbs,rows,int(any(bad))

def take73(blob,path):
 pbs,lines,missing=inventory73(xml73(blob),path)
 return {'miss':missing,**{d:[path,pbs,[slots73(t,d)for t in lines]]for d in 'AB'}}

def positions73(raw):
 sets={};pre={}
 for d in 'AB':
  m,p=([f[d]for f in raw[h]]for h in ['M','P'])
  for k,t,y in [('MP',m,p),('PM',p,m),('XY',m[::2]+p[::2],m[1::2]+p[1::2])]:
   v={r[0]for path,pb,c in t for l in c for r in l if r}
   test=[(i,r[0])for i,(path,pb,c) in enumerate(y)for l in c for r in l if r and r[0]not in v]
   pre[d+k]=[receipt73(t),receipt73(y),len(v),fp(sorted(v)),len(test),len({a for i,a in test}),fp(test)]
   sets[d+k]=(v,test,y)
 return pre,sets

def digest73(files,gold=False):
 def pick(x):
  if not x:return
  return x[1:]if gold else x[0]
 return fp([[p,b,[[pick(x)for x in line]for line in seq]]for p,b,seq in files])

def receipt73(files):
 slots=[z for p,b,seq in files for l in seq for z in l]
 ok=[z for z in slots if z]
 return [len(files),sum(len(b)for p,b,seq in files),sum(len(seq)for p,b,seq in files),len(slots),
  len(slots)-len(ok),len(ok),sum(z[-1]>0 for z in ok),sum(z[-1]>1 for z in ok),sum(len(z[0])for z in ok),digest73(files)]

def fit73(sets):
 mask={k:(v,idx)for k,(v,idx,gold)in sets.items()}
 old,pred0=train71(mask)
 _,obj=pre76(mask)
 new,pred=fit76(obj,mask)
 assert all([p[0]for p in pred[k]]==[p[0]for p in pred0[k]]for k in pred)
 return {k:[old[k],new[k]]for k in old},pred

def score73(sets,pred):
 scores={}
 for k,(v,idx,gold) in sets.items():
  vals=[(i,*r)for i,(path,pb,ls)in enumerate(gold)for z in ls for r in z if r and r[0]not in v]
  assert idx==[(i,a)for i,a,e,n in vals]
  rows=[stats71([(i,a,e,z[j])for(i,a,e,n),z in zip(vals,pred[k],strict=True)],len(gold))for j in range(6)]
  classes=[sum(a!=e and f(n)for i,a,e,n in vals)for f in (lambda u:u==1,lambda u:u>1)]
  assert sum(classes)==rows[0][2]
  scores[k]=[digest73(gold,True),rows,*flags76(rows),classes]
 return scores

def toys73():
 fake=b'''<!DOCTYPE all [<!ENTITY whatever "q"><!ENTITY whatever "b"><!ENTITY N SYSTEM "memory/noaccess">]><all><header>&N;</header><body><lg><pb xml:id="c001v"/><l>&whatever;<!--fake--><hi>a</hi>bc<choice><abbr>b</abbr><expan>XX</expan></choice><choice><abbr>o</abbr><expan>uo</expan></choice> <g/>y a<space/>b</l><pb xml:id="c002r"/><l>x<choice><orig>t;v</orig><reg>w</reg></choice>z <choice><abbr>q;</abbr><expan>qu</expan></choice> <choice><abbr>t</abbr><expan><hi>e</hi></expan></choice></l></lg></body></all>'''
 seq=take73(fake,'content/c001v-c002r.xml')
 assert seq['A'][2]==[[['qab c bo'.replace(' ',''),'qabcxxuo',2],None,None],[['xt','xt',0],['vz','vz',0],None,None]]
 assert seq['B'][2][1]==[['xt;vz','xt;vz',0],['q;','qu',1],None]
 assert faces73('content/c001v-c003r.xml')==['c001v','c002r','c002v','c003r']
 try:xml73(fake.replace(b'<body>',b'<body>&N;'))
 except AssertionError:pass
 else:raise AssertionError
 fake2=b'<all><body><pb xml:id="c003r"/><l>axbc txt.</l></body></all>'
 raw={'M':[seq,take73(fake2,'content/c003r.xml')],'P':[take73(fake2,'content/c003r.xml'),seq]}
 z,o=positions73(raw);f,r=fit73(o);g=score73(o,r)
 assert len(g)==6 and all(r[0][3]==0 for d,r,b,p,c in g.values())
 assert take73(fake2.replace(b'xml:id="c003r"',b'n="CHARTA 003 RECTO"'),'c003r.xml')['miss']
 assert not seq['miss']
 try:take73(fake2.replace(b'<pb ',b'<pb n="charta 3 verso" '),'c003r.xml')
 except AssertionError:pass
 else:raise AssertionError
 return [8,toys71b(),toys76()]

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

MANIFEST73="""M	content/c003r.xml	33445	ce301d2cba9d7a5b942a78c429c7da5aa2932b12c1f8ee9855e67b2f3023ee51	0534f4575c401e4eac29377a3ec38eb1eb1b13a7
M	content/c030v-c031r.xml	45078	ac872fa80bc066cf8e75627e9c4b8a506649b14e751d07c0e536a7b950741a82	2c8e09ab20e332e2dc514e7fe518e69c459b25ea
M	content/c054v-c056r.xml	82676	8033fe0c672012e9142c201f7d90b6a3490949486b545c78b68b998adf3c29b9	092b31b03a2ce30d93fc1fa667301181322f9951
M	content/c023v.xml	30952	b56941980b79b3e51afe28397708244b5eaa982b7b7aabc9dfb8d4eeb713f386	7c6552a4bedd43ac0b83e1bbbe8f438da2837d8c
M	content/c022v-c023r.xml	42604	0949bf260318d85a6149bc706ff9aad7b4570185aa8b98da6abe31b60be349e6	183465e824a332bfbe2181e74a48a9698d958320
M	content/c020r.xml	33094	a1cc6e9eec2e907c27b9e60e2caa5e16805642682f04e497416bb6a842ab57e0	53aaa40deeabee8d223d3ced4947df29715183d4
M	content/c057r.xml	38249	c63302dd25cd725eae730b2a8cb84078ec1bbc903fa6df19e51736bf3a1b9f1a	0f2023cdf1d1ea5ff83b1ef53447e96b1281204d
M	content/c022r.xml	24653	a0b4cc8b123e6eb7ad7f264f79753634b09a8bb81190d96182a0e984e253f95d	77f2cc43cbe3afcd55279b09cca7f6f8738d3179
M	content/c031v.xml	34616	c5c86b8ca494e89dc1a453a3514e671a3b7f0ec32ef5aa72990302681c92d53f	974e9c9646bccc2ba5e990fa358b4066c22e1941
M	content/c026r.xml	24049	95b8d7468bcec287bbcb5497648cbc8f669e135ba712b077b8f6bcdfec785c0d	62fe94a437f34919f615581f9386022c213f03de
M	content/c037r.xml	37550	27fa325a4f74ce5d4e4b91689fc9523c4e90c1ec03d91ad5ee65025dd956c8df	5300fa95a8545c487cd7fb707064efdf4d30e8ce
M	content/c014r.xml	30355	c399de882d0f291ab41053c62822280d7bcadcc6292ce59f59ad0a09a3eb0c31	4bf59b25352291cc8454440b24e96f28cb0d28a5
M	content/c038r.xml	27786	66f882be8085b3d2ba32e4af160e08086eac61be6f7c90f3c50cda13c7a96e22	1fe6f0a748f429e0f2161c98ba8cb94cbd5f8990
M	content/c024r.xml	31549	4c14a70cd081930e7f30ea450aae5aead3f4fb5ea4872fbb7286ed81becf73b2	041b46aa0303a5f11620f64a27e6d99c4e179385
M	content/c008r.xml	33497	483edbdff649ad5aa3c7061faf2746fd775cdddb6c74dcf764a68abc5c2cf2c9	cb7b8f3d00850b33d73786ae075d6bed46933610
M	content/c053r-c054r.xml	64721	ff26109436bbe3919c1354b821b4cec863a95099ad499b393dbb389c23db431d	c6c76ddb1875bd918b9adf71bd85e4d4e84b1b46
P	content/c071v-c072v.xml	42880	71fcb2b4d9a68a9eda600eada1c8d9562f18957c821c040c8bd2a48a1203af97	161c1e5560ece4205b7c336b3792e0d35f923425
P	content/c044v.xml	29571	64046ea53c6fa0ab966fbfbda49f15b519b24106dce2e419ca00019b6712a2aa	26d5009765023e2411e923a5f7c13096cf97c325
P	content/c043v.xml	29475	9d6cecf03ec81632bf1831ea2d69730e1ea7bc40c558267291f28ba080198374	00903493f5e0ca109fcd435044fcacdad9d7ebb3
P	content/c042r.xml	29958	fa38d1c484d347671cec90c3cc2c3a53233f2eaea58d8b55d3d244ea3c5111bb	0ae8ab78fe088145d2e31a307c68688e9608cc48
P	content/c041r-c041v.xml	42071	cdf43a451a1c038845dfdcda59f8e0618246441b13d1ad394ab37517d480995e	206e7950eeae3b3576d90c9da421579677d29c16
P	content/c048r.xml	29495	76c45d1cbcd0031be35bad4f791fcd14dacfa193f300dab2a2c5d48410ec39ed	7ac779359da13b245d5d7b90d0290bcf15cac227
P	content/c039r.xml	37762	62788a913778f2dee79bd43ae5b85687dc9f292bacc266f4fd3def45962d8cbd	9a275534a987bd4694e3275c59966b56dc08c9f7
P	content/c049r.xml	29041	88ed67f21c3691f7d93a775b2e2938a1115f8d510d8418b788c502b4c7e8902c	2367063c7199995588d61503facda817d66b3f03
P	content/c065r-c066r.xml	48013	f8343d4736b1b8196c2fb7f38ae7e6787bc5d813d2e179039810cb77cf721089	1d06585aca5588f05d2cc4e63950009af61cf930
P	content/c070v.xml	31827	e1e0a4335780a4f30d9a82ed16c1f835c3b4240e3f48cfedb87dfd4acf79aa90	1fc01c9ef84f5774c4c09e220d45da9d5a3d44d6
P	content/c071r.xml	31761	2850f36b12cdfb6293d09e88a5f2554f531e9afd014644b856ecce7a1ba20fee	2246b6dd2dbe0d01597ef010481b8afe15906fda
P	content/c042v.xml	26645	1c9c26f47e480a24607adf939d92bdf05c445d4b2e75f7ca11c8de2ac2eb94ac	152b68fa31674b5b5f003a1f22dcb6da70185703
P	content/c045v.xml	26380	483b5238dff43492107cf022424b191d17f922ed3a4a653a5bcb7e21afa52db3	2e910ff9f97088eeb0ef8343a32e1cd754bbb772
P	content/c048v.xml	29709	a416bc9fd997e3685c82df659f6c9dceca7f16cc862f77359199fd3690d78c6a	53d4f921e4c5626e7899f10029113fc95dd5eab6
"""
def read73(name):
 return (Path(sys.argv[1])/name).read_bytes()

def load73():
 files={'M':[],'P':[]}
 for item in MANIFEST73.splitlines():
  hand,name,size,sig,blob=item.split('\t')
  raw=read73(name)
  assert len(raw)==int(size)and h(raw)==sig
  assert hashlib.sha1(b'blob '+size.encode('ascii')+b'\x00'+raw).hexdigest()==blob
  parsed=take73(raw,name)
  files[hand].append(parsed)
 assert [len(v)for v in files.values()]==[16,14]
 return files

def main73():
 checks=toys73()
 snap=load73()
 status,sets=positions73(snap)
 tests=[checks,[sum(d['miss']for d in snap[k])for k in ['M','P']]]
 print(dump([tests,status]),end='',flush=True)
 assert fp([tests,status])=='ecfb0190641e8c4aa4bf913b52fba2d982512e715df258390ac00a9d91a9e430'
 fit,_=fit73(sets)
 print(dump(fit),end='',flush=True)
 assert fp(fit)=='dffa92f1668c406c5be1cfb65e15e70df9031c8eabb04c40dc6392fda4316df6'
 copy,sets2=positions73(snap)
 assert copy==status
 fit2,pred=fit73(sets2)
 assert fit2==fit
 result=score73(sets2,pred)
 print(dump(result),end='',flush=True)
main73()
