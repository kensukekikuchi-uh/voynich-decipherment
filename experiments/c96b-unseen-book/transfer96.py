"""C96-B. Blind Book VI transfer from BDD Book I. Offline, positional arrays in memory only."""
from urllib.parse import unquote
import math,re,hashlib,json,sys,itertools,unicodedata as ud
from fractions import Fraction
from urllib.parse import quote
assert __debug__
WITS=("B","F","Va")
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
  [chk]=[r for r in files1 if r[0].endswith('/'+name)]
  assert h(raw)==d and blob96(raw)==chk[1:] and loc96(chk[0])==url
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


def frames76(V):
 F=defaultdict(set)
 for w in V:
  for i in range(len(w)):
   for j in range(i+1,min(len(w),i+4)+1):
    if len(w)-j+i>=3:F[w[i:j]].add((w[:i],w[j:]))
 return F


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


def dec88(n):
 if n.bit_length()<=3000:return str(n)
 hi,lo=divmod(n,10**900)
 return dec88(hi)+str(lo).zfill(900)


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


def gates89(r,ctrl,dic,z):
 _,na,xa,c,w,h,j,g,pos,_,neg,num,den,_,_,a,b,_=r
 _,ne,xe,ce,we,he,*_=ctrl
 assert xe==ce==0 and we==he and c<=z<=xa
 diverse=len(dic)>=2 and len(set(dic.values()))>=2
 I=diverse and c>=30 and c>=w and 20*c>=z>0 and g>0 and pos+neg>=12 and 200*num<=den and a>=10 and a>=b
 II=na>0 and ne>0 and diverse and c+w>=30 and (c+w)*ne>2*we*na
 return [I,II]


def source93(T):
 f=frames76(T)
 n=len(set().union(*f.values()))
 rows=[[x,y,len(f[x]),len(f[y]),m]for x,y,m,*_ in discover(T)]
 rule=keys88(n,rows)[1][0]
 B={(x,y):b for x,y,a,b,m in rows if 2<=len(y)<=4}
 assert all(t in B for t in rule.items())
 return rule,B


def quality93(ar,er,d,z,ctrl):
 return [*gates89(ar,er,d,z),ar[6]>ctrl[6]]

files1=[["tei/mss/bamberg-sb-c-6/bamberg-sb-c-6-01-v1.xml",2440641,"710bbf1a549597fed7caf0a5d7bcd6c29f6cb105"],["tei/mss/frankfurt-ub-b-50/frankfurt-ub-b-50-01-v1.xml",2482573,"473c11dcd79fd083e704fa1aceaa5624b61cc2f1"],["tei/mss/vatican-bav-pal-lat-585/vatican-bav-pal-lat-585-01-v1.xml",2651469,"0f57d50d8e0d616ed23ac01aa2aa6ef70a0b47d8"]]
files6=[["tei/mss/bamberg-sb-c-6/bamberg-sb-c-6-06-v1.xml",544417,"4493427dd874af9ad583681548d8370e6e68b633"],["tei/mss/frankfurt-ub-b-50/frankfurt-ub-b-50-06-v1.xml",567681,"f473fbebf490ee49d98a3abc4f012b3368f43d31"],["tei/mss/koeln-edd-c-119/koeln-edd-c-119-06-v1.xml",530532,"469970c2a78798f7e77f083c8e8cc715a6f4b445"],["tei/mss/vatican-bav-pal-lat-585/vatican-bav-pal-lat-585-06-v1.xml",600629,"0e25177efc20ef047dc1788dd7b75ab5887b01be"]]
prior={"BA":[7,6,"490e056d7c95a1199113fecce3fb58feeefc666672c12ff67cec3f5db6deebfb"],"BE":[0,0,"37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570"],"FA":[6,5,"b5083a2a77c29d1b5507a40e551e360482208fe6ebcaea0438371fef6bf87c25"],"FE":[0,0,"37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570"],"VaA":[6,5,"fe2abee067f72e48dfea12791d0fe0866a58970696dc0126203820b0af9c62f0"],"VaE":[0,0,"37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570"]}

def blob96(b):
 return [len(b),hashlib.sha1(b'blob '+str(len(b)).encode('ascii')+b'\0'+b).hexdigest()]
def loc96(path):
 return 'https://gitlab.rlp.net/api/v4/projects/38735/repository/files/'+quote(path,safe='')+'/raw?ref=8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8'
def fetch96(path):
 return (Path(sys.argv[1])/path.split('/')[-1]).read_bytes()
def test_header96(b):
 header=b.split(b'</teiHeader>',1)[0]
 return [int(x)for x in [b'</teiHeader>'in b,
   bool(re.search(rb'https?://creativecommons\.org/licenses/by/4\.0(?:/|["\x27\s<>]|$)',header,re.I)),
   b'<titleStmt' in header,b'Burchard' in header]]
def book96(tree):
 for e in tree.iter():e.tag=e.tag.split('}')[-1]
 doc=tree.find('.//body')
 cs=[c for c in doc.iter('div')if c.get('type')=='chapter']
 assert cs
 out=[]
 for c in cs:
  assert not any(t is not c and t.get('type')=='chapter'for t in c.iter('div'))
  out.append([slots(p)for p in c.iter('p')])
 return out
def read96():
 out={}
 for tag,(path,n,oid)in zip(('B','F','K','Va'),files6,strict=True):
  raw=fetch96(path)
  assert blob96(raw)==[n,oid]
  signs=test_header96(raw)
  if not all(signs):
   print('licence review',tag,signs,h(raw),flush=True)
   raise RuntimeError('unconfirmed licence')
  out[tag]=(h(raw),book96(et.fromstring(raw)))
 return out
def source96():
 c,corpus=extract71()
 assert fp(c)=='03be3744b7f678e81cd135c622cb30fb74c537e83807f80725ea171fe034c6b5'
 data,src=views89(corpus)
 assert fp(data)=='fa3d3e4076dd43e02317d8a224ab862ef7a58459cda468fbfe06de80a31ae387'
 sets={k:x[0]for k,x in src.items()}
 for ch in 'AE':sets['U'+ch]=set.union(*(sets[w+ch]for w in WITS))
 rep={k:[len(V),fp(sorted(V))]for k,V in sets.items()}
 return [fp(c),fp(data),rep],sets
def compose96(packs):
 rules=[d for d,t in packs]
 weights=Counter()
 for d,t in packs:weights.update(t)
 def accept(m):
  out={}
  for x in sorted(set().union(*(r.keys()for r in rules))):
   ys=[r[x]for r in rules if x in r]
   if len(ys)>=m and len(set(ys))==1:out[x]=ys[0]
  return out
 X,J,L=map(accept,(2,1,3))
 F={x:min((y for a,y in weights if x==a),key=lambda y:(-weights[x,y],y))for x in X}
 assert set(F)==set(X)and L.items()<=X.items()<=J.items()
 return [X,J,L,F,*rules]
def train96(sets):
 rep={};out={}
 for ch in 'AE':
  docs=compose96([source93(sets[k+ch])for k in WITS])
  rep[ch]=[[len(d),len(set(d.values())),fp(sorted(d.items()))]for d in docs]
  assert rep[ch][4:]==[prior[w+ch]for w in WITS]
  out[ch]=docs
 return rep,out
def runs96(chaps,sets,ci):
 U=sets['U'+'AE'[ci]]
 return [(i,q[ci])for i,c in enumerate(chaps)for p in c for q in p if q and q[ci]not in U]
def predict96(books,sets,src):
 out={};allpred={}
 for w,(sha,xs)in books.items():
  base=[sha,len(xs),sum(map(len,xs)),len(flat71(xs)),sum(q is not None for q in flat71(xs))]
  for j,ch in enumerate('AE'):
   ix=runs96(xs,sets,j)
   arr=[[emit88(d,a)for i,a in ix]for d in src[ch]]
   assert [a==p for (_,a),p in zip(ix,arr[0],strict=True)]==[a==p for (_,a),p in zip(ix,arr[3],strict=True)]
   base.append([len({t for _,t in ix}),len(ix),len({i for i,_ in ix}),fp(ix),list(map(fp,arr))])
   allpred[w+ch]=(ix,arr)
  out[w]=base
 return out,allpred
def evaluate96(books,sets,model,pred):
 results={}
 for w,(_,xs)in books.items():
  ix,ax=pred[w+'A'];ie,ex=pred[w+'E']
  raw=[(i,q[0],q[1])for i,c in enumerate(xs)for p in c for q in p if q and q[0]not in sets['UA']]
  assert [(i,a)for i,a,g in raw]==ix
  assert ie==runs96(xs,sets,1)
  z=sum(len(y)>len(a)for i,a,y in raw)
  def metrics(table,rows):
   return [stats71([(i,a,g,b)for (i,a,g),b in zip(rows,r,strict=True)],len(xs))for r in table]
  a=metrics(ax,raw);e=metrics(ex,[(i,t,t)for i,t in ie])
  assert a[0][3]+a[0][4]==a[3][3]+a[3][4] and a[0][5]==a[3][5]
  results[w]=[census(xs,sets['UA']),[[u,z,v,*quality93(u,v,d,z,a[3])]for u,v,d in zip(a,e,model['A'],strict=True)]]
 return results
def toy96():
 plans=[({'x':'ab','y':'cd','b':'ee','t':'uu'},{('x','ab'):3,('x','cd'):4,('b','ee'):5}),
        ({'x':'ab','y':'cd','b':'ee'},{('x','ab'):1,('b','ee'):4}),
        ({'y':'zz','b':'ee'},{('b','ee'):1})]
 X,J,L,F,*_=compose96(plans)
 assert X==dict(x='ab',b='ee')and F==X and J==dict(x='ab',b='ee',t='uu')and L==dict(b='ee')
 assert [emit88(X,w)for w in ['pa','xa','xx','xb']]==['pa','aba','xx','xb']
 plans[0][1]['x','cd']=5
 assert compose96(plans)[3]==dict(b='ee',x='cd')
 v=et.fromstring('<TEI><text><body><div type="chapter"/><div type="chapter"><p>xx xa x<choice><abbr> q </abbr><expan>a<lb break="no"/>bc</expan></choice> <gap/>z <choice><abbr>x</abbr><expan>p<lb/>q</expan></choice></p></div></body></text></TEI>')
 cs=book96(v)
 assert cs==[[],[[['xx','xx',0],['xa','xa',0],['xq','xabc',1],None,None]]]
 seen={'UA':{'xx','xa'},'UE':set()}
 assert runs96(cs,seen,0)==[(1,'xq')]
 xl={'toy':['fake',cs]};model={'A':[X]*7,'E':[{}]*7}
 t,p=predict96(xl,seen,model)
 d=evaluate96(xl,seen,model,p)
 assert d['toy'][1][0][0][4]==1 and d['toy'][1][0][0][9]==2
 s=stats71([(i%30,'x'+str(i),'ab'+str(i),('ab' if i<30 else 'x')+str(i))for i in range(601)],31)
 z=stats71([(i,str(i),str(i),str(i))for i in range(45)],46)
 assert s[7:13]==[29,30,1,0,1,1<<30]
 assert quality93(s,z,X,600,z)==[True,True,True]and quality93(s,z,X,601,s)==[False,True,False]
 assert quality93(s,z,L,30,z)==[False,False,True]
 bad=z.copy();bad[4]=bad[5]=2
 assert not quality93(s,bad,X,30,z)[1]
 assert test_header96(b'<titleStmt>Burchard https://creativecommons.org/licenses/by/4.0/ </teiHeader>')==[1]*4
 assert not test_header96(b'http://creativecommons.org/licenses/by-sa/4.0/')[1]
 assert blob96(b'')==[0,'e69de29bb2d1d6434b8b29ae775ad8c2e48c5391']
 assert len(files1)==3 and len(files6)==4 and all(loc96(f[0])==i[2]for f,i in zip(files1,ids))
 return [fp(t),fp(d),fp(s),fp(z)]

def main96():
 toy96()
 pre,sets=source96()
 print(dump(pre),end='',flush=True)
 assert fp(pre)=='0d89980d6735362ba935487bfa426ec58537c31c4e9c531f1e1c2679638b76c5'
 fit,model=train96(sets)
 print(dump(fit),end='',flush=True)
 assert fp(fit)=='b932b37d57ba358771508e14d1ff55786bc8f5388c6bbb0dae35c258c938debc'
 assert train96(sets)==(fit,model)
 books=read96()
 pred,obs=predict96(books,sets,model)
 print(dump(pred),end='',flush=True)
 assert fp(pred)=='1c5c64b580e150d99e54d8ddcfe76ddcc4f00d3f9429031473d401707241d8a1'
 p,a=predict96(books,sets,model)
 assert p==pred and a==obs
 print(dump(evaluate96(books,sets,model,a)),end='',flush=True)
main96()
