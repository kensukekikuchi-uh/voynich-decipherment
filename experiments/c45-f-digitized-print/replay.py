"""C45-F: predict missing printed encoding; no recoding on test pages."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 4:
    raise SystemExit('replay.py ALCORPUS_ZIP SERAPIONE_PDF RICETTARIO_PDF')


def h5(x):
    return hashlib.sha256(x.encode('ascii') if isinstance(x, str) else x).hexdigest()

def stable(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':')) + '\n'
import os, unicodedata as ud, zipfile
import xml.etree.ElementTree as xml

def load22():
    path = Path(sys.argv[1])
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

def letters(w):
    return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|[a-z]', w))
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
def extract38(T,Y):
 f=Counter(x for w in T for x in w)
 K=sorted(f,key=lambda c:(-f[c],c))[:10]
 assert len(K)==len(set(K))==10
 X=mat38(T,K)
 Z=sorted(set(Y)-set(T))
 S=set(K);h=[w for w in Z if len(w)>=3 and set(w)<=S]
 result=[len(T),len(Y),len(Z),len(h),h5(stable(T)),h5(stable(Y)),h5(stable(K)),h5(stable(X)),sum(sum(x)for x in X)]
 return K,X,h,result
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


# S source extraction, M. E. Ingianni ed., Pluteus.
import unicodedata,fitz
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
from collections import Counter
import io, hashlib, math, json,fitz
from fontTools.ttLib import TTFont
def code45(b):
 assert len(b)==4978138 and hashlib.sha256(b).hexdigest()=='91b2cede3fa9a7aa1a39c2c27202ba7676fbdde1f66ef1f8d83b39f46fb5f27c'
 doc=fitz.open(stream=b,filetype='pdf')
 assert len(doc)==349 and not doc.is_encrypted
 name,ext,typ,stream=doc.extract_font(751);assert name=='XUACNM+TimesNewRomanPSMT'and ext=='ttf'
 f=TTFont(io.BytesIO(stream))
 blank={g for g in range(len(f.getGlyphOrder())) if f['glyf'][f.getGlyphName(g)].numberOfContours==0}
 chars=Counter();lengths=[];seq=[[],[]];blinks=[]
 for i in range(28,155):
  p=doc[i];words=[];z=[]
  for s in p.get_texttrace():
   x,y=s['bbox'][:2]
   if not (70<=y<(310 if i==154 else 741)): continue
   if s['font']!='TimesNewRomanPSMT' or not 11<s['size']<11.7 or s['type']!=0 or s['dir']!=(1.,0.): continue
   token=[]
   for a,g,pos,box in s['chars']:
    chars[g]+=1
    assert g>0
    z.append(g)
    if g in blank:
     if token:words.append(tuple(token));token=[]
    else:token.append('%03d'%g)
   if token:words.append(tuple(token))
  lengths.append([len(z),len(words)]);seq[(i+1)%2].extend(words)
 assert sum(chars.values())==252085 and len(chars)==82
 return seq[1],seq[0],lengths,[n for g,n in chars.items() if g in blank]

def prep45():
 S=Path(sys.argv[2]).read_bytes()
 assert len(S)==12756318 and h5(S)=='3c2c0db6eed9e32eba18f4f32bdb7231ccdfad6175c108037fceec9b3ab3dcb1'
 t,_,_=tokenise('\n'.join(text_pages(S)))
 assert h5(('\n'.join(t)+'\n').encode())=='deecd84a127e7a7f0ae0ba891e7f3693ce65b794bc87acb5aa21001b4693946c'
 t=list(map(norm42,t))
 assert h5(stable(t))=='232597a4c4c1589a0fad28873bb293cbce5c1033150eaee510e4c7b0a65df743'
 assert len(t)==254943
 a=load22()
 assert h5(stable(a))=='c07e55b0895a81ee6d3a66544b2573957b528bd6fa37718abdc15721a42e4bc8'
 a=[[nor38(x)for x in z]for z in a]
 assert h5(stable(a))=='e8a9f6cb93d616bb049025c5c4c571250c3af1b85470174688eb650ecac75021'
 T,Y,lenpage,blank=code45(Path(sys.argv[3]).read_bytes())
 assert sum(blank)==42291 and h5(stable(lenpage))=='9080e2876545629b79609aefec4080bfd4cf1b060edad86968ecd9d4b932c9de'
 K,X,h,stats=extract38(T,Y)
 assert stats[:4]==[21783,20507,2292,88]
 pre=dict(stats=stats+[h5(stable(h))],pages=h5(stable(lenpage)),blank=sum(blank),models={})
 models={}
 for e,w in (('L',itertools.chain.from_iterable(a[:3])),('I',t[:125000])):
  N=mat38((y for y in w if y),L38);M=latin38(N)
  models[e]=M;pre['models'][e]=[h5(stable(N)),h5(stable(M))]
 return pre,(X,models),(K,h,{'L':a[3],'I':t[125000:200000]})
def fit45(data):
 X,models=data
 scores={};keys={}
 for mode,M in models.items():
  b,Q,work=solve38(X,M)
  out=keys[mode]=[''.join(L38[j]for j in v)for v in Q]
  assert all(direct38(X,M,v)==b for v in Q)
  assert out and out==sorted(set(out)) and all(len(t)==len(set(t))==10 for t in out)
  scores[mode]=[b,len(out),h5(stable(out))]
 return scores,keys
def grid45(K):return sorted(K,key=lambda x:(h5('C45-G|'+x),x))
def test45(hold,keys,G):
 K,h,ds=hold
 assert len(G)==10 and set(G)<=set(L38+'?-*')
 reference=dict(zip(grid45(K),G))
 p=ord38()
 out={}
 for m,ts in keys.items():
  V={w.encode('ascii')for w in ds[m]if w}
  assert len(V)=={'L':18405,'I':6681}[m]
  rows=apply38(V,K,ts,p,h,reference)
  flags=[all(a[0]*20>=3*len(h)for a in rows),all((a[3]+1)*200<=4096 for a in rows),
         all(a[5]>=8 for a in rows),all(2*a[6]>=len(h)for a in rows)]
  out[m]=[len(V),len(h),rows,h5(stable(rows)),flags,all(flags)]
 return out
def toy45():
 r=toy38()
 K=['%03d'%i for i in range(10)]
 G=''.join(L38[int(s)]for s in grid45(K))
 t=[L38[:10],L38[1]+L38[0]+L38[2:10]]
 A=[tuple(K[:3]),tuple(K[2:6])]
 assert set(grid45(K))==set(K)
 h=apply38({b'abc',b'cdef'},K,t,ord38(),A,dict(zip(grid45(K),G)))
 assert h[0][-2:]==[10,2] and h[1][-2:]==[8,1] and [z[0]for z in h]==[2,1]
 return [r,h]

if __name__=='__main__':
 pre,models,hold=prep45()
 assert h5(stable([pre,toy45()]))=='eec01ed58bf46352979f736e88550ad8ec3a65860c4b7de98eb50f9afa9e95a5'
 scores,candidates=fit45(models)
 assert h5(stable(scores))=='d73c3e2de2464282f80fbe8b39b8e9214ae19cf9374305b33216c8da09261379'
 assert (scores,candidates)==fit45(models)
 # At replay only: was this prediction identical to the digest of the
 # separately committed shape-only vote? The blind vote preceded scoring.
 K=hold[0]
 assert len(candidates['L'])==1
 prediction=dict(zip(K,candidates['L'][0]))
 G=''.join(prediction[x]for x in grid45(K))
 assert h5(G+'\n')=='804d3ea0d0ed8240c119a8264a056fd47eff49bf48f4c8742b41b11a786df33d'
 result=test45(hold,candidates,G)
 assert h5(stable(result))=='8fc25f77643fc1eb6e9197b55ef0fa69245128b21eacf6e9957b3baecdc76d1e'
 print(stable(scores)+stable(result),end='')
