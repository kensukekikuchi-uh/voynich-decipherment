"""C97-A. Residual sharing from a cold start for 20 unclosed comparisons. Offline verification only."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 6:
    raise SystemExit('cold97.py INPUTS PROMPTUARIUM_HTML TEXTGRID_TEI ALCORPUS_ZIP SERAPION_PDF')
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

def design92(gs,axes,L):
 plan=[]
 for (u,c,V),F in zip(gs,axes):
  a=sorted((i for i,n in enumerate(c[:-1])if n>0 and i not in F),key=lambda i:(-c[i],i))
  plan.append([a[j:j+2]for j in range(0,len(a),2)])
 b=sum(len(unit)==2 for ps in plan for unit in ps)
 n=sum(len(x)for x in plan)
 v=sum(c[i]for ps,(u,c,V)in zip(plan,gs)for unit in ps for i in unit)
 elems=[L**len(F)for F in axes]
 return plan,[fp(plan),b,n-b,v,sum(e*len(p)for e,p in zip(elems,plan)),sum(e for e,p in zip(elems,plan)for unit in p if len(unit)==2)]

def top92(ext,L):
 return np.asarray([sorted(range(L),key=lambda i:(-q[i+1],i))[:6]for q in ext],dtype=np.int64)

def gain92(u,c,F,ps,w,L,raw,Z,Q,top,cap,proof=None):
 # Vector r is ordered as F, final axis varying fastest. Fixed variables
 # sharing an image are counted once each, even if not a follower.
 if not ps:
  return np.zeros_like(raw,dtype=np.int64)
 k=len(w); n=L**len(F); assert n==len(raw) and len(F)<=4
 ar=np.arange(n,dtype=np.int64)
 X=[ar//(L**(len(F)-1-p))%L for p in range(len(F))]
 ids=np.zeros_like(ar)
 for t in u:
  if t!=k+1:ids=ids*L+1+X[F.index(t)]
 assert ids.max()<len(Q)
 mass=[sum(w[h]for t,h in enumerate(F)if m>>t&1)for m in range(1<<len(F))]
 known=c[-1]*Z[ids]
 # Each column is (letter cost, set of fixed variables there, active bit).
 cols=[]
 for p,i in enumerate(F):
  x=X[p];a=Q[ids,x]
  m=np.zeros(n,dtype=np.uint8)
  for t,y in enumerate(X):m|=(x==y).astype(np.uint8)<<t
  if c[i]:
   lut=np.array([floor78(z,w[i]) if b>>p&1 else 0 for b,z in enumerate(mass)],dtype=np.int64)
   known+=c[i]*(a+lut[m])
  cols.append((a,m,(m&((1<<p)-1))==0))
 # Only two as-yet empty images need to be retained: no residual
 # group can occupy more. Among equal weights retain smaller label first.
 nxt=np.zeros(n,dtype=np.uint8)
 free=[np.zeros_like(ar),np.zeros_like(ar)]
 for rank in range(min(L,len(F)+2)):
  x=top[ids,rank];yes=nxt<2
  for y in X:yes&=x!=y
  for j in (0,1):np.copyto(free[j],x,where=yes&(nxt==j))
  nxt+=yes
 for z,x in enumerate(free):cols.append((Q[ids,x],0,nxt>z))
 # Infinity sentinel: twice this plus any actual cost fits int64.
 inf=1<<57
 assert cap<1<<55 and all(w[i]>0 for ps0 in ps for i in ps0)
 assert max(mass)<=sum(w) and sum(c)<1000001
 if proof:proof(None,known)
 for ps0 in ps:
  def penalty(i,added):
   return np.asarray([floor78(z+added,w[i]) for z in mass],dtype=np.int64)
  i=ps0[0];x=penalty(i,w[i])
  best=np.full(n,inf,dtype=np.int64)
  if len(ps0)==1:
   for q,m,valid in cols:np.minimum(best,c[i]*(q+x[m]),out=best,where=valid)
  else:
   j=ps0[1]
   y=penalty(j,w[j])
   comb=c[i]*penalty(i,w[i]+w[j])+c[j]*penalty(j,w[i]+w[j])
   # bi,bj are single minima over previously visited, DISTINCT columns.
   bi=best.copy();bj=best.copy()
   for q,m,valid in cols:
    si=c[i]*(q+x[m]);sj=c[j]*(q+y[m])
    both=(c[i]+c[j])*q+comb[m]
    mix=np.minimum(si+bj,sj+bi)
    np.minimum(best,np.minimum(mix,both),out=best,where=valid)
    np.minimum(bi,si,out=bi,where=valid)
    np.minimum(bj,sj,out=bj,where=valid)
  assert 0<=int(best.min())<=int(best.max())<=cap
  if proof:proof(ps0,best)
  known+=best
 assert int(known.min())>=0 and int(known.max())<=cap
 return np.maximum(0,known-raw)

def raise92(data,plan,ext,L,tab,rows,raw,cap,proof=None):
 gs,w,js,axes,subs=data
 R,E,Z,Q=tab
 assert sum(w)>0 and max(r[0].bit_length()for r in ext)<256
 assert len(rows)==len(plan)==len(raw)==len(gs)
 top=top92(ext,L)
 h=hashlib.sha256()
 affected=total=maxd=changed=0
 for g,(u,c,V) in enumerate(gs):
  cb=(lambda ps,best:proof(g,ps,best))if proof else None
  inc=gain92(u,c,axes[g],plan[g],w,L,raw[g],Z,Q,top,cap,cb)
  assert inc.min()>=0 and int(inc.max())<=cap and cap*len(inc)<1<<63
  h.update(inc.astype('<u8',copy=False).tobytes())
  if not inc.any():continue
  affected+=int(np.count_nonzero(inc));changed+=1
  total+=int(inc.sum());maxd=max(maxd,int(inc.max()))
  # Warm start by ADDITION of raw increment, preserving all old messages.
  z=rows[g]+inc
  assert z.min()>=0 and z.max()<=cap
  rows[g]=z.astype(np.int32)if z.max()<1<<31 else z
 return [affected,total,maxd,changed,h.hexdigest()]

def tiny92():
 rnd=random.Random(92);counts=Counter();log=[]
 def index(t,F,L):
  h=0
  for i in F:h=h*L+t[i]
  return h
 for trial in range(19):
  k=4+trial%2;L=2+trial%3
  # Several ties, a zero-mass symbol, repeated context, final-only history.
  U=[bytes([0,0,0,1+q%(k-1)])for q in range(2*k)]
  U.extend(bytes(rnd.choices(range(k),k=rnd.randint(1,5)))for _ in range(7))
  if trial==0:U=[bytes([0,0,1]),bytes([0,0,2])]
  if trial==1:U.extend(bytes([i,j,l])for i,j,l in product(range(k),repeat=3))
  tr=[bytes(rnd.choices(range(L),k=rnd.randint(1,6)))for _ in range(10)] if trial>3 else [bytes([i])for i in range(L)]
  ext=external78(tr,L);tab=tables86(ext,L,k)
  p,data=meta86(U,k,L)
  gs,w,js,axes,subs=data
  plan,m=design92(gs,axes,L)
  rows,axes2,_,cap=augment86((gs,w,ext,L),js,tab)
  assert axes2==axes
  raw=[r.copy()for r in rows]
  original={}; target={};reference={}
  def cost(t):
   return sum(int(a[index(t,F,L)])for a,F in zip(rows,axes))
  for t in product(range(L),repeat=k):
   true=Fraction(1);lower=0
   for g,((u,c,V),F,parts)in enumerate(zip(gs,axes,plan)):
    idx=index(t,F,L);r=ext[fid78(u,k,L,t)]
    full=[sum(w[i]for i,x in enumerate(t)if x==y)for y in range(L)]
    fixed=[sum(w[i]for i in F if t[i]==y)for y in range(L)]
    z=c[-1]*floor78(r[0],r[-1])
    true*=Fraction(r[0],r[-1])**c[-1]
    for i,h in enumerate(c[:-1]):
     if h:
      true*=Fraction(r[0]*full[t[i]],r[t[i]+1]*w[i])**h
      if i in F:z+=h*(floor78(r[0],r[t[i]+1])+floor78(fixed[t[i]],w[i]))
    if parts:reference[g,None,idx]=z
    for pair in parts:
     opts=[]
     for yy in product(range(L),repeat=len(pair)):
      v=0
      for i,x in zip(pair,yy):
       l=fixed[x]+sum(w[j]for j,y in zip(pair,yy)if y==x)
       v+=c[i]*(floor78(r[0],r[x+1])+floor78(l,w[i]))
      opts.append(v)
      counts['same'if len(pair)==2 and len(set(yy))==1 else 'distinct'if len(pair)==2 else 'single']+=1
     b=min(opts);z+=b
     reference[g,tuple(pair),idx]=b
     counts['tied']+=int(opts.count(b)>1)
    if not parts:assert z<=raw[g][idx]
    lower+=max(z,int(raw[g][idx]))
   original[t]=cost(t);target[t]=lower
   assert original[t]<=lower<=floor78(true.numerator,true.denominator)
   counts['full']+=1
  def step_before(*_):assert all(cost(t)==x for t,x in original.items())
  def step_after(*_):assert all(cost(t)==x for t,x in target.items())
  def proof(g,ps,b):
   item=tuple(ps)if ps else None
   for idx,z in enumerate(b):assert int(z)==reference.pop((g,item,idx))
   counts['cells']+=len(b)
  old=sweep84(rows,axes,subs,cap,L,2,step_before)
  inc=raise92(data,plan,ext,L,tab,rows,raw,cap,proof)
  assert not reference
  step_after()
  new=sweep84(rows,axes,subs,cap,L,2,step_after)
  assert old[-1]<=new[0]<=new[-1]<=min(target.values())
  counts['changed']+=inc[0];log.append([old,inc,new])
 assert min(counts[k]for k in ('same','distinct','single','tied','changed'))>0
 return [dict(counts),fp(log)]

def gains94(u,c,V,F,ps,w,L,raw,Z,Q,top,cap,selected):
 # Vector r is ordered as F, final axis varying fastest. Fixed variables
 # sharing an image are counted once each, even if not a follower.
 assert selected and ps
 k=len(w); n=L**len(F); assert n==len(raw) and len(F)<=4
 ar=np.arange(n,dtype=np.int64)
 X=[ar//(L**(len(F)-1-p))%L for p in range(len(F))]
 ids=np.zeros_like(ar)
 for t in u:
  if t!=k+1:ids=ids*L+1+X[F.index(t)]
 assert ids.max()<len(Q)
 mass=[sum(w[h]for t,h in enumerate(F)if m>>t&1)for m in range(1<<len(F))]
 known=c[-1]*Z[ids]
 # Each column is (letter cost, set of fixed variables there, active bit).
 cols=[]
 for p,i in enumerate(F):
  x=X[p];a=Q[ids,x]
  m=np.zeros(n,dtype=np.uint8)
  for t,y in enumerate(X):m|=(x==y).astype(np.uint8)<<t
  if c[i]:
   lut=np.array([floor78(z,w[i]) if b>>p&1 else 0 for b,z in enumerate(mass)],dtype=np.int64)
   known+=c[i]*(a+lut[m])
  cols.append((a,m,(m&((1<<p)-1))==0))
 # Only two as-yet empty images need to be retained: no residual
 # group can occupy more. Among equal weights retain smaller label first.
 nxt=np.zeros(n,dtype=np.uint8)
 free=[np.zeros_like(ar),np.zeros_like(ar)]
 for rank in range(min(L,len(F)+2)):
  x=top[ids,rank];yes=nxt<2
  for y in X:yes&=x!=y
  for j in (0,1):np.copyto(free[j],x,where=yes&(nxt==j))
  nxt+=yes
 for z,x in enumerate(free):cols.append((Q[ids,x],0,nxt>z))
 # Infinity sentinel: twice this plus any actual cost fits int64.
 inf=1<<57
 assert cap<1<<55 and all(w[i]>0 for ps0 in ps for i in ps0)
 assert max(mass)<=sum(w) and sum(c)<1000001
 D={}
 for ps0 in ps:
  def penalty(i,added):
   return np.asarray([floor78(z+added,w[i]) for z in mass],dtype=np.int64)
  i=ps0[0];x=penalty(i,w[i])
  best=np.full(n,inf,dtype=np.int64)
  if len(ps0)==1:
   for q,m,valid in cols:np.minimum(best,c[i]*(q+x[m]),out=best,where=valid)
  else:
   j=ps0[1]
   y=penalty(j,w[j])
   comb=c[i]*penalty(i,w[i]+w[j])+c[j]*penalty(j,w[i]+w[j])
   # bi,bj are single minima over previously visited, DISTINCT columns.
   bi=best.copy();bj=best.copy()
   for q,m,valid in cols:
    si=c[i]*(q+x[m]);sj=c[j]*(q+y[m])
    both=(c[i]+c[j])*q+comb[m]
    mix=np.minimum(si+bj,sj+bi)
    np.minimum(best,np.minimum(mix,both),out=best,where=valid)
    np.minimum(bi,si,out=bi,where=valid)
    np.minimum(bj,sj,out=bj,where=valid)
  assert 0<=int(best.min())<=int(best.max())<=cap
  if len(ps0)==1:
   if i in selected:D[i]=best
  else:
   if i in selected:D[i]=best-bj
   if j in selected:D[j]=best-bi
  known+=best
 assert int(known.min())>=0 and int(known.max())<=cap
 slack=np.maximum(raw-known,0)
 count=L**len(V)
 step=n//count
 subids=ids[::step]
 # Sane mass table for all possible images with only V fixed.
 cost=Q[subids]
 used=np.zeros((count,L),dtype=np.uint8)
 for b,d in enumerate(V):used[np.arange(count),X[b][::step]]|=1<<b
 assert set(D)==set(selected)
 for i in sorted(D):
  assert i not in F
  theta=(slack+D[i]).reshape(count,step).max(axis=1)
  assert theta.min()>=0
  lut=np.array([floor78(z+w[i],w[i])for z in mass[:1<<len(V)]],dtype=np.int64)
  penalty=np.maximum(c[i]*(cost+lut[used])-theta[:,None],0)
  order=V+(i,)
  S=tuple(sorted(order))
  canon=np.ascontiguousarray(penalty.reshape((L,)*len(S)).transpose(*(order.index(v)for v in S)))
  yield i,S,canon


def select94(data,plan,L,budget=43869696,limit=131609088):
 gs,w,js,axes,subs=data
 old={}
 for g,F in enumerate(axes):old.setdefault(tuple(sorted(F)),g)
 options=defaultdict(list);mass=Counter()
 for g,((u,c,V),parts)in enumerate(zip(gs,plan,strict=True)):
  for i in sorted(chain.from_iterable(parts)):
   S=tuple(sorted(V+(i,)))
   options[S].append((g,i));mass[S]+=c[i]
 cost=gen=0;chosen={}
 for S in sorted(options,key=lambda s:(s not in old,len(s),-mass[s],s)):
  add=0 if S in old else L**len(S)
  n=L**len(S)*len(options[S])
  if cost+add>budget or gen+n>limit:continue
  cost+=add;gen+=n
  chosen[S]=options[S]
 newaxes=axes[:];dest={};selected=defaultdict(set);ledger=[]
 for S,ls in sorted(chosen.items()):
  if S in old:dest[S]=old[S]
  else:
   dest[S]=len(newaxes);newaxes.append(S)
  assert ls==sorted(ls)
  for g,i in ls:
   assert i not in selected[g]
   selected[g].add(i)
  ledger.append([S,dest[S],ls])
 subsets=scopes84(newaxes)
 faces=[[len(t),sum(len(a)for f,a in t),sum(L**len(newaxes[g])for f,a in t for g in a),fp(t)]for t in subsets]
 entry=[len(options),sum(map(len,options.values())),len(ledger),len(newaxes)-len(axes),sum(map(len,selected.values())),sum(mass[s]for s in chosen),cost,gen,fp(ledger),fp(newaxes),faces]
 assert cost==sum(L**len(F)for F in newaxes[len(axes):])
 return entry,(selected,dest,newaxes,subsets)

def extend94(data,payload,plan,ext,L,tab,rows,raw,cap,proof=None):
 gs,w,js,axes,subs=data
 selected,dest,newaxes,subsets=payload
 top=top92(ext,L);Z,Q=tab[2:]
 assert len(rows)==len(axes)==len(raw)
 for f in newaxes[len(axes):]:rows.append(np.zeros(L**len(f),dtype=np.int32))
 sh=hashlib.sha256();n=total=peak=positive=0
 for g,indices in sorted(selected.items()):
  u,c,V=gs[g]
  seen=[]
  for i,S,d in gains94(u,c,V,axes[g],plan[g],w,L,raw[g],Z,Q,top,cap,indices):
   seen.append(i);sh.update(d.astype('<u8',copy=False).tobytes())
   if proof:proof(g,i,S,d)
   assert cap*d.size<1<<63 and d.min()>=0 and d.max()<=cap
   cnt=int(np.count_nonzero(d))
   if not cnt:continue
   n+=cnt;total+=int(d.sum());peak=max(peak,int(d.max()));positive+=1
   idx=dest[S];axis=newaxes[idx]
   assert S==tuple(sorted(axis))
   change=d.transpose(*(S.index(v)for v in axis)).ravel()
   val=rows[idx]+change
   assert val.min()>=0 and val.max()<=cap
   rows[idx]=val.astype(np.int32)if val.max()<1<<31 else val
  assert seen==sorted(indices)
 return [n,total,peak,positive,sh.hexdigest()]

def tests97():
 rnd=random.Random(95138);calls=Counter();logs=[]
 for a in range(21):
  k=5;L=2+a%2
  X=[bytes([3,2,i])for i in [0,0,1,0,1,2,3,4]]
  X+=[bytes([3,2,0,1]),bytes([2,0]),bytes([0])]
  X.extend(bytes(rnd.choices(range(k),k=rnd.randint(1,8)))for _ in range(10))
  tr=[bytes(rnd.choices(range(L),k=rnd.randint(1,6)))for _ in range(14)]
  ext=external78(tr,L);tab=tables86(ext,L,k)
  _,data=meta86(X,k,L);gs,w,js,axes,sub=data
  for g,((u,c,V),j)in enumerate(zip(gs,js)):
   if (g+a)%6==0:js[g]=-1;axes[g]=V
  sub=scopes84(axes);data=(gs,w,js,axes,sub)
  plan,_=design92(gs,axes,L)
  e,payload=select94(data,plan,L,1000000 if a%3 else 11,1000000 if a%3 else 36)
  sel,dest,newaxes,sub2=payload
  rows,axis2,_,cap=augment86((gs,w,ext,L),js,tab)
  assert axis2==axes
  raw=[r.copy()for r in rows]
  raise92(data,plan,ext,L,tab,rows,raw,cap)
  old=sweep84(rows,axes,sub,cap,L,0)
  theta={}
  for g,left in sel.items():
   u,c,V=gs[g];F=axes[g]
   calls['j'if F!=V else 'exact']+=1
   if not V:calls['empty']+=1
   for idx,vals in enumerate(product(range(L),repeat=len(F))):
    now=dict(zip(F,vals))
    q=ext[fid78(u,k,L,now)]
    def term(i,z,m):
     return c[i]*(floor78(q[0],q[1+z])+floor78(m,w[i]))
    W=[sum(w[i]for i in F if now[i]==z)for z in range(L)]
    b=c[-1]*floor78(q[0],q[-1])+sum(term(i,now[i],W[now[i]]) for i in F if c[i])
    pool={}
    for P in plan[g]:
     E=min(sum(term(i,z,W[z]+sum(w[j]for j,y in zip(P,ls)if y==z))for i,z in zip(P,ls))for ls in product(range(L),repeat=len(P)))
     b+=E
     for i in P:
      if i in left:
       mean=sum(min(term(j,z,W[z]+w[j])for z in range(L))for j in P if j!=i)
       pool[i]=E-mean
    a0=max(0,int(raw[g][idx])-b)
    for i,r in pool.items():
     tag=g,i,vals[:len(V)]
     theta[tag]=max(theta.get(tag,0),a0+r)
  def cell(g,i,axis,costs):
   u,c,V=gs[g]
   idx=dest[axis]
   if idx<len(gs)and newaxes[idx]!=axis:calls['transpose']+=1
   if idx>=len(gs):calls['new']+=1
   for ls in product(range(L),repeat=len(axis)):
    now=dict(zip(axis,ls));q=ext[fid78(u,k,L,now)];z=now[i]
    W=sum(w[v]for v in V if now[v]==z)
    expected=c[i]*(floor78(q[0],q[z+1])+floor78(W+w[i],w[i]))
    assert max(0,expected-theta[g,i,tuple(now[v]for v in V)])==int(costs[ls])
    calls['direct']+=1
  def energy(t,scopes):
   return sum(int(r.reshape((L,)*len(F))[tuple(t[i]for i in F)])for r,F in zip(rows,scopes,strict=True))
  space=list(product(range(L),repeat=k))
  orig=[energy(t,axes)for t in space]
  inc=extend94(data,payload,plan,ext,L,tab,rows,raw,cap,cell)
  target=[energy(t,newaxes)for t in space]
  if e[0]>e[2]:calls['budget']+=1
  for t,o,v in zip(space,orig,target):
   W=[sum(w[i]for i in range(k)if t[i]==z)for z in range(L)]
   upper=gain=0
   for g,(u,c,V)in enumerate(gs):
    q=ext[fid78(u,k,L,t)]
    def val(i,mass):
     return c[i]*(floor78(q[0],q[t[i]+1])+floor78(mass,w[i]))
    upper+=c[-1]*floor78(q[0],q[-1])+sum(val(i,W[t[i]])for i in range(k)if c[i])
    for P in plan[g]:
     hit=0
     for i in P:
      if i not in sel.get(g,()):continue
      m=w[i]+sum(w[j]for j in V if t[i]==t[j])
      x=max(0,val(i,m)-theta[g,i,tuple(t[l]for l in V)])
      hit+=int(x>0);gain+=x
     if hit==2:calls['both']+=1
   assert o+gain==v<=upper
   calls['assignments']+=1
  def check(*_):assert [energy(t,newaxes)for t in space]==target
  ctx=[r.copy() for r in rows]
  end=sweep84(rows,newaxes,sub2,cap,L,2,check)
  for d0 in (end[0]-1,end[0],end[1][0][-1]):
   gate=run97([r.copy()for r in ctx],newaxes,sub2,cap,L,d0)
   assert gate[2]<=min(target) and (len(gate[1])==16 or gate[2]>d0)
   assert all(a[-1]<=d0 for a in gate[1][:-1])
   if d0==end[0]-1:assert gate[1]==[]

  assert old[2]<=end[0]<=end[2]<=min(target)
  logs.append([e,old,inc,end])
 assert all(calls[n]for n in 'both budget new transpose empty j exact'.split())
 return [dict(calls),fp(logs),tiny92()]

ref97={"G":"f999432f266890eef0642e8ce0b76a4ca31be57ce6e7d83d2552c87726ce3bbb","I":"b94d7d461251b302b67f4eadff2a608caf7fccafb18d03711aad4b203f29f1a5","L":"84a00238b0c59c29d970c67cc9646496dd7348205a4fc074dd1214f487fdd0e9","M":"97021e369aee79891717257a1f0d4e5d9187846af4612633132229cb4355bbb5"}
meta97={"ITP+":"c558d395a408ac3b146f3382d5bb3d94f18583d338bcf004cadc1b8b8a1a486c","ITP-":"fd79481e55fb02d45364af6523498bd1692834e1ac6874160cf9019a6ab0bf41","RFP+":"ed964cd433bdd41eedccff9b10aaf68417d97b7459654737311b88e1006de95f","RFP-":"efea1d4da137058a16d4fa2eaeb1970c5189256a16ceff62f507696e65c0d02c","ZLP+":"711ca86a074c1c7b6fd744e040d4a1039b8352782752e9faec0ddd1c9957c167","ZLP-":"392c95d2915062ae0b2b1a9b019a547e9ae531b6cecb14166b4d402091f265ed"}
base97=json.loads('{"ITP+":[3682646222,3843222520,"5c759c40f266fdc0273e55ca604c26354f60331983fd33c42767ba7fccd26976",null],"ITP-":[3676080132,3806076327,"3d9235b15a8668b785c699397397cc31420d87c6b3a91b1b90c3b8b43d5eb916",null],"RFP+":[3782285032,3958403422,"9d6fab846c878af72e3e48a02fbbfd5fdea121940905bb449ef8d4fd8e21bd66",null],"RFP-":[3778228326,3911935120,"bc422a0ac02be7c4d585aef75f27b5935ff3117c4dbc55a8a34c8d28395a7581",null],"ZLP+":[3073645455,3193744074,"360814e1508a0b94adae0fc938c1b695a0702f5b2232311f2df72b630fcdcb37",null],"ZLP-":[3065128045,3154101277,"8b1c3618807c165954fe4750ce2f9c2c80eeeb4283f7e028c8c3dfe536332fea",null]}')
checks97=["GITP-","GRFP+","GRFP-","GZLP+","GZLP-","IITP+","IRFP+","IZLP+","LITP+","LITP-","LRFP+","LRFP-","LZLP+","LZLP-","MITP+","MITP-","MRFP+","MRFP-","MZLP+","MZLP-"]

def run97(rows,axes,slices,cap,L,D):
 b=minsum78(rows)
 a=sweep84(rows,axes,slices,cap,L,iterations=(0 if b>D else 16),stop=D)
 assert a[0]==b and (len(a[1])==16 or a[-1]>D)
 assert all(t[-1]<=D for t in a[1][:-1])
 return a
def exclude97(data,plan,extra,ext,L,tab,D):
 gs,w,js,axes,subs=data
 rows,A,_,cap=augment86((gs,w,ext,L),js,tab)
 assert axes==A
 raw=rows[:]
 b86=minsum78(rows)
 # Both operations replace, not mutate, any existing factor that changes.
 chg=raise92(data,plan,ext,L,tab,rows,raw,cap)
 b92=minsum78(rows)
 assert minsum78(raw)==b86
 added=extend94(data,extra,plan,ext,L,tab,rows,raw,cap)
 assert minsum78(raw)==b86
 del raw
 selected,dest,newaxes,slices=extra
 a=run97(rows,newaxes,slices,cap,L,D)
 assert b86<=b92<=a[0]
 return [b86,chg,b92,added+a+[D,a[-1]-D,a[-1]>D]]
def pre97():
 refs,_,tasks,p=prepare()
 assert fp(p)=='bf9abd0284dcffc39d978d5d4999f3ef8dcfe060b481bd1884cce76412271d6f'
 tab=bytes.maketrans(alphabet.encode('ascii'),bytes(range(26)))
 exts={r:external78([v.encode('ascii').translate(tab)for v in refs[r]],26)for r in refs}
 assert all(fp(x)==ref97[r]for r,x in exts.items())
 assert set(meta97)==set(base97)=={t[1:]for t in checks97} and len(checks97)==len(set(checks97))==20
 table={};runs={}
 for t in meta97:
  K,n,X,T,sets=tasks[t]
  p0,data=meta86(sets[1],len(K),26)
  assert fp(p0)==meta97[t]
  gs,w,js,axes,subs=data
  plan,desc=design92(gs,axes,26)
  more,extra=select94(data,plan,26)
  table[t]=[fp(p0),desc,more]
  runs[t]=data,plan,extra
 return table,runs,exts,tasks
def replay97(tasks):
 out={}
 for tag in meta97:
  K,n,X,T,sets=tasks[tag]
  vals=list(map(predict(T,len(K)+1),sets[1]))
  out[tag]=[sum(a for a,b in vals),sum(b for a,b in vals),fp(vals),None]
 assert out==base97
 return out
def main97():
 toy=tests97()
 pre,runs,exts,tasks=pre97()
 print(stable(pre),end='',flush=True)
 assert fp(pre)=='e23855ce4cb0336c54c7219276ba3814694fcafa7fbdc45095998248499a630d'
 d=replay97(tasks)
 print(stable(d),end='',flush=True)
 assert fp(d)=='f3baa5c96812c4556ef50226777276c3ca4ce5835a79cd298076095f0fb25d8f'
 assert replay97(tasks)==d
 m=max(sum(t>0 for t in c[:-1])for ((gs,*_),_,_)in runs.values()for u,c,V in gs)
 for r in sorted(exts):
  x=exts[r]
  assert fp(x)==ref97[r]
  tab=tables86(x,26,m)
  for tag in checks97:
   if tag[0]!=r:continue
   t=tag[1:]
   out=exclude97(*runs[t],x,26,tab,d[t][1])
   print(stable({tag:out}),end='',flush=True)
  del tab
main97()
