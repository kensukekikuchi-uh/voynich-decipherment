"""Cipher calibration: medical Latin and two vernacular Italian texts; read-only, offline."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 6:
    raise SystemExit('replay.py INPUTS MACER_JSON ALCORPUS_ZIP LEMME_PDF INGIANNI_PDF')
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

def load22():
    path = Path(sys.argv[3])
    assert h5(path.read_bytes()) == '6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
    with zipfile.ZipFile(path) as ip:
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

def mac22():
    b = Path(sys.argv[2]).read_bytes()
    assert h5(b) == '652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6'
    ct = [re.findall('[a-z]+', ''.join((c for c in ud.normalize('NFD', u['text'].split('About this digital edition')[0].lower()) if not ud.combining(c))).replace('v', 'u').replace('j', 'i')) for u in json.loads(b)['chapters']]
    assert h5(stable([''.join(t) for t in ct])) == 'b19fd46fc3c29eacd9aa444d280bcac1ebc2aafdddfdf6196d5a88c575ace81e'
    return ct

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

def letters(w):
    return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|[a-z]', w))
H = {}
for ln in (R / 'ZL3b-n.txt').read_text().splitlines():
    a = re.match('^<(f\\d+[rv]\\d*)>\\s+<!', ln)
    if a:
        H[a[1]] = dict(re.findall('\\$(\\w)=([\\w?@]+)', ln))
def nor38(s):
 z=''.join(c for c in ud.normalize('NFKD',s)if not ud.combining(c)).replace('v','u').replace('j','i').replace('æ','ae').replace('œ','oe')
 if re.fullmatch('[a-z]+',z):return z
 return None
import itertools
from fractions import Fraction
from functools import lru_cache
import numpy as np
L38='abcdefghiklmnopqrstuwxyz'
def substr38(w,d):
 if d=='R':return tuple(w)
 if d=='G':return letters(w)
 if d=='P':return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|iiin|iin|in|eee|ee|[a-z]',w))
 raise ValueError
def mat38(txt,K):
 m=len(K);i={c:j for j,c in enumerate(K)}
 tab=[[0]*(m+1)for _ in range(m+1)]
 for y in txt:
  assert y and all(x not in ('^','$')for x in y)
  a=0
  for x in y:
   b=i.get(x)
   if a is not None and b is not None:tab[a][b]+=1
   a=b+1 if b is not None else None
  if a is not None:tab[a][m]+=1
 return tab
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
def make38():
 m=mac22();a=load22()
 assert h5(stable(m))=='5e8520094184b1effbdfcb99eae53f70da26dc7f3a61c952980fd178de9ee86d'
 assert h5(stable(a))=='c07e55b0895a81ee6d3a66544b2573957b528bd6fa37718abdc15721a42e4bc8'
 a=[[nor38(t)for t in z]for z in a]
 assert h5(stable(a))=='e8a9f6cb93d616bb049025c5c4c571250c3af1b85470174688eb650ecac75021'
 L=set(L38);assert all(set(t)<=L for z in m+a for t in z if t)
 N=mat38((w for z in a[:3]for w in z if w),L38)
 S=latin38(N)
 return m,a,N,S
def targets38(m,a):
 C={c:chr(97+(7*i+3)%24) for i,c in enumerate(L38)}
 encrypt=lambda t:tuple(C[x]for x in t)
 for k,u in [('M',[(j%2,encrypt(w)) for j,x in enumerate(m)for w in x]),('A5',[(i//256%2,encrypt(w))for i,w in enumerate(a[4])if w])]:
  yield k,[y for i,y in u if i==0],[y for i,y in u if i==1]
 for e in FNS:
  u=[(int(H[p.split('.')[0]]['B'])%2,w)for b in src22(e,True)for p,w in b]
  assert len(u)=={'ZL':28491,'IT':33383,'RF':32425}[e]
  for d in 'RGP':
   T=[substr38(w,d)for i,w in u if i]
   Y=[substr38(w,d)for i,w in u if not i]
   yield e+d+'+',T,Y
   yield e+d+'-',[w[::-1]for w in T],[w[::-1]for w in Y]
def extract38(T,Y):
 f=Counter(x for w in T for x in w)
 K=sorted(f,key=lambda c:(-f[c],c))[:10]
 assert len(K)==len(set(K))==10
 X=mat38(T,K)
 Z=sorted(set(Y)-set(T))
 S=set(K);h=[w for w in Z if len(w)>=3 and set(w)<=S]
 result=[len(T),len(Y),len(Z),len(h),h5(stable(T)),h5(stable(Y)),h5(stable(K)),h5(stable(X)),sum(sum(x)for x in X)]
 return K,X,h,result
def pre38(m,a,N,S):
 return {'recipe':[h5(stable(N)),h5(stable(S))],'inputs':{k:extract38(T,Y)[3]for k,T,Y in targets38(m,a)}}
def direct38(X,S,t):
 k=len(t)
 u=(0,)+tuple(i+1 for i in t);v=tuple(t)+(len(S)-1,)
 return sum(c*S[u[i]][v[j]]for i,row in enumerate(X)for j,c in enumerate(row))
def decomp38(X,S,order,cycles=22):
 k,q=len(X)-1,len(S)-1
 assert 1<=k<=q and X[0][k]==0
 B=np.asarray(S,dtype=np.int64)
 root=B[1:,:q]
 V=np.asarray([X[0][i]*B[0,:q]+X[i+1][k]*B[1:,q]+X[i+1][i]*np.diag(root)for i in order])
 P={}
 for ia,i in enumerate(order):
  for ja,j in enumerate(order):
   if ia>=ja:continue
   mat=X[i+1][j]*root+X[j+1][i]*root.T
   if X[i+1][j]+X[j+1][i]==0:continue
   assert int(np.abs(mat).max())<10**10
   np.fill_diagonal(mat,-10**12)
   P[ia,ja]=mat
 # Dual decomposition: preserve the exact score of every injective assignment.
 # Equalize each unary and each pair max-marginal by integer transfers only.
 if q>1:
  for _ in range(cycles):
   for (i,j),W in P.items():
    a=(W.max(axis=1)-V[i])//2
    V[i]+=a;W-=a[:,None]
    b=(W.max(axis=0)-V[j])//2
    V[j]+=b;W-=b[None,:]
 J=[np.zeros((q,k-i-1,q),dtype=np.int64)for i in range(k)]
 for (i,j),W in P.items():
  # Bring each residual <=0, leaving at least one tight alternative per row/column.
  c=W.max(axis=1);V[i]+=c;W-=c[:,None]
  d=W.max(axis=0);V[j]+=d;W-=d[None,:]
  assert W.max()==0
  J[i][:,j-i-1,:]=W
 assert int(np.abs(V).max())<10**11
 for A in J:
  assert (A.max(initial=0)<=0 and int(np.abs(A).max(initial=0))<10**13)
  A[np.arange(q),:,np.arange(q)]=-10**13
 return V,J
def order38(X):
 k=len(X)-1
 def pair(i,j):return X[i+1][j]+X[j+1][i]
 o=[]
 while len(o)<k:
  def score(i):return 2*sum(pair(i,j)for j in o)+sum(pair(i,j) for j in range(k) if i!=j)+X[i+1][i]+X[0][i]+X[i+1][k]
  o.append(max((i for i in range(k)if i not in o),key=lambda i:(score(i),-i)))
 return o
def solve38(X,S):
 k=len(X)-1;q=len(S)-1
 order=order38(X)
 inv=tuple(order.index(j)for j in range(k))
 V,J=decomp38(X,S,order)
 nodes=0;best=None;ties=[]
 def visit(pref,d,R,g):
  nonlocal ties,best,nodes
  nodes+=1
  if d==k-1:
   bound=int(R[0].max())+g
   if best is None or bound>best:best=bound;ties=[]
   if bound==best:
    for a in np.flatnonzero(R[0]==bound-g):
     sol=pref+(int(a),)
     z=tuple(sol[i]for i in inv)
     assert len(set(z))==k and direct38(X,S,z)==bound
     ties.append(z)
   return
  # All q next assignments in one batch. A reused output incurs >10^13 penalty.
  Q=J[d]+R[None,1:,:]
  G=R[0]+g
  bounds=Q.max(axis=2).sum(axis=1)+G
  for a in (-bounds).argsort():
   if best is not None and bounds[a]<best:break
   if int(a) in pref:continue
   visit(pref+(int(a),),d+1,Q[a],int(G[a]))
 visit((),0,V,0)
 assert ties and len(set(ties))==len(ties)
 return best,sorted(ties),nodes
def ord38():
 return [sorted(range(10),key=lambda i:(h5('C38L|'+str(r)+'|'+str(i)),i))for r in range(1,4096)]
def operate38(V,words,t,pp):
 app=bytes(range(len(t)))
 def evaluate(y):
  tab=bytes.maketrans(app,y)
  return sum(z.translate(tab) in V for z in words)
 obs=evaluate(t);rep=[evaluate(bytes(t[i]for i in p))for p in pp]
 return [obs,sum(rep),sum(z==obs for z in rep),sum(z>=obs for z in rep),h5(stable(rep))]
def apply38(V,K,ties,pp,h,truth=None):
 w=[bytes(K.index(y)for y in z)for z in h]
 rows=[]
 for t in ties:
  assert len(t)==len(K)==len(set(t))
  out=operate38(V,w,t.encode('ascii'),pp)
  if truth is None:out.extend((None,None))
  else:
   same=[truth[y]==x for y,x in zip(K,t)]
   out.extend((sum(same),sum(all(same[i]for i in z)for z in w)))
  rows.append(out)
 return rows
def toy38():
 import random
 outcomes=[]; nvisited=0
 for q in range(1,8):
  for k in range(1,q+1):
   for seed in range(6):
    r=random.Random(seed+7*q+31*k)
    X=[[r.randrange(1+seed)for _ in range(k+1)]for _ in range(k+1)]
    X[0][-1]=0
    S=[[-r.randrange(2+seed*seed)for _ in range(q+1)]for _ in range(q+1)]
    p,t,n=solve38(X,S)
    witness={a:direct38(X,S,a)for a in itertools.permutations(range(q),k)}
    nvisited+=len(witness)
    m=max(witness.values())
    assert p==m and t==[u for u,w in witness.items() if w==m]
    if k<=5:
     o=order38(X); V,J=decomp38(X,S,o)
     for a,w in witness.items():
      path=V.copy()
      g=0
      for d,i in enumerate(o):
       assert int(path.max(axis=1).sum())+g>=w
       g+=int(path[0,a[i]]);path=path[1:,:]+J[d][a[i],:,:]
      assert g==w
    outcomes.append([q,k,p,len(t)])
 assert floor38(1,2)==-64 and floor38(2,1)==64 and floor38(1,1)==0
 for a,b in itertools.product(range(1,50),repeat=2):
  assert floor38(a,b)==math.floor(64*math.log2(a/b))
 assert mat38(['za','bz'],'ab')==[[0,1,0],[0,0,1],[0,0,0]]
 assert mat38(['b','aa'],'ab')==[[1,1,0],[1,0,1],[0,0,1]]
 assert mat38(['abzaab'],'ab')==[[1,0,0],[1,2,0],[0,0,1]]
 assert substr38('ckhiiineesh','P')[::-1]==('sh','ee','iiin','ckh')
 assert substr38('kshee','G')==('k','sh','e','e')
 assert substr38('kshee','R')==tuple('kshee')
 T=[tuple('abbccccc'),tuple('abc')]
 V=mat38(T,'abc')
 S=latin38(V)
 X=mat38(T,'cab')
 score,ties,n=solve38(X,S);assert (2,0,1) in ties
 K,X,h,z=extract38([tuple('abcdefghija')],[tuple(t)for t in ['abcdefghija','abc','ab','aac','abc','klm','zxy']])
 assert h==[tuple('aac'),tuple('abc')] and z[:4]==[1,7,5,2]
 pp=[list(range(10)),list(range(9,-1,-1))]
 Q=apply38({b'aac',b'abc'},K,['abcdefghij'],pp,h,{c:c for c in K})
 assert Q[0][:4]==[2,2,1,1] and Q[0][-2:]==[10,2]
 return [len(outcomes),nvisited,h5(stable(outcomes)),score,len(ties),Q]

# Frozen text-layer intake shared by the two numerical implementations.
# C. Lemme ed., Quaderni Veneti 13 (2024), CC BY 4.0; M.E. Ingianni ed., Pluteus.
import unicodedata,fitz
HEAD=re.compile(r"\|\s*([0-9]{1,3})\s*\|")
FOL=re.compile(r"\|\s*([0-9]{1,2}[rv])\s*\|")
LTR=r"[^\W\d_]"
RE_WORD=re.compile(LTR+r"+(?:[’']"+LTR+r"+)*")

def maintext(data):
    flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
    with fitz.open(stream=data,filetype="pdf") as doc:
        if len(doc)!=40 or not re.search(r"(?m)^Bibliografia\s*$",doc[36].get_text()):
            raise ValueError("Unexpected PDF structure")
        kept=[]
        for ix in range(12,36): # PDF pages 13–36; printed pages 43–66.
            lines=[]
            for block in doc[ix].get_text("dict",flags=flags)["blocks"]:
                for line in block["lines"]:
                    s="".join(sp["text"] for sp in line["spans"]
                              if sp["font"].startswith("DejaVuSerifCondensed")
                              and 8.7<=sp["size"]<=9.3).strip()
                    if s:
                        x,y= line["bbox"][:2]
                        lines.append((round(y,1),x,s))
            lines.sort(key=lambda v:(v[0],v[1]))
            if ix==12:
                j=next(k for k,(_,_,s) in enumerate(lines) if re.search(r"\|\s*66r\s*\|",s))
                lines=lines[j:]
            kept.extend(s for _,_,s in lines)
    text="\n".join(kept)
    if HEAD.findall(text)!=[str(k) for k in range(1,113)]:
        raise ValueError("Expected 112 ordered numbered divisions")
    if FOL.findall(text)!=[f"{k}{v}" for k in range(66,99) for v in "rv"]:
        raise ValueError("Expected 66 ordered face markers")
    return text

def tokenize(text,merge_wrap=True):
    s=unicodedata.normalize("NFC",text)
    s=HEAD.sub(" ",FOL.sub(" ",s))
    s=re.sub(r"(?<="+LTR+r")[\u00ad\u0002]\s*(?="+LTR+r")","",s)
    s=re.sub(r"[\u00ad\u0002()\[\]]","",s)
    if merge_wrap:
        s=re.sub(r"(?<="+LTR+r")[\-\u2010]\n(?="+LTR+r")","",s)
    return RE_WORD.findall(s)

def extract(data):
    text=maintext(data)
    portions=HEAD.split(text)
    groups=[(0,tokenize(portions[0]))]+[(int(portions[j]),tokenize(portions[j+1]))
                                      for j in range(1,len(portions),2)]
    tokens=tokenize(text)
    if tokens!=[v for _,part in groups for v in part]:
        raise ValueError("Grouping and continuous token stream disagree")
    return groups,tokens,len(tokenize(text,merge_wrap=False))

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
def read42():
 B,S=[Path(p).read_bytes()for p in sys.argv[4:6]]
 assert len(B)==1053936 and h5(B)=='8409d0d654f72dba616545fb92f2d53eba9a868cd4df499b461406b3d1e6c5f4'
 assert len(S)==12756318 and h5(S)=='3c2c0db6eed9e32eba18f4f32bdb7231ccdfad6175c108037fceec9b3ab3dcb1'
 seg,u,_=extract(B)
 t,_,_=tokenise('\n'.join(text_pages(S)))
 def check(z):return h5(('\n'.join(z)+'\n').encode())
 assert check(u)=='ce542f31a36391467f8dc6fede4b4bf233b1b03a962eb5b00645b1dc0be126bb'
 assert check(t)=='deecd84a127e7a7f0ae0ba891e7f3693ce65b794bc87acb5aa21001b4693946c'
 assert h5(''.join(stable(z)for z in seg))=='e27a6d0f66a268e0fb70d1b90ee0de0183c092973b49701fe8fdbcbb7bc32f75'
 U=list(map(norm42,u));T=list(map(norm42,t))
 assert h5(stable(U))=='eac522e97414d1a99dd51fd01efafee73e04afcb711b8911a191434e1bcf56ec'
 assert h5(stable(T))=='232597a4c4c1589a0fad28873bb293cbce5c1033150eaee510e4c7b0a65df743'
 assert len(U)==7226 and len(T)==254943
 assert [sum(map(bool,y)) for y in (T[:125000],T[125000:200000],T[200000:])]==[124968,74995,54943]
 return U,T

def cipher42(d):
 E={c:chr(97+(7*i+3)%24)for i,c in enumerate(L38)}
 x=[[],[]]
 for i,w in enumerate(d):
  if w:x[i//256%2].append(tuple(E[c]for c in w))
 return x
def prep42():
 u,t=read42()
 m,a,n,s=make38()
 assert h5(stable(pre38(m,a,n,s)))=='3493247177342de7524f6feccec2b407e2764271826a9ab0ac0cec90afa7f382'
 nI=mat38((w for w in t[:125000] if w),L38)
 sI=latin38(nI)
 Y={e:(T,y)for e,T,y in targets38(m,a)}
 Y['S']=cipher42(t[200000:]);Y['V']=cipher42(u)
 meta={'units':[h5(stable(u)),h5(stable(t))],'models':{},'branches':{}}
 for e,N,S in [('I',nI,sI),('L',n,s)]:
  meta['models'][e]=[h5(stable(N)),h5(stable(S))]
 hold={};learn={}
 for e,(train,held)in sorted(Y.items()):
  K,X,h,stats=extract38(train,held)
  meta['branches'][e]=stats+[h5(stable(h))]
  learn[e]=(K,X)
  hold[e]=(K,h)
 assert len(hold)==len(learn)==22
 assert meta['branches']['V'][:4]==[3642,3584,579,77]
 assert meta['branches']['S'][:4]==[27551,27392,1900,233]
 return meta,(learn,{'L':s,'I':sI}),(hold,{'L':a[3],'I':t[125000:200000]})

def fit42(inp):
 learn,models=inp
 tabs={};cert={}
 for mode,S in models.items():
  keys=tabs[mode]={};r=cert[mode]={}
  for e,(K,X)in learn.items():
   best,ties,n=solve38(X,S)
   out=keys[e]=[''.join(L38[c]for c in z)for z in ties]
   assert out==sorted(out) and all(len(set(t))==10 for t in out)
   r[e]=[best,len(out),h5(stable(out))]
 check={k:v for k,v in cert['L'].items()if k not in('S','V')}
 assert h5(stable(check))=='078e80a6a7279e215bdcfb8be670c0de0c71cd16f71f4c698ed62317c98d7d11'
 return cert,tabs

def hold42(data,keys):
 jobs,corpus=data
 ctl={'L':['A5','M'],'I':['S','V']}
 plain={chr(97+(7*i+3)%24):c for i,c in enumerate(L38)}
 perm=ord38()
 out={'tables':{},'within':{},'shared':{},'gates':{},'vocab':{},'perm':h5(stable(perm))}
 for mode in 'LI':
  V={w.encode('ascii')for w in corpus[mode]if w}
  out['vocab'][mode]=[len(V),h5(stable(sorted(w.decode('ascii')for w in V)))]
  records=out['tables'][mode]={}
  for e,(K,h)in jobs.items():
   check=plain if e in ('S','V','M','A5')else None
   rows=apply38(V,K,keys[mode][e],perm,h,check)
   lo=[min(x)if x[0]!=None else None for x in zip(*[z[:4]+z[5:]for z in rows])]
   hi=[max(x)if x[0]!=None else None for x in zip(*[z[:4]+z[5:]for z in rows])]
   b=len(h)
   gate=[b>=50,lo[0]*20>=3*b,(hi[3]+1)*200<=4096]
   if check:gate.extend([lo[4]>=8,lo[5]*2>=b])
   records[e]=dict(h=b,n=len(rows),lo=lo,hi=hi,sig=h5(stable(rows)),gates=gate)
  cross=ctl['I']if mode=='L'else ctl['L']
  ok=all(all(records[e]['gates'])for e in ctl[mode])
  reject=not any(all(records[e]['gates'][:3])for e in cross)
  out['within'][mode]=[ok,reject,ok and reject]
  out['shared'][mode]={}
  out['gates'][mode]={}
  for proc,sign in itertools.product('RGP','+-'):
   v=proc+sign
   names=[e+v for e in FNS]
   same=[]
   for x,y in itertools.combinations(names,2):
    K,W=jobs[x][0],keys[mode][x]
    J,B=jobs[y][0],keys[mode][y]
    P=[(i,J.index(g))for i,g in enumerate(K)if g in J]
    mn=min(sum(t[i]==u[j]for i,j in P)for t in W for u in B)
    same.append([len(P),mn])
   out['shared'][mode][v]=same
   out['gates'][mode][v]=ok and reject and all(all(records[e]['gates'])for e in names)and all(u>=8 and n>=8 for u,n in same)
 # Reconstruct the prior score file, including the earlier precondition on matched controls only.
 rows={k:v for k,v in out['tables']['L'].items() if k not in ('S','V')}
 orig={}
 for v,s in out['shared']['L'].items():
  orig[v]=out['within']['L'][0] and all(all(rows[e+v]['gates'])for e in FNS)and all(i>=8 and j>=8 for i,j in s)
 check=dict(table=rows,compare=out['shared']['L'],control=out['within']['L'][0],gates=orig,perms=out['perm'],A4types=out['vocab']['L'][0])
 assert h5(stable(check))=='1424094289c6f8b211856a33679d307727abf9a34feb5690c76a5b6f292a12cc'
 assert out['vocab']['I'][0]==6681
 return out
def toy42():
 a=toy38()
 assert norm42("’GÍoVàñná’’")=="giouanna"
 assert norm42("JAVÀ")=="iaua"
 assert norm42("’")==""
 assert norm42("l’olio")=="lolio"
 q=cipher42(['a']*255+['']+['a']*256+['b'])
 assert list(map(len,q))==[256,256]and q[0][-1]!=q[1][-1]
 return [a,[h5(stable(z))for z in q]]

if __name__=='__main__':
 assert h5(stable(toy42()))=='487724dbf80e7e1fea7417bc139eb4a8fb4bbef7dcbe68ce8c16747e2d8eb6cd'
 meta,learn,hold=prep42()
 assert h5(stable(meta))=='542ba8ca7b9fca6fdcefa7f88d5f5adef4dfeb3620bb1e23c65a7a2dacee7f32'
 model,discard=fit42(learn)
 del discard
 assert h5(stable(model))=='22c02add65ddeb7d18050345f9c6caa921fa443f588b539950c7c2a6c7dc7a01'
 second,keys=fit42(learn)
 assert model==second
 result=hold42(hold,keys)
 assert h5(stable(result))=='2c2f0097d575f2a0ff9f56d7e8b0d69d24b0105fcaf2d4b39a0ae406b3c57cc7'
 print(stable(model)+stable(result),end='')
