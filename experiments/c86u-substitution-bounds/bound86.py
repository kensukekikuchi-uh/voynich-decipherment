"""C86-U. Character substitution with unrestricted aliases. Offline verification only."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 6:
    raise SystemExit('bound86.py INPUTS PROMPTUARIUM_HTML TEXTGRID_TEI ALCORPUS_ZIP SERAPION_PDF')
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

import random
from itertools import chain
from fractions import Fraction
alphabet='abcdefghijklmnopqrstuvwxyz'
def src22(ed, cut):
    blocks = []
    last = None
    for row in (R / FNS[ed]).read_text().splitlines():
        if not row.startswith('<'):
            continue
        m = re.match('^<(f\\d+[rv]\\d*)[.]([^.,]+),.P0>(.*)', row)
        if not m:
            last = None
            continue
        f, n, y = m.groups()
        toks = [t for t in re.split('[.\\s]+', re.sub('<[^>]*>', '', re.sub('<[-~]>', '.', y))) if t]
        for j, w in enumerate(toks, 1):
            p = w if re.fullmatch('[a-z]+', w) else None
            if p is None and cut:
                last = None
                continue
            if last != f:
                blocks.append([])
                last = f
            blocks[-1].append((f + '.' + n + '.w' + str(j), p))
    return blocks

import re,html,unicodedata
import xml.etree.ElementTree as ET
import hashlib,sys,json
def sha(z):return hashlib.sha256(z if isinstance(z,bytes)else z.encode('utf-8')).hexdigest()

pt='https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm'
gt='https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data'
def tokenize(s):
 return re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',s))
def extractP(x):
 # The Plone wrapper varies; pin the entire decoded preformatted block, including its notice.
 raw=x.decode('utf8')
 assert 'personal, scholarly' in raw and 'Do not remove this header' in raw
 block,=re.findall(r'<pre\b[^>]*>(.*?)</pre>',raw,re.S|re.I)
 block=html.unescape(re.sub(r'<[^>]*>','',re.sub(r'<br\s*/?>','\n',block,flags=re.I)))
 assert sha(block)=='a45a56eafecb61075419bcb4559e436b967f3e0883a4e58d92aa6053bb1a25ad'
 pos=[];rows=[]
 for row in block.splitlines():
  seg=row.strip().split(None,1)
  if not seg:continue
  adr=seg[0]
  if not re.fullmatch(r'\d{1,3}[rv][ab]\d\d',adr)or not(0<int(adr[:-4])<=72):continue
  pos.append(adr)
  line=seg[1] if len(seg)>1 else ''
  line=re.sub(r'[-=]\d+','',line)
  line=re.sub(r'/[ADL](?![A-Za-z])','',line)
  assert '/' not in line
  rows.append(tokenize(line))
 assert len(set(pos))==len(rows)==11342 
 assert sum(map(len,rows))==65051
 return pos,rows,[sha('\n'.join(map(' '.join,rows))+'\n'),sha(''.join(u+'\t'+' '.join(w)+'\n' for u,w in zip(pos,rows)))]
def extractG(x):
 assert len(x)==1394523 and sha(x)=='3c458056e9975deb5ecab99dbae3a3718908a9399463213e25aacef128b9f999'
 ns='{http://www.tei-c.org/ns/1.0}'
 bookids='tg7 tg42 tg74 tg100 tg127 tg152'.split()
 parsed=ET.fromstring(x)
 selected=[]
 for el in parsed.iter(ns+'div'):
  if el.get('{http://www.w3.org/XML/1998/namespace}id') in bookids:
   selected.append([tokenize(''.join(p.itertext())) for p in el.iter(ns+'p') if ''.join(p.itertext()).strip()])
 assert [len(r)for r in selected]==[153,128,85,91,123,171]
 assert [sum(map(len,r)) for r in selected]==[27012,34978,30855,28725,30758,38280]
 return selected,[sha('\n\n'.join('\n'.join(map(' '.join,r))for r in selected[:i])+'\n')for i in (1,5,6)]
PHASH=['ee52c5db59c632c81987c8d0b960c0ff312df287dcf5e6829bd2c197819eb0bf','789a17ebd3a3efc6582ba09992baf849e2a4d764b1c816f8e34f2b2eb7019c7c']
GHASH=['47c8e459b6a339d7deb65c8d4129bd1fd8c63108e0d8c4a8f063cf3fcaa64026','8d891df7b8c8f35be08c62a6166ce889050c87d81469c5606f41aee1015ddc90','9323128a09713716dd2968da24067e700e40310d48b5429054192435a5b56691']
def ger(w):
 s=unicodedata.normalize('NFKD',w.lower().replace('ß','ss').replace('ſ','s'))
 s=''.join(c for c in s if not unicodedata.combining(c))
 return s if re.fullmatch('[a-z]+',s) else None
def texts56(Praw,Graw):
 ids,lines,ph=extractP(Praw)
 gs,gh=extractG(Graw)
 assert ph==PHASH and gh==GHASH
 ps=[[],[],[]]
 for h,r in zip(ids,lines):
  i=int(h[:-4]); ps[(i>36)+(i>54)].extend(r)
 def flatten(tree):return [t for blocks in tree for r in blocks for t in r]
 gs=[flatten(gs[:3]),flatten(gs[3:5]),flatten(gs[5:])]
 return {k:[[ger(w)for w in z]for z in arr]for k,arr in [('M',ps),('G',gs)]}
def census56(D):
 def stamp(words):
  return [len(words),words.count(None),len(set(words)-{None}),sha(json.dumps(words,ensure_ascii=True,separators=(',',':'))+'\n')]
 return {t:list(map(stamp,d))for t,d in D.items()}

def counts(words,K):
 k=len(K); ix={x:i for i,x in enumerate(K)}; X=[[0]*(k+1)for _ in range(k+1)]
 for word in words:
  last=0
  for token in word:
   if token in ix:
    if last is not None:X[last][ix[token]]+=1
    last=ix[token]+1
   else:last=None
  if last is not None:X[last][k]+=1
 return X
def floor38(a,b):
 assert a>0 and b>0
 p=pow(a,64);q=pow(b,64)
 n=p.bit_length()-q.bit_length()
 if p<<max(-n,0)< q<<max(n,0):n-=1
 assert p<<max(-n,0)>=q<<max(n,0) and p<<max(-n-1,0)<q<<max(n+1,0)
 return n
def latin38(tab):
 n=len(tab)
 col=[sum(y)for y in zip(*tab)]
 return [[floor38((x+1)**2,(sum(row)+n)*(col[b]+n)) for b,x in enumerate(row)]for row in tab]
def manuscript():
 for e in FNS:
  u=[(int(H[p.split('.')[0]]['B'])%2,w)for part in src22(e,True)for p,w in part]
  for d in 'RGP':
   T=[substr38(w,d)for i,w in u if i]
   Y=[substr38(w,d)for i,w in u if not i]
   assert (len(T),len(Y))=={'ZL':(15174,13317),'IT':(17719,15664),'RF':(17171,15254)}[e]
   yield e+d+'+',T,Y
   yield e+d+'-',[w[::-1]for w in T],[w[::-1]for w in Y]
import fitz,io
from functools import lru_cache
def load22():
    path = Path(sys.argv[4])
    assert h5(path.read_bytes()) == '6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
    with zipfile.ZipFile(io.BytesIO(path.read_bytes())) as ip:
        root = xml.fromstring(ip.read('alcorpus_0.4.0/Avic_Canon_la.xml'))
    name = lambda r: r.tag.rsplit('}', 1)[-1]

    def walk(b):
        tag = name(b)
        if tag in ('note', 'sic'):
            return ''
        if tag == 'lb':
            return '\uffff' if b.get('break') == 'no' else ' '
        if tag == 'choice':
            return walk(next((t for t in b if name(t) == 'corr')))
        body = (b.text or '') + ''.join((walk(t) + (t.tail or '') for t in b))
        return ' ' + body + ' ' if tag in ('p', 'head') else body
    lats = [re.findall('[^\\W\\d_]+', ud.normalize('NFKC', re.sub('\\s*\\uffff\\s*', '', walk(r))).casefold()) for r in root.iter() if name(r) == 'div' and r.get('type') == 'liber']
    assert len(lats) == 5 and sum(map(len, lats)) == 960420
    return lats

def nor38(s):
 z=''.join(c for c in ud.normalize('NFKD',s)if not ud.combining(c)).replace('v','u').replace('j','i').replace('æ','ae').replace('œ','oe')
 if re.fullmatch('[a-z]+',z):return z
 return None
LTR=r"[^\W\d_]"
WORD=re.compile(LTR+r"+(?:[’']"+LTR+r"+)*")
FOL_S=r"(?:(?:c|f|fol)\.?\s*)?[0-9]{1,3}\s*[rv]\s*(?:[ab]\b)?"
WRAPPED=re.compile(r"(?<!\w)(?:\[|<|\{|\||\()\s*"+FOL_S+r"\s*(?:\]|>|\}|\||\))",re.I)
BARE=re.compile(r"(?<![\w.])[0-9]{1,3}[rv](?:[ab])?\b",re.I)
HYPHEN=re.compile(r"(?<="+LTR+r")[\-\u2010]\n(?="+LTR+r")")

def text_pages(b,low_y=70,high_font=12.3):
    spec=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
    with fitz.open(stream=b,filetype="pdf") as d:
        assert len(d)==764 and d.permissions==-4
        last=d[-1].get_text()
        assert re.search(r"\bcolophon\b",last,re.I) and re.search(r"\b1497\b",last)
        for k in range(1,764):
            rows=[]
            for block in d[k].get_text("dict",flags=spec)["blocks"]:
                for line in block["lines"]:
                    x,y=line["bbox"][:2]
                    if not low_y<=y<741:
                        continue
                    t="".join(s["text"] for s in line["spans"]
                              if 11.7<=s["size"]<=high_font).strip()
                    if t:
                        rows.append((round(y,2),x,t))
            rows.sort(key=lambda r:(r[0],r[1]))
            if k==1:
                j,=[n for n,(_,_,t) in enumerate(rows) if t.casefold()=="testo"]
                rows=rows[j+1:]
            if not rows:
                raise ValueError("Empty main-font page")
            yield "\n".join(t for _,_,t in rows)

def tokenise(s,bare=False):
    s=unicodedata.normalize("NFC",s)
    s,n=WRAPPED.subn(" ",s)
    s=BARE.sub(" ",s) if bare else s
    s=re.sub(r"[\u00ad\u0002\[\](){}]","",s)
    s,m=HYPHEN.subn("",s)
    return WORD.findall(s),n,m


def norm42(w):
 return ''.join(c for c in ud.normalize('NFKD',w.lower())if 'a'<=c<='z').replace('v','u').replace('j','i')

def sample():
 D=texts56(Path(sys.argv[2]).read_bytes(), Path(sys.argv[3]).read_bytes())
 assert fp(census56(D))=='8589b1e85dd959b96a64f11a8fd7e1f6ee8d2f8df2b4f7fccd11a02d691a5d9d'
 a=load22()
 assert fp(a)=='c07e55b0895a81ee6d3a66544b2573957b528bd6fa37718abdc15721a42e4bc8'
 a=[[nor38(t) for t in z] for z in a]
 assert fp(a)=='e8a9f6cb93d616bb049025c5c4c571250c3af1b85470174688eb650ecac75021'
 D['L']=list(chain.from_iterable(a[:3])),None,a[4]
 S=Path(sys.argv[5]).read_bytes()
 assert len(S)==12756318 and h5(S)=='3c2c0db6eed9e32eba18f4f32bdb7231ccdfad6175c108037fceec9b3ab3dcb1'
 t,_,_=tokenise('\n'.join(text_pages(S)))
 assert h5(('\n'.join(t)+'\n').encode())=='deecd84a127e7a7f0ae0ba891e7f3693ce65b794bc87acb5aa21001b4693946c'
 tr=list(map(norm42,t));assert len(tr)==254943 and fp(tr)=='232597a4c4c1589a0fad28873bb293cbce5c1033150eaee510e4c7b0a65df743'
 assert [sum(map(bool,y)) for y in (tr[:125000],tr[125000:200000],tr[200000:])]==[124968,74995,54943]
 D['I']=tr[:125000],None,tr[200000:]
 refs={s:[v for v in x if v] for s,(x,_,_) in D.items()}
 targets={s:(T,Y) for s,T,Y in manuscript()}
 assert len(targets)==18 and set(refs)==set('MGLI')
 return refs,targets

def positions(T,Y,k=48):
 c=Counter(chain.from_iterable(T))
 K=[x for x,f in c.most_common(k)];ix=dict(zip(K,range(len(K))))
 n=[c[x]for x in K];X=counts(T,K)
 Z=[v for v in Y if all(x in ix for x in v)]
 old=set(T)
 U=[v for v in Z if len(v)>=2 and v not in old]
 W=list(dict.fromkeys(U))
 m=[len(T),len(Y),len(K),*map(fp,[n,X,T,Y,K])]
 for row in (Z,U,W):m.append([len(row),sum(len(w)+1 for w in row),fp(row)])
 # All rows retained as anonymous ranks only.
 enc=lambda v:bytes(ix.get(x,len(K))for x in v)
 return (K,n,X,[enc(v)for v in T],[[enc(v) for v in row]for row in (Z,U,W)]),m

def prepare():
 refs,raw=sample()
 p={'source':{},'target':{}}
 tasks={};models={}
 for j,tr in refs.items():
  assert all(re.fullmatch('[a-z]+',w)for w in tr)
  N=counts(tr,alphabet);S=latin38(N);models[j]=S
  p['source'][j]=[len(tr),fp(tr),fp(N),fp(S)]
 for target,(T,Y) in raw.items():
  tasks[target],p['target'][target]=positions(T,Y)
 return refs,models,tasks,p


# Return the ceiling of 65536*log2(b/a). Enclose each successive
# power in a binary interval; if its relation to 2 is undecided, restart.
@lru_cache(maxsize=400000)
def bits(a,b):
 assert 0<a<=b
 e=b.bit_length()-a.bit_length()
 if a<<e>b:e-=1
 a <<= e
 if b==a:return e<<16
 assert a<b<2*a
 w=80
 while True:
  lo,rem=divmod(b<<w,a); hi=lo+int(rem!=0)
  start=e
  for j in range(16):
   L,H=lo*lo,hi*hi; mark=2<<(w*2)
   if L>=mark:flag=1
   elif H<mark:flag=0
   else:break
   start=2*start+flag
   lo=L>>(w+flag)
   hi=-((-H)>>(w+flag))
  else:return start+1
  w*=2


from functools import cache
import numpy as np
def predict(words,size):
 end=size; bos=bytes([size+1])*3
 cnt=defaultdict(Counter)
 for word,m in Counter(words).items():
  v=bos+word+bytes([end])
  for i in range(3,len(v)):
   z=v[i]
   for d in range(4):cnt[v[i-d:i]][z]+=m
 total={k:sum(c.values()) for k,c in cnt.items()}
 @lru_cache(maxsize=300000)
 def cost(ctx,x):
  a=cnt[b''][x]+1; b=total[b'']+size+1
  p1=None
  for d in (1,2,3):
   key=ctx[-d:]
   if key in total:
    a,b=cnt[key][x]*b+8*a, (total[key]+8)*b
   if d==1:p1=bits(a,b)
  return p1,bits(a,b)
 def poly(seq):
  v=bos+seq+bytes([end])
  l1=l3=0
  for i in range(3,len(v)):
   a,b=cost(v[i-3:i],v[i])
   l1+=a;l3+=b
  return l1,l3
 return poly


def external78(words,L):
 table=defaultdict(Counter)
 for word,reps in Counter(words).items():
  u=(L+1,)*3+tuple(word)+(L,)
  for t in range(3,len(u)):
   for d in range(4):table[u[t-d:t]][u[t]]+=reps
 @cache
 def row(ctx):
  c=table.get(ctx,{})
  if not ctx:return tuple([sum(c.values())+L+1]+[1+c.get(j,0)for j in range(L+1)])
  prev=row(ctx[1:]);b=prev[0]
  return tuple([b*(sum(c.values())+8)]+[b*c.get(j,0)+8*prev[j+1]for j in range(L+1)])
 rows=[row((L+1,)*(3-j)+h)for j in range(4)for h in product(range(L),repeat=j)]
 assert all(Q==sum(q)and min(q)>0 for Q,*q in rows)
 row.cache_clear()
 return rows

def groups78(target,k,L):
 w=[0]*k;hist=defaultdict(lambda:[0]*(k+1))
 for word in target:
  v=(k+1,)*3+tuple(word)+(k,)
  for i in range(3,len(v)):
   hist[v[i-3:i]][v[i]]+=1
   if v[i]<k:w[v[i]]+=1
 groups=[]
 for u,c in sorted(hist.items()):
  V=tuple(sorted(set(z for z in u if z!=k+1)))
  groups.append((u,c,V))
 return groups,w


@lru_cache(maxsize=200000)
def floor78(a,b):
 assert a>0 and b>0
 if a==b:return 0
 if a<b:return -bits(a,b)
 g=math.gcd(a,b);p=a//g;q=b//g
 if q==1 and not p&(p-1):return (p.bit_length()-1)<<16
 return bits(q,p)-1

def lowrow78(c,q):
 # Simple prefix caps and an entropy lower bound with the top-d capacity.
 Q,*r,e=q
 a=sorted([x for x in c[:-1]if x],reverse=True)
 z=c[-1]*floor78(Q,e)
 if not a:return z
 b=sorted(r,reverse=True)+[0]*len(a);n=sum(a);total=0;R=0
 for i,m in enumerate(a,1):
  total+=b[i-1];R+=m*floor78(i*Q,total)
 E=n*floor78(Q,total)+sum(x*floor78(n,x)for x in a)
 return z+max(R,E)


def fid78(u,k,L,ind):
 pos=[ind[x]for x in u if x!=k+1]
 enc=sum(L**i for i in range(len(pos)))
 n=0
 for x in pos:n=L*n+x
 return enc+n

def cheap78(ext,L,d):
 # Unreduced integer rows are used only for the input receipt; canonicalize to cache costs.
 m=len(ext)
 uniq,ids={},[]
 for row in ext:
  g=math.gcd(*row);v=tuple(x//g for x in row)
  ids.append(uniq.setdefault(v,len(uniq)))
 R=[];E=[];Z=[]
 for Q,*r,e in uniq:
  S=0;b=sorted(r,reverse=True)+[0]*d
  rr=[];ee=[]
  for i in range(d):
   S+=b[i]
   rr.append(floor78((i+1)*Q,S))
   ee.append(floor78(Q,S))
  R.append(rr);E.append(ee);Z.append(floor78(Q,e))
 assert max(max(v,default=0)for v in R)<(1<<30) and max(max(v,default=0)for v in E)<(1<<30) and max(Z)<(1<<30)
 return tuple(np.asarray(a,dtype=np.int64)[ids]for a in (R,E,Z))

def minsum78(rows):
 return sum(int(t.min())for t in rows)
def actions82(groups,w,ext,L,budget=96):
 js=[];extra=[]
 for g,(u,c,V) in enumerate(groups):
  poss=[x for x,f in enumerate(c[:-1]) if f and x not in V]
  j=min(poss,key=lambda x:(-c[x],x)) if poss else -1
  if j>=0 and len(V)==3:
   extra.append((-c[j],g,j))
   j=-1
  js.append(j)
 for cnt,g,j in sorted(extra)[:budget]:js[g]=j
 return js

def augment86(op,js,tables):
 groups,w,ext,L=op
 k=len(w)
 R,E,Z,Q=tables
 # Every score matrix entry or min-marginal sum extends to a complete
 # assignment. With nonnegative rows, the full cost bounds each of them.
 events=sum(sum(c) for u,c,V in groups)
 cap=(max(r[0].bit_length()for r in ext)+max(1,sum(w)).bit_length()+1)*65536*events
 assert cap<1<<55 and events<=1000000 and k<=100

 assert 0<=int(Q.min())<=int(Q.max())<=1<<30
 def fast(c,ids):
  a=sorted([v for v in c[:-1]if v],reverse=True);d=len(a)
  z=Z[ids]*c[-1]
  if a:
   n=sum(a)
   A=R[ids,:d]@np.asarray(a,dtype=np.int64)
   B=E[ids,d-1]*n+sum(x*floor78(n,x)for x in a)
   z+=np.maximum(A,B)
  return z
 new=[];scopes=[[]for _ in w];axes=[]
 for g,((u,c,V),j) in enumerate(zip(groups,js)):
  F=V+((j,)if j>=0 else ())
  N=L**len(V)
  M=L if j>=0 else 1
  ticks=np.arange(N,dtype=np.int64)
  x=[((ticks//(L**(len(V)-1-t)))%L)[:,None]for t in range(len(V))]
  if j>=0:x.append(np.arange(L,dtype=np.int64)[None,:])
  ids=np.zeros_like(ticks)
  for h in u:
   if h!=k+1:ids=ids*L+x[V.index(h)].ravel()+1
  assert np.min(ids)>=0 and np.max(ids)<len(ext)
  base=fast(c,ids)
  residual=[cnt if t not in F else 0 for t,cnt in enumerate(c)]
  B=np.broadcast_to(fast(residual,ids)[:,None],(N,M)).copy()
  for p,i in enumerate(F):
   if not c[i]:continue
   other=[q for q in range(len(F))if p!=q]
   mask=0
   for b,o in enumerate(other):mask=mask+((x[p]==x[o]).astype(np.uint8)<<b)
   lut=[]
   for index in range(1<<len(other)):
    mass=w[i]+sum(w[F[o]] for b,o in enumerate(other) if index>>b&1)
    lut.append(floor78(mass,w[i]))
   assert min(lut)>=0 and max(lut)<1<<30
   B+=c[i]*(Q[ids[:,None],x[p]]+np.asarray(lut,dtype=np.int64)[mask])
  assert np.min(B)>=0 and np.max(B)<=cap
  np.maximum(B,base[:,None],out=B)
  hi=int(B.max())
  assert hi<=cap
  # Keep small factors compact. Promote if a future update could overflow.
  r=B.ravel()
  if hi<2**31:r=r.astype(np.int32)
  new.append(r)
  axes.append(F)
  for p,i in enumerate(F):scopes[i].append((g,p))
 return new,axes,scopes,cap

def scopes84(axes):
 lists=[defaultdict(list)for _ in range(3)]
 for g,F in enumerate(axes):
  for j,d in enumerate((3,2,1)):
   for part in itertools.combinations(sorted(F),d):
    lists[j][part].append(g)
 return [[(q,gs)for q,gs in sorted(d.items())if len(gs)>1]for d in lists]

def sweep84(rows,axes,subsets,cap,L,iterations=8,proof=None,stop=None):
 def aligned(g,F):
  local=axes[g]
  perm=[local.index(v)for v in F]+[j for j,v in enumerate(local)if v not in F]
  t=rows[g].reshape((L,)*len(local))
  return t.transpose(perm)
 def reduce(t,d):
  return t.min(axis=tuple(range(d,t.ndim))) if t.ndim>d else t
 def step(F,gs):
  m=len(gs);d=len(F)
  vals=np.asarray([reduce(aligned(g,F),d) for g in gs],dtype=np.int64)
  total=vals.sum(axis=0)
  assert vals.min()>=0 and total.max()<=cap and m>=2
  quot,rem=divmod(total,m)
  check=np.zeros_like(total)
  floor=0
  for a,g in enumerate(gs):
   q=quot+(a<rem)
   check+=q
   floor+=int(q.min())
   diff=q-vals[a]
   if not np.any(diff):continue
   if rows[g].dtype==np.int32:
    if int(rows[g].max())+int(diff.max())<1<<31:
     assert int(diff.min())>=-(1<<31)
     diff=diff.astype(np.int32)
    else:rows[g]=rows[g].astype(np.int64)
   t=aligned(g,F)
   t+=diff.reshape((L,)*d+(1,)*(t.ndim-d))
  assert np.array_equal(check,total)
  assert floor==int(total.min())>=int(vals.reshape((m,-1)).min(axis=1).sum())
  if proof:proof(F,gs,rows)
 start=prev=minsum78(rows);results=[]
 assert cap<1<<55
 for r in range(iterations):
  record=[]
  for table in subsets:
   for F,gs in (reversed(table) if r&1 else table):step(F,gs)
   B=minsum78(rows)
   assert prev<=B<=cap
   record.append(B);prev=B
  results.append(record)
  if stop!=None and prev>stop:break
 return [start,results,prev]

def toys84():
 import random
 rnd=random.Random(1484)
 totals=Counter();summaries=[]
 for trial in range(13):
  k=5;L=2+trial%2
  axes=[(),(2,1,0,3),(1,3,0,2),(2,4,1),(1,2,0),(4,),(3,1),(3,0,4,2),(1,0,2)]
  axes.extend(tuple(rnd.sample(range(k),rnd.randrange(1,5)))for j in range(3))
  nested=[list(product(range(L),repeat=len(row)))for row in axes]
  rows=[np.asarray([rnd.randrange(0,4 if trial%3==0 else 1000)for _ in co],dtype=np.int32) for co in nested]
  if trial==0:
   rows[1][0]=2**31-3
   rows[2][:]=200000
  before=[list(map(int,t))for t in rows]
  allx=list(product(range(L),repeat=k)); table=scopes84(axes)
  def values():
   return [sum(before[g][sum(x[z]*(L**h)for h,z in enumerate(reversed(row)))]for g,row in enumerate(axes))for x in allx]
  original=values()
  def check(F,gs,rows):
   assert gs==[g for g,v in enumerate(axes)if set(F)<=set(v)]
   for v in product(range(L),repeat=len(F)):
    indices=[]
    for g in gs:
     indices.append([i for i,c in enumerate(nested[g])if tuple(c[axes[g].index(x)]for x in F)==v])
    m=[min(before[g][i]for i in ids)for g,ids in zip(gs,indices)]
    u,r=divmod(sum(m),len(gs))
    for j,(g,ids)in enumerate(zip(gs,indices)):
     for i in ids:before[g][i]+=u+int(j<r)-m[j]
    totals['r']+=1
   assert all(x==y.tolist()for x,y in zip(before,rows))
   assert original==values()
   totals['full']+=len(allx);totals[str(len(F))]+=1
  w=sweep84(rows,axes,table,1<<50,L,2,check)
  assert w[-1]<=min(original)
  if trial==0:assert rows[1].dtype==np.int64
  summaries.append(w)
 return [dict(totals),fp(summaries)]

def tables86(ext,L,d):
 return cheap78(ext,L,d)+(np.asarray([[floor78(row[0],z)for z in row[1:-1]]for row in ext],dtype=np.int64),)

def meta86(U,k,L):
 groups,w=groups78(U,k,L)
 js=actions82(groups,w,None,L)
 axes=[V+((j,)if j>=0 else ())for (u,c,V),j in zip(groups,js)]
 subsets=scopes84(axes)
 subinfo=[[len(t),sum(len(gs)for f,gs in t),sum(L**len(axes[g])for f,gs in t for g in gs),fp(t)]for t in subsets]
 idx=[i for i,j in enumerate(js)if j>=0]
 entry=[len(U),sum(len(w)+1 for w in U),k,fp([[list(u),c]for u,c,V in groups]),fp(w),len(groups),
    sum(L**len(V)for u,c,V in groups),fp(js),len(idx),sum(groups[i][1][js[i]]for i in idx),sum(L**len(F)for F in axes),subinfo]
 assert sum(w)+len(U)==entry[1] and all(sum(c)>0 for u,c,V in groups)
 return entry,(groups,w,js,axes,subsets)

def replay86(tasks):
 out={}
 for tag,(K,n,X,T,sets)in tasks.items():
  vals=list(map(predict(T,len(K)+1),sets[1]))
  out[tag]=[sum(a for a,b in vals),sum(b for a,b in vals),fp(vals),None]
 assert fp(out)=='e295b62bd37e55378d9354cc16a7175f1bde684a20015fbd27162fd0e352b0e0'
 return out

def certify86(data,ext,L,tables,D):
 groups,w,js,axes,subsets=data
 rows,axes2,_,cap=augment86((groups,w,ext,L),js,tables)
 assert axes==axes2
 b0=minsum78(rows)
 r=sweep84(rows,axes,subsets,cap,L,iterations=(0 if b0>D else 8),stop=D)
 assert r[0]==b0 and (len(r[1])==8 or r[-1]>D)
 return r+[D,r[-1]-D,r[-1]>D]

def check86():
 rng=random.Random(80112)
 counts=Counter()
 trace=[]
 for i in range(17):
  k=3+i%2;L=2+i%2
  U=[bytes(rng.choices(range(k-(1 if not i else 0)),k=rng.randint(2,6)))for j in range(6)]
  training=[bytes(rng.choices(range(L),k=rng.randint(1,6)))for j in range(8)]
  ext=external78(training,L)
  p,data=meta86(U,k,L)
  gs,w,js,axes,subs=data
  tab=tables86(ext,L,k)
  rows,axes2,_,cap=augment86((gs,w,ext,L),js,tab)
  assert axes==axes2
  def index(t,V):
   r=0
   for v in V:r=r*L+t[v]
   return r
  def value(t):
   return sum(int(row[index(t,V)])for row,V in zip(rows,axes))
  orig={}
  for t in product(range(L),repeat=k):
   loss=Fraction(1)
   for g,((u,c,V),j,F)in enumerate(zip(gs,js,axes)):
    r=ext[fid78(u,k,L,t)]
    a=lowrow78(c,r)
    b=lowrow78([v if x not in F else 0 for x,v in enumerate(c)],r)
    for x in F:
     if c[x]:
      mass=sum(w[v]for v in F if t[v]==t[x])
      b+=c[x]*(floor78(r[0],r[1+t[x]])+floor78(mass,w[x]))
    assert int(rows[g][index(t,F)])==max(a,b)
    counts["slices"]+=1
    for x,m in enumerate(c):
     if not m:continue
     if x==k:loss*=Fraction(r[0],r[-1])**m
     else:loss*=Fraction(r[0]*sum(w[y]for y in range(k)if t[y]==t[x]),r[1+t[x]]*w[x])**m
   orig[t]=value(t)
   assert orig[t]<=floor78(loss.numerator,loss.denominator)
   counts["assignments"]+=1
  def chk(face,gs,rows):
   assert all(value(t)==v for t,v in orig.items())
   counts["face_checks"]+=1
  z=sweep84(rows,axes,subs,cap,L,iterations=2,proof=chk)
  assert z[-1]<=min(orig.values())
  for threshold in (0,min(orig.values()),z[0]):
   val=certify86(data,ext,L,tab,threshold)
   assert val[2]<=min(orig.values())and(len(val[1])==8 or val[-1])
   assert all(row[-1]<=threshold for row in val[1][:-1])
   counts["threshold_checks"]+=1
  poly=predict(training,L)
  for example in training:
   v=bytes([L+1])*3+example+bytes([L])
   total=0
   for pos in range(3,len(v)):
    idx=fid78(v[pos-3:pos],L,L,tuple(range(L)))
    q=ext[idx]
    total+=bits(q[1+v[pos]],q[0])
   assert poly(example)[1]==total
   counts["cost_checks"]+=len(example)+1
  trace.append([p,z])
 return [dict(counts),fp(trace),toys84()]

def prep86():
 toy=check86()
 refs,_,tasks,p=prepare()
 assert fp(p)=='bf9abd0284dcffc39d978d5d4999f3ef8dcfe060b481bd1884cce76412271d6f',fp(p)
 tab=bytes.maketrans(alphabet.encode('ascii'),bytes(range(26)))
 exts={r:external78([v.encode('ascii').translate(tab)for v in refs[r]],26)for r in 'MGLI'}
 info={'old':fp(p),'ref':{r:fp(v)for r,v in exts.items()},'targets':{}}
 mdata={}
 for tag,(K,n,X,T,sets) in tasks.items():
  info['targets'][tag],mdata[tag]=meta86(sets[1],len(K),26)
 assert len(mdata)==18 and len(exts)==4
 return [toy,info],mdata,exts,tasks

def main86():
 entry,data,exts,tasks=prep86()
 print(stable(entry),end='',flush=True)
 assert fp(entry)=='62a38cd3f6e6a2944c242cab1d06a4c5eee47609647dcd9bd8b9c20f1fff8472'
 old=replay86(tasks)
 print(stable(old),end='',flush=True)
 assert fp(old)=='e295b62bd37e55378d9354cc16a7175f1bde684a20015fbd27162fd0e352b0e0'
 assert old==replay86(tasks)
 d=max(sum(v>0 for v in c[:-1])for groups,w,j,a,s in data.values() for u,c,V in groups)
 for ref in 'MGLI':
  ext=exts[ref]
  assert fp(ext)==entry[1]['ref'][ref]
  tab=tables86(ext,26,d)
  out={}
  for tag in sorted(data):
   result=certify86(data[tag],ext,26,tab,old[tag][1])
   out[ref+tag]=result
  print(stable(out),end='',flush=True)
main86()
