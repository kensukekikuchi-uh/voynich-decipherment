"""Fixed inputs and complete control checks for integer LZ phrase-count transfer.
No external text is executed. Run with Python assertions enabled."""
from collections import defaultdict,Counter
from pathlib import Path
import re,itertools,json,os,sys,hashlib,subprocess,random,math
D=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VM_ROOT',D.parent))
P=ROOT/'round5-steno';Q=ROOT/'round4-word-coarsening'
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def sig(o):return sha(encode(o))
def saved(name,out):
 b=(json.dumps(out,sort_keys=True,indent=1,ensure_ascii=True)+'\n').encode()
 if '--check'in sys.argv:assert b==(D/name).read_bytes(),name
 else:(D/name).write_bytes(b)
 print(name,sha(b),flush=True)
assert __debug__
assert sha((P/'decode.py').read_bytes())=='b3cd94d51cc451c56e545cc1c73fe79cf466322e8702b81f2c289f3dd1f12434'
assert sha((Q/'donors.py').read_bytes())=='15a437a6cde6fd092b3c878e1be7647c070cca2c2561175ce981fa67284a663a'
sys.path[:0]=[str(P),str(Q)]
import decode as st,donors as d
from codec import SRC
def parse(t):
 # Python path independent of the C++ sliding-window frontier. No initial dictionary.
 # Extend a previously seen bigram; one-character copy if no valid bigram match.
 p=0;nn=len(t);initial={};prev=defaultdict(list);out=[]
 while p<nn:
  m=1;source=initial.get(t[p],-1)
  if p+1<nn:
   for j in prev[t[p:p+2]]:
    if p-j<=m:break
    if t[j+m]!=t[p+m]:continue
    k=2;limit=min(p-j,nn-p)
    while k<limit and t[j+k]==t[p+k]:k+=1
    if k>m:
     m,source=k,j
     if m==nn-p:break
  if source==-1:assert m==1 and t[p]not in initial
  else:assert source+m<=p and t[source:source+m]==t[p:p+m]
  out.append((p,source,m))
  for i in range(p,p+m):
   if t[i]not in initial:initial[t[i]]=i
   if i+1<nn:prev[t[i:i+2]].append(i)
  p+=m
 assert sum(j<0 for i,j,k in out)==len(set(t))
 return out
def z(t):return len(parse(t))
def exact(t):
 # Direct finite optimal parsing, for small test strings only.
 costs=[0]+[len(t)]*len(t)
 for i in range(len(t)):
  costs[i+1]=min(costs[i+1],costs[i]+1)
  for j in range(i+2,min(2*i,len(t))+1):
   if t[i:j] in t[:i]:costs[j]=min(costs[j],costs[i]+1)
 return costs[-1]
def witness(t,table):
 # A constructive *valid parse* of h(t) induced by the source parse. May be suboptimal.
 seq=[table[c]for c in t];ref=''.join(seq)
 offsets=[0]+list(itertools.accumulate(map(len,seq)))
 support=set(t);first={c:parse(table[c])for c in support}
 p=parse(t);generated=[];cost=0;empty=0
 for i,j,n in p:
  if j<0:
   for ix,src,l in first[t[i]]:
    beg=offsets[i]+ix;u=-1 if src<0 else offsets[i]+src
    generated.append((beg,u,l))
  else:
   off=offsets[j];l=offsets[j+n]-off;begin=offsets[i]
   if not l:empty+=1;continue
   generated.append((begin,off,l))
 for i,j,l in generated:
  assert i==cost and l>0
  if j<0:assert l==1
  else:assert j+l<=i and ref[i:i+l]==ref[j:j+l]
  cost+=l
 assert cost==len(ref)
 k=len(support);nullCount=sum(not table[c]for c in support)
 excess=sum(max(0,len(table[c])-1)for c in support)
 narrow=len(p)-k+sum(len(first[c])for c in support)
 weak=len(p)+excess-nullCount
 val=z(ref)
 assert val<=len(generated)==narrow-empty<=narrow<=weak<=len(p)+excess
 return dict(inputLength=len(t),types=k,outputLength=len(ref),nullTypes=nullCount,
   nullOccurrences=sum(not s for s in seq),expansionLetters=excess,zInput=len(p),zOutput=val,
   emptyCopyPhrases=empty,constructive=len(generated),znarrow=narrow,crudeBound=weak,
   sourceHash=sig(t),destinationHash=sig(ref),generatedParseHash=sig(generated))
def control(tag,seq,key):
 a=witness(seq,key);b=witness(seq[::-1],{r:v[::-1]for r,v in key.items()})
 print(tag,a['inputLength'],a['outputLength'],a['nullOccurrences'],a['expansionLetters'],a['zInput'],a['zOutput'],a['constructive'],b['zInput'],b['zOutput'],flush=True)
 return dict(forward=a,backward=b)
def crypt(arr):
 n=0;key=dict(st.KEY);seq=[]
 for i in arr:
  if not i:
   n-=1;key[n]='?' # unknown occupies one unresolved slot; no inferred Latin
   i=n
  seq.append(i)
 return tuple(seq),key
def steno():
 p=(P/'PASINI.txt').read_bytes()
 assert sha(p)=='4a465cdc7dda6366992f860ae4107d9ebf654d1cfb4ac34b97d0456a98d10e61'
 assert sum(max(0,len(x)-1)for x in st.KEY.values())==8
 aa=crypt([st.ABC.index(c)+1 if c!='?'else 0 for c in p.decode() if not c.isspace()])
 out={'Pasini':control('Pasini',*aa)}
 for i,row in enumerate(st.ro(),1):
  bb=crypt([v for u in row for v in u])
  out[f'R{i}']=control(f'R{i}',*bb)
 return out
def corpus():
 data,files=d.corpus();out={n:''.join(w)for n,w in data.items()}
 extra={'Inferno':('divina_commedia.txt','aafa15bbc0644dac7680ce3d0e4494b99775fbc83394cb7ad88145a0f8d6b31e'),
   'Pliny16':('nathist_book16.txt','957909f4982f7ff723dfaaf456678f0a131b844a5c2a8130d8ec75a8740397db')}
 for tag,(name,checksum)in extra.items():
  p=d.ck(d.LAT/'input'/'examples'/name,checksum)
  txt=p.read_text()
  if tag=='Inferno':txt=txt.split('\nPURGATORIO\n')[0]
  out[tag]=d.norm(txt)
 return out,files
def synthetic(t):
 # A constructed, not historical, nomenclator over a real first passage. Retain the
 # full choice side stream; h alone gives plaintext, not exact ciphertext.
 plain=t[:10000]
 longest=['papa','con','quo','et'];rng=random.Random(141107)
 key={1:'',2:''};variants={}
 for v in sorted(set(plain)|set(longest)):
  ids=[len(key)+1,len(key)+2]if len(v)==1 else[len(key)+1]
  for i in ids:key[i]=v
  variants[v]=ids
 rec=[];choices=[];i=0
 while i<len(plain):
  v=next((h for h in longest if plain.startswith(h,i)),plain[i])
  k=rng.choice(variants[v]);null=rng.choice([1,2]) if rng.random()<.085 else None
  if null:rec.append(null)
  rec.append(k);choices.append((len(v),variants[v].index(k),null));i+=len(v)
 recover=''.join(key[z] for z in rec)
 assert plain==recover
 replay=[];i=0
 for size,j,b in choices:
  if b:replay.append(b)
  replay.append(variants[recover[i:i+size]][j]);i+=size
 assert rec==replay
 return tuple(rec),key,sig(choices)
def test():
 words=[''.join(w)for n in range(9)for w in itertools.product('01',repeat=n)]
 for t in words:assert z(t)==exact(t)
 c=0;keys=['','a','b','aa','ab','ba','bb','aba']
 for t in words:
  for u,v in itertools.product(keys,repeat=2):
   witness(t,{'0':u,'1':v});c+=1
 return {'words':len(words),'morphisms':c}
def trans(tag,section,mode):
 # IVTFF fixed stream: no substitution of guesses, no alphabet adaptation.
 path,h=SRC[tag];a=(ROOT/path).read_bytes();assert sha(a)==h
 out=[];loc=[];q='';unc=0;lcount=0
 def emit(symbol):
  out.append(symbol);loc.append(here)
 def space():
  if mode=='joined-space' and out and out[-1]!=' ':emit(' ')
 def strip_units(s):
  return len(re.findall(r"@[0-9]+;|[a-z?']",s))
 for row in a.decode('latin1').splitlines():
  if m:=re.search(r'\$Q=(\w)',row):q=m[1]
  if q!=section:continue
  if not (m:=re.fullmatch(r'<([^.>]+)\.(\d+),.P0>\s*(.*)',row)):continue
  here=m[1]+'.'+m[2];lcount+=1
  s=m[3].replace('<->','|').replace('<~>','?')
  s=re.sub('<[^>]*>','~',s).strip();start=True
  tok=re.findall(r"\[[^\]]+\]|@\d+;|[a-z]+|.",s)
  assert ''.join(tok)==s
  for r in tok:
   if r in ('.','|'):space();start=True
   elif r==',':start=False
   elif r in ('{','}','~'):pass
   elif r=='?'or r[0]=='[':
    n=1 if r=='?' else max(1,max(strip_units(x)for x in r[1:-1].split(':')))
    for _ in range(n):unc+=1;emit('?'+str(unc))
    start=False
   elif r.startswith('@')or r=="'":emit(r);start=False
   else:
    assert re.fullmatch('[a-z]+',r),r
    i=0
    while i<len(r):
     two=r[i:i+2]
     if mode!='raw' and (two in ('ch','sh')or(start and two=='qo')):
      emit(two);i+=2
     else:emit(r[i]);i+=1
     start=False
  space()
 if out and out[-1]==' ':out.pop();loc.pop()
 assert len(out)>20000 and len(out)==len(loc)
 return tuple(out),loc,lcount
def alphabet(t):
 key={x:i for i,x in enumerate(sorted(set(t)))}
 return ''.join(chr(key[x]+1)for x in t)
def input_sections():
 sections={}
 for tag in SRC:
  for sec in ('M','T'):
   for mode in ['raw','joined','joined-space']:
    root=f'{tag}:{sec}:{mode}'
    t,loc,pages=trans(tag,sec,mode);n=len(t)
    for key,lo,hi in [('full',0,n),('first',0,10000),('last',n-10000,n)]:
     label=root+':'+key
     v=t[lo:hi];u=sum(w.startswith('?')for w in v)
     x=alphabet(v)
     sf=parse(x);sb=parse(x[::-1])
     rec={'key':label,'N':len(x),'U':u,'positions':[lo,hi],'rows':[loc[lo],loc[hi-1]],
          'inventory':len(set(v))-u,'sectionLines':pages,'inputHash':sig(v),
          'zForward':len(sf),'zBack':len(sb),'parseF':sig(sf),'parseB':sig(sb)}
     rec['bF']=len(sf)+3*u+8;rec['bB']=len(sb)+3*u+8
     sections[label]=rec
     if key=='full':print(label,n,u,len(sf),len(sb),flush=True)
 return sections
def main():
 b={'toy':test(),'historical':steno()}
 data,files=corpus()
 b['controls']={}
 for label,s in data.items():
  rec,key,trace=synthetic(s);positive=control(label,rec,key)
  b['controls'][label]=dict(N=len(s),charTypes=len(set(s)),inputHash=sig(s),trace=trace,synthetic=positive)
 b['viennaFiles']=files
 saved('checks.json',b)
 saved('sources.json',input_sections())
if __name__=='__main__':main()
