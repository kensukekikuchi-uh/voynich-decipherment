"""C47-D: enumerate threshold keys, then test transfer without updating them."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 3:
    raise SystemExit('replay.py INPUTS ALCORPUS_ZIP')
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
import itertools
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
def extract38(T,Y):
 f=Counter(x for w in T for x in w)
 K=sorted(f,key=lambda c:(-f[c],c))[:10]
 assert len(K)==len(set(K))==10
 X=mat38(T,K)
 Z=sorted(set(Y)-set(T))
 S=set(K);h=[w for w in Z if len(w)>=3 and set(w)<=S]
 result=[len(T),len(Y),len(Z),len(h),h5(stable(T)),h5(stable(Y)),h5(stable(K)),h5(stable(X)),sum(sum(x)for x in X)]
 return K,X,h,result
def walk40(b):
 tag=b.tag.rsplit('}',1)[-1]
 if tag in ('note','sic'):return ''
 if tag=='lb':return '\uffff' if b.get('break')=='no'else ' '
 if tag=='choice':return walk40(next(sub for sub in b if sub.tag.rsplit('}',1)[-1]=='corr'))
 t=(b.text or '')+''.join(walk40(sub)+(sub.tail or '')for sub in b)
 return ' '+t+' 'if tag in ('p','head')else t
def load40(z,name,sha):
 with zipfile.ZipFile(z)as ip:
  b=ip.read('alcorpus_0.4.0/'+name+'.xml')
 assert h5(b)==sha
 root=xml.fromstring(b)
 def getText(d):
  raw=re.sub(r'\s*\uffff\s*','',walk40(d))
  t=''.join(c for c in ud.normalize('NFKD',raw)if c!='ـ'and not ud.category(c).startswith('M'))
  return re.findall('[\u0621\u0627-\u063a\u0641-\u064a]+',t)
 return [getText(d)for d in root.iter()if d.tag.rsplit('}',1)[-1]=='div'and d.get('type')=='book']
def arab40():
 z1=Path(sys.argv[2])
 C=load40(z1,'Avic_Canon_ar','014e2f398f5de417a7d692471eb3f34682d754d6c0d44e6ddb76ccf369010b96')
 R=load40(z1,'Aver_Colliget_ar','876ec8801c079c395ac860314bc0983419404b578799eb4db81c03d9f5ff50da')
 assert len(C)==5 and len(R)==7
 return C,R
chars40='ءابتثجحخدذرزسشصضطظعغفقكلمنهويىة'
group40='ءابحدرسصطعفقكلمنهوي'
merge40=dict(zip('تثجخذزشضظغىة','ببححدرسصطعيه'))
def dot40(w):
 return ''.join(('ب'if c in 'ني'else 'ف'if c=='ق'else c)if i+1<len(w)else c for i,c in enumerate(merge40.get(x,x)for x in w))
def convert40(books,mode):
 ar=chars40 if mode=='A'else group40
 assert len(set(ar))==len(ar)
 code={c:'ABCDEFGHIJKLMNOPQRSTUVWXYZabcde'[i] for i,c in enumerate(ar)}
 def conv(w):
  x=w if mode=='A'else dot40(w)
  return ''.join(code[c]for c in x)
 return [[conv(w)for w in d]for d in books],''.join(code.values())
def split40(book):
 return [(j//256%2,tuple(w))for j,w in enumerate(book)if w]
def ctrl40(books,mode):
 (C,R)=books
 c,abc=convert40(C,mode);r,check=convert40(R,mode);assert abc==check
 e={x:abc[(7*i+3)%len(abc)]for i,x in enumerate(abc)}
 assert len(set(e.values()))==len(abc)
 def mk(z):
  P=split40(z)
  return [[tuple(e[c]for c in w)for j,w in P if j==i]for i in (0,1)]
 return c,r,abc,e,mk(c[4]),mk([w for d in r for w in d])
def ms41():
 for e in FNS:
  u=[(int(H[p.split('.')[0]]['B'])%2,w)for b in src22(e,True)for p,w in b]
  assert len(u)=={'ZL':28491,'IT':33383,'RF':32425}[e]
  for d in 'RGP':
   T=[substr38(w,d)for i,w in u if i]
   Y=[substr38(w,d)for i,w in u if not i]
   yield e+d+'+',T,Y
   yield e+d+'-',[w[::-1]for w in T],[w[::-1]for w in Y]

def shape39(w):
 d={}
 return tuple(d.setdefault(x,len(d))for x in w)
def domains39(V,A):
 assert V==sorted(set(V)) and len(A)==len(set(A))
 D=defaultdict(list)
 for j,v in enumerate(V):
  assert v and set(v)<=set(A)
  D[shape39(v)].append(j)
 return D
def projection39(V,A,K,h,dom):
 # The same sequence of first-occurrence labels iff there is a local injection.
 assert len(K)==len(set(K))<=len(A) and len(h)==len(set(h))
 assert all(w and set(w)<=set(K)for w in h)
 lists=[dom.get(shape39(w),[])for w in h]
 total=sum(1 for d in lists if d)
 f=Counter(x for w,d in zip(h,lists) if d for x in set(w))
 order=sorted(K,key=lambda x:(-f[x],K.index(x)))
 B=1+max(1,len(h).bit_length())
 n=len(A);g=max(1,(n-1).bit_length())
 base=(1<<B)-1
 axes=[1<<(i*B)for i in range(n)]
 # One packed integer per partial projection. Subtraction with no borrowing
 # simultaneously tests all n possible extensions, one lane per target.
 allaxes=sum(axes)
 letters=[tuple(A.index(c)for c in v)for v in V]
 mper=(1<<g)-1
 tabs=[defaultdict(dict)for _ in order]
 masks=0
 for w,d in zip(h,lists):
  if not d:continue
  keyparts=[(i,w.index(x))for i,x in enumerate(order)if x in w]
  # Build the trie of partial keys required by this one source word only.
  slice_=[{}for _ in keyparts]
  for rid in d:
   v=letters[rid];r=0
   for (i,p),l in zip(keyparts,slice_):
    z=v[p]
    l[r]=l.get(r,0)|axes[z]
    r|=z<<(i*g)
  # Charge one lost point exactly when the most recent relevant letter
  # rules out all still-compatible target words. No assignments of letters
  # absent from this source word are needed for this necessary condition.
  mask=0
  for (i,p),l in zip(keyparts,slice_):
   D=tabs[i][mask]
   for r,z in l.items():
    D[r]=D.get(r,0)+(allaxes-z)
   mask|=mper<<(i*g)
   masks+=len(l)
 rect=[[(s,t)for s,t in x.items()]for x in tabs]
 return (total,order,rect,B,g,allaxes),lists,masks
def all47(A,K,proj,need):
 total,order,rect,B,g,allaxes=proj
 n,m=len(A),len(order)
 assert need>=0
 lane=(1<<(B-1))-1
 sentinel=allaxes<<(B-1)
 offset=allaxes*need
 left=[math.perm(n-j,m-j)for j in range(m+1)]
 count=[0]*(m+1)
 cuts=[0]*(m+1)
 hits=[]
 def visit(key,depth,free,up):
  count[depth]+=1
  if up<need:
   cuts[depth]+=1
   return None
  if depth==m:
   table={x:A[(key>>(g*i))&((1<<g)-1)] for i,x in enumerate(order)}
   hits.append((''.join(table[x]for x in K),up));return
  packed=up*allaxes
  for mask,D in rect[depth]:
   packed-=D.get(mask&key,0)
  assert packed>=0
  assert packed&sentinel==0 and total<=lane and need<=lane
  direct=free & ((packed|sentinel)-offset)
  block=n-depth-direct.bit_count()
  count[depth+1]+=block;cuts[depth+1]+=block
  while direct:
   bit=direct&-direct;direct^=bit;j=(bit.bit_length()-1)//B
   child=(packed>>(B*j))&lane
   assert need<=child<=up
   visit(key|(j<<(g*depth)),depth+1,free^bit,child)
  return None
 visit(0,0,sentinel,total)
 covered=sum(a*b for a,b in zip(cuts,left))
 assert len(hits)+covered==left[0] and len(hits)==count[-1]-cuts[-1]
 for i in range(m):assert (count[i]-cuts[i])*(n-i)==count[i+1]
 assert len({c for c,v in hits})==len(hits)
 return sorted(hits),covered,count,cuts
T41={"D5ar":[704,106,671,509363,"2ef7e1b0d3a1f8c8168b9dc4726536dc3d50938276ee1fc134477fdf1266cee9"],"DR":[1208,182,1147,815258,"3df97842665b527b70e7381cab9aff56270f1c3105c6e4385a4aa3fa439a9d14"],"ZLP+":[410,62,402,336855,"cc30f4d88a960c2ae0f9c66b94e2ee1d2c9bde899a8315dd37391e1c812f5975"],"ZLP-":[410,62,398,332296,"c6b5d0525b67a7f200f5c43fb455d8930dca153a3c1aa0af5371caca0ff78e76"],"ITP-":[456,69,445,399302,"3bb2e6c6fb91b0243f5a42f3eefd350bb126864dddcb994776433766d40a67c3"]}

def extract47(T,Y):
 K,X,h,b=extract38(T,Y)
 q=[z for z in sorted(set(T)-set(Y))if len(z)>=3 and set(z)<=set(K)]
 assert not set(q)&set(h)
 return K,h,q,[len(T),len(Y),len(h),len(q),(3*len(h)+19)//20,(3*len(q)+19)//20]+[h5(stable(z))for z in (T,Y,K,h,q)]
def pre47():
 z=Path(sys.argv[2])
 assert h5(z.read_bytes())=='6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
 books=arab40()
 assert [h5(stable(x))for x in books]==['cbfac06dcc632ee3ffd3a8d5f0ad6cdba153b95d5c43f74db2eea2c33e2d1063','f8a0354c7efd884349c693686a566d762a2b886a24b6f3da7075cdfcbe8e7224']
 C,R,A,E,t,y=ctrl40(books,'D')
 V=sorted(set(C[3]))
 assert len(V)==20957 and h5(stable(V))=='44c3f1732c4742f3aeabd9edbed33850759b3ed677cdf4d9f2854d10fa5bd37f'
 raw=load40(z,'Rhaz_Alman_ar','43b3cee98c631d6e4ba7b00267e43eeb131d4060db3d63604e5357491cfd7f37')
 w,sub=convert40(raw,'D')
 assert len(raw)==len(w)==1 and sub==A
 Z=sorted(set(w[0]))
 meta={'sourceHashes':[h5(stable(x))for x in (C,R,V,raw,w,Z)],'sourceN':[len(V),len(w[0]),len(Z)],'cases':{}}
 inv={v:k for k,v in E.items()}
 hh={};held={}
 for e,T,Y in itertools.chain([('D5ar',*t),('DR',*y)],ms41()):
  if e not in T41:continue
  K,h,q,receipt=extract47(T,Y)
  meta['cases'][e]=receipt
  key=''.join(inv[c]for c in K)if e in('D5ar','DR')else None
  hh[e]=K,h,key
  held[e]=K,h,q
 assert set(T41)==set(held)
 return meta,(V,A,hh),(set(V),set(Z),held)
def sig47(ks):
 return [len(ks),h5(stable(ks))]
def mapped47(K,h,k):
 t=dict(zip(K,k))
 assert len(t)==len(K)==len(k)==len(set(k))
 return {''.join(t[c]for c in w)for w in h}
def fit47(fit,echo=False):
 V,A,jobs=fit
 D=domains39(V,A);out={};keys={};vv=set(V)
 for e,(K,h,k)in jobs.items():
  need=(3*len(h)+19)//20
  lists=[D.get(shape39(w),[])for w in h]
  receipt=[len(h),need,sum(bool(r)for r in lists),sum(map(len,lists)),h5(stable(lists))]
  assert receipt==T41[e]
  if k is not None:
   hits=[(k,len(mapped47(K,h,k)&vv))]
   coverage=None
  else:
   proj,again,masks=projection39(V,A,K,h,D)
   assert again==lists
   hits,cov,n,cuts=all47(A,K,proj,need)
   assert len(hits)+cov==math.perm(19,10)
   coverage=[cov,n,cuts]
  assert hits
  ks=keys[e]=[k for k,s in hits]
  ns=[s for k,s in hits]
  assert ks==sorted(set(ks))
  for k,score in hits:
   assert set(k)<=set(A)
   assert len(mapped47(K,h,k)&vv)==score>=need
  hist=sorted(Counter(ns).items())
  out[e]=[receipt,sig47(ks),h5(stable(ns)),min(ns),max(ns),ns.count(max(ns)),hist,coverage]
  if echo:print(stable([e,out[e]]),end='',flush=True)
 return out,keys
def compare47(K,U,J,W):
 common=[(i,J.index(c))for i,c in enumerate(K)if c in J]
 n=len(common)
 hist=[0]*11
 if len(U)*len(W)<=4000000:
  for u in U:
   for v in W:
    hist[sum(u[i]==v[j]for i,j in common)]+=1
 else:
  for j in reversed(range(n+1)):
   s=0
   for pairs in itertools.combinations(common,j):
    a=Counter(tuple(u[i]for i,b in pairs)for u in U)
    s+=sum(a[tuple(w[b]for i,b in pairs)]for w in W)
   hist[j]=s-sum(math.comb(k,j)*hist[k]for k in range(j+1,n+1))
 assert min(hist)>=0 and sum(hist)==len(U)*len(W)
 return [n,hist]
def advance47(a,b,r):
 return min(a,b)>=50 and all(x*20>=3*N for x,N in zip(r[:4],(a,b,a,b)))
def hold47(hold,keys,prior):
 V,Z,jobs=hold
 out={};admit={}
 for e,(K,h,q)in jobs.items():
  result=[];pool=admit[e]=[]
  for k in keys[e]:
   u=mapped47(K,h,k);v=mapped47(K,q,k)
   assert not u&v and len(u)==len(h) and len(v)==len(q)
   row=list(map(len,[u&V,v&V,u&Z,v&Z,u&V&Z,v&V&Z]))
   if advance47(len(h),len(q),row):pool.append(k)
   result.append(row)
  assert h5(stable([r[0]for r in result]))==prior[e][2] and sig47(keys[e])==prior[e][1]
  out[e]=[sig47(result),[min(x)for x in zip(*result)],[max(x)for x in zip(*result)],
          [sum(20*y>=3*N for y in x)for x,N in zip(zip(*result),[len(h),len(q)]*3)],sig47(pool)]
 a,b='ZLP-','ITP-'
 pairs=[compare47(jobs[a][0],m[a],jobs[b][0],m[b])for m in (keys,admit)]
 return [out,pairs,all(admit[k]for k in ('DR','D5ar')) and any(admit[k]for k in ('ZLP-','ITP-','ZLP+'))]
def toy47():
 import random
 rng=random.Random(8047)
 tally=[0,0];examples=[]
 for k in (2,3,4):
  K='0123'[:k]
  for n in range(k,k+4):
   A='abcdefg'[:n]
   for j in range(16):
    f=lambda a:''.join(rng.choice(a)for _ in range(rng.randint(1,5)))
    h=sorted(set(f(K)for i in range(rng.randint(0,16))))
    V=set(f(A)for i in range(j))
    p=''.join(rng.sample(A,k))
    V.update(mapped47(K,h[::3],p))
    dictv=sorted(V)
    proj,L,_=projection39(dictv,A,K,h,domains39(dictv,A))
    direct=[]
    for v in itertools.permutations(A,k):
     table=''.join(v)
     hit=len(mapped47(K,h,table)&V)
     direct.append((table,hit));tally[0]+=1
    hi=max(x[1]for x in direct)
    for t in sorted({0,hi,hi+1,(3*len(h)+19)//20}):
     keep=[x for x in direct if x[1]>=t]
     found,c,_,_=all47(A,K,proj,t)
     assert keep==found and c==len(direct)-len(found)
     tally[1]+=1;examples.append([len(h),k,n,t,c,len(found)])
 a,b,c,r=extract47([tuple('abcdefghij'),tuple('abc'),tuple('def'),tuple('acb')],[tuple('acb'),tuple('bad'),tuple('a')])
 assert b==[tuple('bad')] and c==[tuple('abc'),tuple('abcdefghij'),tuple('def')]
 assert compare47('abc',['def'],'cba',['fed'])[1][3]==1
 assert compare47('abc',['def'],'xyz',[])[1]==[0]*11
 assert compare47('abc',['def'],'dbc',['def'])[1][2]==1
 assert advance47(60,60,[9]*4)and not advance47(60,60,[9,9,9,8])and not advance47(49,80,[8,13,8,13])
 assert not any(advance47(60,60,g)for g in ([10,12,11,8],[9,7,12,9])) and advance47(60,60,[10,12,12,9])
 assert compare47('abc',['def']*2001,'cba',['fed']*2001)[1][3]==2001**2
 return [tally,h5(stable(examples))]

if __name__=='__main__':
 pre,fit,hold=pre47()
 assert h5(stable([pre,toy47()]))=='31c4387330d1b09155ef68cda5da0a0b52c9ce2e58eb64219549f952c2d1dcc1'
 scores,keys=fit47(fit)
 assert h5(stable(scores))=='43ee7d138dd61b7b93cfcacbc414f57936e73260758d23a4c2341c3820049818'
 again,verified=fit47(fit)
 assert scores==again and keys==verified
 result=hold47(hold,verified,again)
 assert h5(stable(result))=='55285df6f115a7a582eee387fb1ec3417417e3c951a93db7cfdc9eb6ea724481'
 print(stable(scores)+stable(result),end='')
