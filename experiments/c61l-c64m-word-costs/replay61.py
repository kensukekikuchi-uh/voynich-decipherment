"""C61-L: Description lengths against four references plus self. Offline replay."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 7:
    raise SystemExit('replay.py INPUTS PROMPTUARIUM_HTML TEXTGRID_TEI ALCORPUS_ZIP SERAPION_PDF COPIALE')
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

import random, numpy as np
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
def direct38(X,S,t):
 k=len(t)
 u=(0,)+tuple(i+1 for i in t);v=tuple(t)+(len(S)-1,)
 return sum(c*S[u[i]][v[j]]for i,row in enumerate(X)for j,c in enumerate(row))

def fee(n):
 f=[0]
 for v in range(1,n+1):f.append(f[-1]+pow(v,128).bit_length()-1)
 return np.array(f,np.int64)
def score(X,S,n,t,penalty):
 masses=[0]*(len(S)-1)
 for a,c in zip(t,n):masses[a]+=c
 return direct38(X,S,t)+sum(int(penalty[x])for x in n)-sum(int(penalty[v])for v in masses)
def solver(tag,X,S,n,restarts=64,check=False):
 k=len(n);q=len(S)-1; R=np.arange(restarts); pen=fee(sum(n))
 def array(v):return np.array(v,np.int64)
 raw=hashlib.shake_256(('C58G|'+tag).encode('ascii')).digest(restarts*k*(1+32*q))
 cut=restarts*k
 t=np.frombuffer(raw[:cut],dtype=np.uint8).astype(np.int64).reshape(restarts,k)%q
 jit=np.frombuffer(raw[cut:],dtype=np.uint8).reshape(32,k,restarts,q)
 Z=array(X);B=array(S)
 H=Z[1:,:k].copy()
 diagonal=H.diagonal().copy()
 np.fill_diagonal(H,0)
 s=B[1:,:q]
 V=(Z[0,:k,None]*B[0,None,:q]+Z[1:,k,None]*B[None,1:,q]+diagonal[:,None]*s.diagonal())
 m=np.zeros((restarts,q),np.int64)
 for i in range(k):m[R,t[:,i]]+=n[i]
 add=sum(int(pen[j]) for j in n)
 hist=[]
 def snap():
  pairs=s[t[:,:,None],t[:,None,:]]
  delta=np.sum(H[None,:,:]*pairs,axis=(1,2))+np.sum(V[np.arange(k)[None,:],t],axis=1)+add-pen[m].sum(axis=1)
  rows=list(zip(delta.tolist(),t.tolist()))
  if check:
   assert all(score(X,S,n,row,pen)==v for v,row in rows)
  hist.append(rows)
 snap()
 for epoch in range(48):
  for v in range(k):
   i=v if epoch%2==0 else k-1-v
   m[R,t[:,i]]-=n[i]
   out=np.einsum('i,rij->rj',H[i],s.T[t])
   into=np.einsum('i,rij->rj',H[:,i],s[t])
   result=out+into+V[i]+pen[m]-pen[m+n[i]]
   if check:
    for r,old in enumerate(t.tolist()):
     exact=array([score(X,S,n,old[:i]+[d]+old[i+1:],pen)for d in range(q)])
     assert np.all(exact-exact[0]==result[r]-result[r,0])
   if epoch<32: result+=jit[epoch,v].astype(np.int64)*((32-epoch)*8*n[i])//256
   t[:,i]=np.argmax(result,axis=1)
   m[R,t[:,i]]+=n[i]
  snap()
 best,bk=min(chain.from_iterable(hist),key=lambda item:(-item[0],item[1]))
 assert best==score(X,S,n,bk,pen)
 assert all(hist[i+1][j][0]>=hist[i][j][0] for i in range(32,48) for j in range(restarts))
 return bk,[best,len(set(bk)),fp(bk),fp(hist)]
def oracle(X,S,n,tag,R):
 q=len(S)-1;k=len(n)
 G=hashlib.shake_256(('C58G|'+tag).encode()).digest(R*k+32*R*k*q)
 A=[[G[r*k+i]%q for i in range(k)]for r in range(R)]
 f=fee(sum(n))
 def rows():return [[score(X,S,n,b,f),b.copy()]for b in A]
 hist=[rows()]
 for e in range(48):
  for v,i in enumerate(range(k)if e%2==0 else reversed(range(k))):
   for r,t in enumerate(A):
    lst=[]
    for d in range(q):
     x=t.copy();x[i]=d
     m=score(X,S,n,x,f)
     if e<32:m+=G[k*R+((e*k+v)*R+r)*q+d]*8*(32-e)*n[i]//256
     lst.append(m)
    t[i]=lst.index(max(lst))
  hist.append(rows())
 return fp(hist)
def toy():
 import itertools,math
 rng=random.Random(157)
 assert counts([(0,0,9,1),(2,), (9,9),(0,9)],(0,1,2))==[[2,0,1,0],[1,0,0,0],[0,0,0,1],[0,0,0,1]]
 trials=0
 for p,q in product(range(1,41),repeat=2):
  f=floor38(p,q); assert Fraction(2)**f<=Fraction(p,q)**64<Fraction(2)**(f+1)
  trials+=1
 for k,q in [(1,3),(3,2),(6,4),(4,4),(7,3)]:
  x=[[rng.randrange(10)for _ in range(k+1)]for _ in range(k+1)]
  x[0][-1]=0
  mat=latin38([[rng.randrange(100) for _ in range(q+1)]for _ in range(q+1)])
  n=[rng.randint(1,100) for _ in range(k)]
  t,row=solver('test',x,mat,n,4,True)
  assert row[-1]==oracle(x,mat,n,'test',4)
 assert witness([b'\0\0\0',b'\1\1\1',b'\0\0\1'],{b'aaa'},[0,0])==[3,1]
 assert witness([b'\0\0\0',b'\1\1\1',b'\0\0\1'],{b'aaa'},[0,1])==[1,1]
 return [trials,5,2]


def controls(X,kind,words):
 T=[]; Y=[]
 for j,w in enumerate(words):
  if not w:continue
  if kind=='A':raw=tuple(ord(c)-97 for c in w)
  else:
   raw=tuple(2*(ord(c)-97)+(hashlib.sha256(('C58B|%s|%d|%d'%(X,j,v)).encode('ascii')).digest()[0]&1)
    for v,c in enumerate(w))
  (Y if (j//256)%2 else T).append(raw)
 return T,Y
def manuscript():
 for e in FNS:
  u=[(int(H[p.split('.')[0]]['B'])%2,w)for part in src22(e,True)for p,w in part]
  for d in 'RGP':
   T=[substr38(w,d)for i,w in u if i]
   Y=[substr38(w,d)for i,w in u if not i]
   assert (len(T),len(Y))=={'ZL':(15174,13317),'IT':(17719,15664),'RF':(17171,15254)}[e]
   yield e+d+'+',T,Y
   yield e+d+'-',[w[::-1]for w in T],[w[::-1]for w in Y]
def table(t):
 return (bytes(97+x for x in t)+bytes(256-len(t)))
def witness(values,vocab,t):
 tbl=table(t);good=[z for v in values if (z:=v.translate(tbl))in vocab]
 return [len(good),len(set(good))]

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

bound=set("abcdefghijklmnopqrstuvwxyz")-set("dgjz")|{"ds","ft","gs","longs","zs"}
def segment(line):
 out=[];ok=False;seq=[]
 for tok in line.split():
  if tok in bound:
   if seq and ok:out.append(tuple(seq))
   seq=[];ok=True
  elif re.fullmatch('[a-z]+[.]{0,2}',tok):seq.append(tok)
  else:
   seq=[];ok=False
 return out


def ciphers():
 c=Path(sys.argv[6]).read_bytes()
 assert len(c)==242736 and h5(c)=='10a1d03ae1c85bf06ef1aa7c7ace604bb45e0011263b80b9a4b2333ec0c9f537'
 tb={}
 for x in c.decode("utf-8-sig").splitlines():
  k=x.strip()
  m=re.fullmatch(r'##\s*PAGE\s+(\d+)',k)
  if m:
   pg=int(m[1]);tb[pg]=[];continue
  if not k or k.startswith('#'):continue
  tb[pg].append(x)
 assert list(tb)==list(range(1,106)) and sum(map(len,tb.values()))==1769
 return tuple([w for p,lines in tb.items() if (p-1)%3==r for row in lines for w in segment(row)]for r in (1,2))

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
 targets={s+t:controls(s,t,v[2]) for s,v in D.items() for t in 'AB'}
 targets['C']=ciphers()
 targets.update({s:(T,Y) for s,T,Y in manuscript()})
 assert len(targets)==27 and set(refs)==set('MGLI')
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

def fit(models,tasks):
 keys={};tr={}
 for tag,(K,n,X,T,sets)in tasks.items():
  for j,S in models.items():
   keys[j+tag],tr[j+tag]=solver(tag,X,S,n)
 assert len(tr)==108
 return keys,tr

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

# Encode words as bytes(0 .. size-1); size is EOS. BOS is one beyond EOS.
# Compute the loss pair lazily for each queried context.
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

def codeword(n,t):
 mass=Counter()
 for x,v in zip(t,n):mass[x]+=v+1
 return [bits(v+1,mass[x]) for x,v in zip(t,n)]

def evaluate(poly,sets,n,t=None,truth=None):
 alias=[0]*len(n)if t is None else codeword(n,t)
 if t is not None:trans=bytes(t)+bytes(256-len(t))
 lookup={}
 out=[]
 for row in sets:
  costs=[]
  ok=0 if truth is not None else None
  for w in row:
   if w not in lookup:
    a,b=poly(w if t is None else w.translate(trans))
    fee0=sum(alias[x]for x in w)
    lookup[w]=(a+fee0,b+fee0)
   costs.append(lookup[w])
   if truth is not None:ok+=int(all(t[i]==truth[i] for i in w))
  out.append([sum(u for u,v in costs),sum(v for u,v in costs),fp(costs),ok])
 return out

def held(refs,tasks,keys):
 rows={};gold={}
 for ref,words in refs.items():
  poly=predict((bytes(ord(c)-97 for c in w)for w in words),26)
  for tag,(K,n,X,T,sets)in tasks.items():
   branch=ref+tag
   truth=None
   if len(tag)==2:
    truth=[i if tag.endswith('A') else i//2 for i in K]
    gold[branch]=sum(i==j for i,j in zip(keys[branch],truth))
   rows[branch]=evaluate(poly,sets,n,keys[branch],truth)
  del poly
 for tag,(K,n,X,T,sets)in tasks.items():
  rows['D'+tag]=evaluate(predict(T,len(K)+1),sets,n)
 assert len(gold)==32 and len(rows)==135
 return rows,gold

def gates(refs,tasks,keys,rows):
 win={}
 for tag,(_,_,_,_,sets) in tasks.items():
  delta=lambda typ,a,b,d: d*(rows[b+tag][typ][1]-rows[a+tag][typ][1])>=65536*sum(len(w)+1 for w in sets[typ])
  qualified=min(map(len,sets[1:]))>=100
  winners=[s for s in refs if qualified and all(delta(i,s,v,20)for i in (1,2) for v in refs if v!=s)]
  assert len(winners)<=1
  best=winners[0]if winners else None
  ext=bool(winners and all(delta(i,best,'D',50) for i in (1,2)))
  cal=None
  if len(tag)==2:cal=(best==tag[0]and 2*rows[best+tag][2][-1]>=len(sets[2]))
  if tag=='C':cal=best=='G'
  win[tag]=[best,ext,cal]
 allcal=all(test for best,ext,test in win.values() if test is not None)
 tests={}
 for d in ('R+','R-','G+','G-','P+','P-'):
  subjects=[e+d for e in FNS]
  for ref in refs:
   byEdition=[dict(zip(tasks[t][0],keys[ref+t])) for t in subjects]
   pairs=[]
   for a,b in itertools.combinations(byEdition,2):
    common=a.keys()&b.keys()
    pairs.append([len(common),sum(a[c]==b[c]for c in common)])
   good=[allcal,all(win[t][0]==ref and win[t][1]for t in subjects),
         all(m>=10 and 5*m>=4*k for k,m in pairs)]
   tests[ref+d]=[pairs,good,all(good)]
 return [win,allcal,tests]

def sanity():
 # Exact-power check: ceil(log2((b/a)**65536)) from the two integers.
 def direct(a,b):
  x,y=pow(a,65536),pow(b,65536)
  e=y.bit_length()-x.bit_length()
  return e+int(x<<e<y)
 cases=[(a,b)for b in range(1,11)for a in range(1,b+1)]
 cases.extend([(7,28),(5,1023),(7,1024),(11,12345)])
 for a,b in cases:assert bits(a,b)==direct(a,b)
 for k in (80,200,600):
  assert bits(1<<k,(1<<k)+1)==1 and bits((1<<k)-1,1<<k)==1
  assert bits(1<<k,(1<<(k+1))-1)==65536
  assert bits(1<<k,(1<<(k+1))+1)==65537
 # Exhaustively compare interpolated loss against a fraction oracle.
 T=[b'\x00\x01',b'\x01',b'\x02',b'\x00\x01'];m=3
 W=[bytes(i) for k in range(5) for i in product(range(m),repeat=k)]
 seqs=[[4]*3+list(w)+[3] for w in T]
 poly=predict(T,m)
 for w in W:
  zz=[4]*3+list(w)+[3];v=[0,0]
  for i in range(3,len(zz)):
   for d in range(4):
    observations=[s[j]for s in seqs for j in range(3,len(s))if s[j-d:j]==zz[i-d:i]]
    f=Fraction(observations.count(zz[i])+1,len(observations)+4) if d==0 else (
      observations.count(zz[i])+8*f)/(len(observations)+8)
    if d in (1,3):v[d//2]+=bits(f.numerator,f.denominator)
  assert tuple(v)==poly(w)
 x,m=positions([(0,1,1,9,0),(1,)],[(0,1),(0,1),(0,), (1,9), (0,0)],2)
 K,n,_,T,sets=x
 assert K==[1,0] and T[0]==bytes([1,0,0,2,1]) and list(map(len,sets))==[4,3,2]
 assert sets[2]==[bytes([1,0]),bytes([1,1])]
 assert codeword(n,[1,1])==[bits(4,7),bits(3,7)] and codeword(n,[0,1])==[0,0]
 trial=evaluate(poly,sets,n,[1,1],[1,0])
 for ix,row in enumerate(sets):
  true=[]
  for w in row:
   l=sum(bits(n[c]+1,7) for c in w)
   true.append([v+l for v in poly(bytes([1]*len(w)))])
  assert fp(true)==trial[ix][2] and trial[ix][-1]==0
 return [len(cases)+12,len(W),len(sets),toy()]

def main():
 checks=sanity()
 refs,models,tasks,plan=prepare()
 print(stable(plan),end='',flush=True)
 _,tbl=fit(models,tasks)
 print(stable(tbl),end='',flush=True)
 keys,re=fit(dict(reversed(list(models.items()))),dict(reversed(list(tasks.items()))))
 assert re==tbl
 rows,gold=held(refs,tasks,keys)
 print(stable(rows),end='',flush=True)
 print(stable([gold,gates(refs,tasks,keys,rows),checks]),end='',flush=True)
main()
