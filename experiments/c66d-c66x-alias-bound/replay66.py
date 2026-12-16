"""C66-D: Simultaneous pair costs for one-letter assignments. Offline replay."""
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
def direct38(X,S,t):
 k=len(t)
 u=(0,)+tuple(i+1 for i in t);v=tuple(t)+(len(S)-1,)
 return sum(c*S[u[i]][v[j]]for i,row in enumerate(X)for j,c in enumerate(row))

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


# One common denominator per row. Column m denotes word-end. Row 0 denotes word-start.
def transitions(N):
 L=len(N)
 c=[sum(col) for col in zip(*N)]
 base=sum(c)+L
 Q=[([z*base + 8*(1+s) for z,s in zip(row,c)], (sum(row)+8)*base) for row in N]
 assert all(sum(w)==d and min(w)>0 for w,d in Q)
 return Q

def stamp(Q):
 def pair(a,b):
  g=math.gcd(a,b)
  return [a//g,b//g]
 return fp([[pair(n,d) for n in row] for row,d in Q])

def lower(a,b):
 v=bits(a,b)
 return v if a<<(v>>16)==b else v-1

# Sorted positive counts c, reference letter masses q sorted descending,
# possibly with zeros appended. Denominator is irrelevant to the pool ratios.
def pool(c,q):
 k=len(c);assert len(q)==k
 if k==0:return []
 groups=[]
 for i in range(k):
  group=[i,i+1,c[i],q[i]]
  while groups and groups[-1][2]*group[3]<=group[2]*groups[-1][3]:
   lo,hi,C,R=groups.pop()
   group[0]=lo;group[2]+=C;group[3]+=R
  groups.append(group)
 # Verify all KKT certificates in integer arithmetic, accumulated mass measured
 # in units of reference numerator q. Positive counts force positive block mass.
 out=[]
 for g,(lo,hi,C,R) in enumerate(groups):
  assert C>0 and R>0 and (not g or C*groups[g-1][3]<=R*groups[g-1][2])
  a=b=0
  for i in range(lo,hi):
   a+=c[i];b+=q[i]
   assert a*R<=b*C
   out.append((c[i]*R,C))
  assert a==C and b==R
 return groups

def measured(H,Q,t,n=None):
 # Same term-wise ceilings as C61, via squared counts rather than a word stream.
 tag=[0]+[d+1 for d in t]
 v=t+[len(Q)-1]
 alias=codeword(n,t) if n is not None else [0]*len(t)
 alias=alias+[0]
 ans=0
 for s,h in enumerate(H):
  row,d=Q[tag[s]]
  ans+=sum(z*(bits(row[v[i]],d)+alias[i])for i,z in enumerate(h)if z)
 return ans

def setup():
 refs,models,tasks,p=prepare()
 assert fp(p)=='eb41b87e097c1b20537e62a4e139d586469e3a146608ea4da60d84d0d6ce1123'
 info={'source':{},'target':{}}
 Qs={}
 for r,ws in refs.items():
  Qs[r]=transitions(counts(ws,alphabet))
  info['source'][r]=stamp(Qs[r])
 rows={}
 for k,(K,n,X,T,sets) in tasks.items():
  B=[counts(y,range(len(K))) for y in sets]
  rows[k]=(K,n,T,sets,B)
  info['target'][k]=[[sum(map(sum,H)),fp(H)]for H in B]
  assert [r[0]for r in info['target'][k]]==[r[1] for r in p['target'][k][8:]]
 return p,info,Qs,rows


import numpy as np

def lookup():
 s=sum(Fraction(2,(2*n+1)*3**(2*n+1)) for n in range(18))
 tail=Fraction(2,37*3**37)*Fraction(9,8)
 assert Fraction(1442695,10**6)<1/(s+tail) and 1/s<Fraction(1442696,10**6)
 vals=[None]
 for g in range(1,16385):
  lg=lower(g,1024)if g<=1024 else -bits(1024,g)
  L=1442695 if g>=1024 else 1442696
  vals.append(max(0,lg+64*(g-1024)*L//1000000))
 assert vals[1024]==0 and vals[512]==65536+(-32768*1442696)//1000000
 return vals

PHI=lookup()
def factors(H,Q,n):
 k=len(n);d=len(Q)-1
 w=[x+1 for x in n];N=sum(w)
 a0=A=0
 U=[[0]*d for _ in range(k)]
 # Python integers until all factors have been range checked.
 V=[[[[0]*d for _ in range(d)] for j in range(i+1,k)]for i in range(k)]
 for I,row in enumerate(H):
  i=I-1
  order=sorted((j for j,x in enumerate(row[:-1])if x),key=lambda j:-row[j])
  counts=[row[j]for j in order]
  base=[]
  for R in (range(1,d+1) if I else (0,)):
   r=R-1
   values,D=Q[R]
   q=(sorted(values[:-1],reverse=True)+[0]*k)[:len(order)]
   groups=pool(counts,q)
   B=row[-1]*bits(values[-1],D)
   for ix,(start,stop,C,T) in enumerate(groups):
    a,b=groups[ix+1][2:] if ix+1<len(groups)else (0,1)
    slope=(C*b-a*T)*1442695*65536
    assert slope>0
    mass=T*b*1000000
    low=q[stop-1]
    for ixj in range(start,stop):
     j=order[ixj];c=row[j]
     B+=c*lower(c*T,C*D)
     for t in ([r] if i==j else range(d)):
      m=w[j]+(w[i] if i>=0 and i!=j and r==t else 0)
      M=N-(w[i] if i>=0 and t!=r else 0)
      assert 0<m<=M
      num=values[t]*w[j]
      z=num*C*1024
      l=z//(c*T*M)
      u=-(-z//(c*T*m))
      g=min(16384,max(l,min(u,1024)))
      add=c*PHI[g]+slope*max(0,low*m-num)//(mass*m)
      if i<0 or i==j:U[j][t]+=add
      elif i<j:V[i][j-i-1][r][t]+=add
      else:V[j][i-j-1][t][r]+=add
   if i<0:a0=B
   else:U[i][r]+=B
   base.append(B)
  A+=min(base)
 return A,a0,U,[v for block in V for v in block]

def diffusion(a0,U,V,test=False,steps=8):
 k=len(U);d=len(U[0]); edges=[(i,j)for i in range(k) for j in range(i+1,k)]
 # Each assignment cost is below this bound and is unchanged by every update.
 # Nonnegative affected factors and local row sums are bounded by it too.
 bound=a0+sum(map(max,U))+sum(max(map(max,r))for r in V)
 assert 0<=bound<2**61 and len(edges)==len(V)
 u=np.array(U,dtype=np.int64);v=np.zeros((k,k,d,d),dtype=np.int64)
 for (i,j),mat in zip(edges,V):
  v[i,j]=np.array(mat,dtype=np.int64)
  v[j,i]=v[i,j].T
 def estimate():
  assert int(u.min())>=0 and int(v.min())>=0
  assert np.array_equal(v,v.transpose(1,0,3,2))
  assert not np.any(v[np.arange(k),np.arange(k)])
  return int(a0+u.min(axis=1).sum()+v.min(axis=(2,3)).sum()//2)
 def values():
  return [int(a0+sum(u[i,s]for i,s in enumerate(t))+
              sum(v[i,j,t[i],t[j]]for i,j in edges))for t in product(range(d),repeat=k)]
 history=[estimate()]
 if test:initial=values()
 for e in range(steps):
  for i in (range(k)if e%2==0 else reversed(range(k))):
   mins=v[i].min(axis=2)
   total=u[i]+mins.sum(axis=0)
   floor=total//k
   shift=floor[None,:]-mins
   shift[i]=0
   u[i]-=shift.sum(axis=0)
   v[i]+=shift[:,:,None]
   v[:,i]=v[i].transpose(0,2,1).copy()
   assert np.array_equal(u[i],total-(k-1)*floor)
   if test:assert values()==initial
  history.append(estimate())
 if test:assert max(history)<=min(initial)
 return history

def trial(H,Q,n,key=None,small=False):
 k=len(n);d=len(Q)-1
 A,z,u,v=factors(H,Q,n)
 proof=diffusion(z,u,v,small)
 assert proof[0]>=A
 best=max(proof)
 if small:
  pairs=[(i,j)for i in range(k)for j in range(i+1,k)]
  for t in product(range(d),repeat=k):
   y=z+sum(row[t[i]]for i,row in enumerate(u))+sum(mat[t[i]][t[j]]for (i,j),mat in zip(pairs,v))
   assert A<=best<=y<=measured(H,Q,list(t),n)
 b=None if key is None else measured(H,Q,key,n)
 assert b is None or b>=best
 return [A,z,fp(u),fp(v),proof,best,b]

def tests():
 seed=random.Random(66017); cases=maps=0
 for d in range(1,5):
  for k in range(1,6):
   for h in range(5):
    n=[1+(i%2) if h<2 else seed.randint(1,40) for i in range(k)]
    X=[[seed.randrange(10)if h else 0 for j in range(d+1)]for i in range(d+1)]
    H=[[seed.randrange(18)if h>=2 else h for j in range(k+1)]for i in range(k+1)]
    H[0][-1]=0;H[-1]=[0]*k+[1]
    trial(H,transitions(X),n,small=True)
    cases+=1;maps+=d**k
 for i in range(100):assert lower(1,1<<i)==bits(1,1<<i)==i*65536
 assert pool([3,2,1],[30,20,10])==[[0,3,6,60]]
 assert pool([2,1,1],[8,0,0])==[[0,3,4,8]]
 return [cases,maps,100,2,fp(PHI)]

def scan(Qs,rows):
 output={}
 for tag,(K,n,T,sets,Hlist) in rows.items():
  D=transitions(counts(T,range(len(K)+1)))
  keys=list(range(len(K)))
  truth=[j if tag[1]=='A'else j//2 for j in K] if len(tag)==2 else None
  for r,Q in Qs.items():
   if truth is not None and r!=tag[0]:continue
   results=[]
   for H in Hlist[1:]:
    a,z,s1,s2,B,best,b=trial(H,Q,n,truth)
    c=measured(H,D,keys)
    results.append([sum(map(sum,H)),c,a,z,s1,s2,B,best,best>c,b])
   output[r+tag]=results
 assert len(output)==84
 return output


def condition(z,u,v,g):
 k=len(u);d=len(u[0])
 return (z+u[0][g],[[a+b for a,b in zip(r,v[j][g])]for j,r in enumerate(u[1:])],v[k-1:])

def scalar(z,u,v,steps):
 k=len(u);d=len(u[0])
 a=[x[:]for x in u];cost={}
 for (i,j),w in zip(itertools.combinations(range(k),2),v):
  for r,s in product(range(d),repeat=2):cost[i,j,r,s]=cost[j,i,s,r]=w[r][s]
 def bound():
  return z+sum(min(x)for x in a)+sum(min(cost[i,j,r,s]for r,s in product(range(d),repeat=2))for i,j in itertools.combinations(range(k),2))
 hist=[bound()]
 for e in range(steps):
  for i in (range(k)if e%2==0 else reversed(range(k))):
   for r in range(d):
    m={j:min(cost[i,j,r,s]for s in range(d))for j in range(k)if i!=j}
    b=a[i][r]+sum(m.values())
    a[i][r]=b-(k-1)*(b//k)
    for j,t in m.items():
     for s in range(d):
      new=cost[i,j,r,s]-t+b//k
      cost[i,j,r,s]=cost[j,i,s,r]=new
  hist.append(bound())
 return hist

def testX():
 rng=random.Random(66128);cov=small=0
 for k in range(2,6):
  for d in range(1,5):
   V=[[rng.randint(0,30)for j in range(d+1)]for i in range(d+1)]
   H=[[rng.randint(0,7)for j in range(k+1)]for i in range(k+1)]
   _,z,u,v=factors(H,transitions(V),list(range(1,k+1)))
   def f(z,u,v,t):
    return z+sum(a[r]for a,r in zip(u,t))+sum(y[t[i]][t[j]]for (i,j),y in zip(itertools.combinations(range(len(u)),2),v))
   for g in range(d):
    a=condition(z,u,v,g)
    for t in product(range(d),repeat=k-1):
     assert f(*a,t)==f(z,u,v,(g,)+t)
     cov+=1
    assert scalar(*a,128)==diffusion(*a,steps=128)
    small+=1
 return [cov,small]

def prior66(Qs,rows):
 K,n,T,sets,L=rows['ITP+']
 Q=Qs['I']
 D=transitions(counts(T,range(len(K)+1)))
 data=[];ready=[]
 for H in L[1:]:
  A,z,u,v=factors(H,Q,n)
  B=diffusion(z,u,v)
  c=measured(H,D,list(range(len(K))))
  data.append([sum(map(sum,H)),c,A,z,fp(u),fp(v),B,max(B),max(B)>c,None])
  ready.append((c,z,u,v,B))
 assert fp(data)=='d630ebd2525e6159518f70457f5f3528df68ad1923239d2ed7af4e74d3ed0c6c'
 return fp(data),ready

def extra(ready):
 answer=[]
 for c,z,u,v,b in ready:
  full=diffusion(z,u,v,steps=128)
  assert full[:9]==b
  best=max(full)
  sub=[]
  if best<=c:
   sub=[diffusion(*condition(z,u,v,g),steps=128)for g in range(len(u[0]))]
   best=max(best,min(map(max,sub)))
  answer.append([c,full,sub,best,best>c])
 return answer

def main():
 checks=tests()
 p,info,Qs,rows=setup()
 assert fp(info)=='71a3dd093c815bb2b2226998e213291867a220555d7392cc44adcd53b432315d'
 core=[fp(p),fp(info),{tag:fp(obj[1])for tag,obj in rows.items()},checks]
 print(stable(core),end='',flush=True)
 report=scan(Qs,rows)
 print(stable(report),end='',flush=True)
 assert fp(report)=='bce0a3cb1aea70ce604664dad11b4d5678a704336ad2f2340ad0d224c20f78e4'
 prior,ready=prior66(Qs,rows)
 assert fp(report['IITP+'])==prior
 plan=[fp(core),prior,testX()]
 print(stable(plan),end='',flush=True)
 print(stable(extra(ready)),end='',flush=True)
main()
