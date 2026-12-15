from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from statistics import median
import random,re,hashlib,unicodedata,json,sys,os
D=Path(__file__).resolve().parent
REF=Path(os.getenv('VM_STENO',str(D)))
ABC=':RZ^LI8wptMH@6chQo34F5BK&Ju2g*dTDb=x+mY197/'
vals=['n','r','','a','l','u','d','','','t','m','u','a','q','','','o','','i','o','s','u','b','con','et','quo','','e','g','e','','i','papa','','s','i','e','','','a','p','c','']
assert len(set(ABC))==len(vals)==43
KEY=dict(enumerate(vals,1))
assert sum(not v for v in KEY.values())==12
def hc(x):return hashlib.sha256(x).hexdigest()
def inp(p,h):
 b=p.read_bytes(); assert hc(b)==h,(p,hc(b));return b.decode()
def latin(x,expand=False):
 if not expand:x=re.sub(r'\([^()]*\)','',x)
 return re.sub('[^a-z]','',unicodedata.normalize('NFD',x.lower().replace('ſ','s').replace('j','i').replace('v','u').replace('&','et')))
def plain():
 s=inp(REF/'independent.txt','3064ae33df6fac78c12d67b4a153b197e5823dae0d727f2f7d25edb8bc847c0f')
 a=[]
 for r in s.splitlines():
  if r.startswith('%02d '%(len(a)+1)):a.append(r[3:])
  if len(a)==8:break
 assert len(a)==8,len(a)
 return {mode:[latin(x,expand)for x in a] for mode,expand in [('visible',False),('expanded',True)]}
def ro():
 rr=[]
 for i,h in enumerate(['5e17370891561343c60c456c40be60aae7bac7442cf45d75d24eefd08035e077','a39bf3f0dbf7845efc7c03022d383f791f25051421ba78fd158e0c0b7c6e2670'],1):
  x=inp(D/f'R{i}.txt',h)
  rr.append([[int(v) if v!='?' else 0 for v in l.split()] for l in x.splitlines()])
 assert [list(map(len,r))for r in rr]==[[39,36,43]]*2
 return rr
def semi(pat,ref):
 # Myers bit vectors: free reference prefixes; choose earliest end among optimal spans.
 m=len(pat); masks=defaultdict(int)
 if not m:return 0,0
 for i,c in enumerate(pat):masks[c]|=1<<i
 p=~0;v=0;score=best=m;end=0;high=1<<(m-1)
 for j,c in enumerate(ref):
  e=masks.get(c,0);m0=e|v;a=(((e&p)+p)^p)|e;h=v|~(a|p);g=p&a
  score+=int(bool(h&high))-int(bool(g&high))
  h<<=1;g<<=1
  p=g|~(m0|h);v=h&m0
  if score<best:best=score;end=j+1
 return best,end
def dyn(pat,ref):
 n,m=len(pat),len(ref)
 row=[(0,j)for j in range(m+1)]
 for i,c in enumerate(pat,1):
  r=[(i,0)]
  for j,k in enumerate(ref,1):
   r.append(min((row[j][0]+1,row[j][1]),(r[j-1][0]+1,r[j-1][1]),(row[j-1][0]+int(c!=k),row[j-1][1])))
  row=r
 return min((d,j,start)for j,(d,start)in enumerate(row))
def lcs(a,b):
 g=[[0]*(len(b)+1)for _ in range(len(a)+1)]
 for i,x in enumerate(a,1):
  for j,y in enumerate(b,1):
   g[i][j]=g[i-1][j-1]+1 if x and x==y else max(g[i-1][j],g[i][j-1])
 i,j=len(a),len(b);out=[]
 while i and j:
  if a[i-1] and a[i-1]==b[j-1]:out.append((i,j,a[i-1]));i-=1;j-=1
  elif g[i-1][j]>=g[i][j-1]:i-=1
  else:j-=1
 assert len(out)==g[-1][-1]
 return out[::-1]
def match(a,b):
 prev=[0]*(len(b)+1);best=0;q=m=0
 for i,x in enumerate(a,1):
  r=[0]
  for j,y in enumerate(b,1):
   r.append(prev[j-1]+1 if x==y else 0)
   if r[-1]>best:best,q,m=r[-1],i,j
  prev=r
 return dict(length=best,zero_based_start_read=q-best,zero_based_start_ref=m-best,exact=a[q-best:q])
def tests():
 def alphabet(u,d):return [''.join(a)for n in range(d+1)for a in product(u,repeat=n)]
 cnt=0
 for p in alphabet('xy?',4):
  for s in alphabet('xy',5):
   assert semi(p,s)==dyn(p,s)[:2],(p,s)
   cnt+=1
 r=random.Random(1911)
 for _ in range(121):
  a=''.join(r.choices('abc?',k=r.randint(1,220)));b=''.join(r.choices('abcd',k=r.randint(0,290)))
  assert semi(a,b)==dyn(a,b)[:2]
  cnt+=1
 return cnt
def signs():
 rr=ro()
 q=''.join((D/'PASINI.txt').read_text().split())
 assert set(q)-set(ABC)=={'?'}
 train=Counter(ABC.index(k)+1 for k in q if k!='?')
 u=[lcs(l,r)for l,r in zip(*rr)]
 agree=Counter(j for y in u for _,_,j in y)
 linears=[sum(r,[])for r in rr]
 c=[Counter(r)for r in linears]
 exact=Counter(a for a,b in zip(*linears)if a and a==b)
 threshold=sorted(train.keys()&agree.keys())
 h=sorted(k for k in threshold if min(train[k],agree[k])>=2)
 return dict(lengths=[len(q),len(linears[0])],lenKnown=[sum(train.values()),sum(agree.values())],trainCount=dict(sorted(train.items())),agreeCount=dict(sorted(agree.items())),lcsOffs=[[(x,y,z)for x,y,z in w if x!=y]for w in u],exactKnownAgreed=sum(exact.values()),crossNoOrder=sorted(train.keys()&c[0].keys()&c[1].keys()),testDistinct=[len(t.keys()-{0})for t in c],threshold=threshold,K=len(threshold),nullIncluded=[k for k in threshold if not KEY[k]],strict=h,K2=len(h),exactSameIndexK=len(exact.keys()&train.keys()),unseenTest=sorted(agree.keys()-train.keys()))
def calc():
 result=dict(independent_checks=tests(),signature=signs(),arms={})
 refs=plain();rr=[sum(r,[])for r in ro()]
 for mode,lines in refs.items():
  s=''.join(lines)
  regs=[(k+1,len(x),hc(x.encode()))for k,x in enumerate(lines)]
  print(mode,len(s),flush=True)
  cw=[];rd=[]
  for q in rr:
   dec=''.join(KEY.get(i,'?')for i in q);cw.append(dec)
   d,b,a=dyn(dec,s);assert (d,b)==semi(dec,s)
   def row(k):
    for j,l in enumerate(lines,1):
     if k<len(l):return [j,k]
     k-=len(l)
    return [len(lines),len(lines[-1])]
   rd.append(dict(decodeSHA=hc(dec.encode()),lenT=len(q),known=len(q)-q.count(0),null=sum(KEY.get(i,'?')==''for i in q),lenRead=len(dec),edits=d,norm=d/len(dec),span=[a,b],lineFirst=row(a),lineLast=row(b-1),longest=match(dec,s),p={}))
  rng=random.Random(14110628)
  for case in ['all_key','fixed_nulls']:
   ds=[[],[]];hits=[0]*2
   labels=[i for i in sorted(KEY) if case=='all_key' or KEY[i]]
   for rep in range(4095):
    v=labels[:];rng.shuffle(v);k=KEY.copy();k.update({i:KEY[j]for i,j in zip(labels,v)})
    for j,q in enumerate(rr):
     de=''.join(k.get(i,'?')for i in q)
     d=semi(de,s)[0] if de else 1;den=max(1,len(de))
     ds[j].append(d/den);hits[j]+=d*len(cw[j])<=rd[j]['edits']*den
   for j in range(2):
    rd[j]['p'][case]={'ties_or_better':hits[j],'p':(hits[j]+1)/4096,'median':median(ds[j]),'min':min(ds[j]),'distances_sha':hc(json.dumps(ds[j]).encode())}
  result['arms'][mode]=dict(fingerprint=regs,length=len(s),sha=hc(s.encode()),readers=rd,passes=all(r['norm']<.5 and all(po['p']<=.01 for po in r['p'].values())for r in rd))
 (D/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
 print(json.dumps(result,indent=1))
if __name__=='__main__':calc()

