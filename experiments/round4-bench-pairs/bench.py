"""Score a predeclared transposition using labels only; 67 entirely excluded."""
from collections import Counter,defaultdict
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from itertools import combinations
import hashlib,json,random,re,subprocess,sys,os
D=Path(__file__).resolve().parent
Z={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc','IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5','RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
def dig(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert dig(D/'before.md')=='3539f71ee4c42120ab15bd34c5f2c7867ffacfac6b63106b468cf3acfedfba12'
def raw(n):
 q=Path(os.environ.get('BENCH_CACHE','/tmp/voy_bench'))
 p=next((x for x in (q/n,D.parent/n,D.parent/'structure'/n)if x.exists() and dig(x)==Z[n]),None)
 if p is None and '--fetch' in sys.argv:
  q.mkdir(parents=True,exist_ok=True); p=q/n;assert not p.exists()
  u='https://www.voynich.nu/data/'+n
  b=subprocess.check_output(['curl','-fsSL','--max-time','120','--retry','2',u]);assert hashlib.sha256(b).hexdigest()==Z[n]
  p.write_bytes(b)
 if not p:raise FileNotFoundError(n)
 return p.read_bytes().decode('latin1')
def data(n):
 out={};bad=set();prev=None
 for line in raw(n).splitlines():
  m=re.match(r'^<(f(\d+)([rv])(\d*)\.(\d+)),(.)(L\w)>\s*(.*)$',line)
  if not m:continue
  key,f,face,p,num,s,k,w=m.groups()
  if s=='+':
   bad.add(key)
   if prev and prev.split('.')[0]==key.split('.')[0]:bad.add(prev)
  prev=key
  assert key not in out
  out[key]=(int(f),face,int(p or '0'),k,re.sub(r'<![^>]*>','',w).strip())
 return out,bad
def group(f,k):
 for name,lo,hi,types in [('astro',68,69,('Ls','L0','La')),('zodiac',70,73,('Lz',)),('figures',75,84,('Ln','Lt')),('pharma',88,89,('Lc','Lf')),('pharma',99,102,('Lc','Lf'))]:
  if lo<=f<=hi and k in types:return name
@dataclass(frozen=True)
class Record:
 id:str
 f:int
 face:str
 p:int
 k:str
 reg:str
 w:str
@dataclass(frozen=True)
class Pattern:
 G:str
 kind:str
 off:int
 plain:str
def pat(w):
 m=list(re.finditer(r'(?=(c[ktpf]h|[ktpf]ch))',w))
 if len(m)!=1:return
 b=m[0].start();t=m[0][1]
 if not (0<b<len(w)-3):return
 v=t[1] if t.startswith('c') else t[0]
 return Pattern(v,'cross' if t.startswith('c') else 'serial',b,w[:b]+'['+v+']'+w[b+3:])
def records(strict):
 (z,zb),(i,ib),(r,rb)=[data(n)for n in Z];a=[]
 for key,(f,face,p,k,w) in z.items():
  g=group(f,k)
  if not g or key in zb:continue
  if strict:
   if key in ib|rb or key not in i or key not in r:continue
   if not re.fullmatch('[a-z]+(?:,[a-z]+)*',w):continue
   t=w.replace(',','')
   if not i[key]==r[key]==(f,face,p,k,t):continue
   a.append(Record(key,f,face,p,k,g,t))
  else:
   for j,t in enumerate(w.split('.')):
    if re.fullmatch('[a-z]+(?:,[a-z]+)*',t):a.append(Record(key+':'+str(j+1),f,face,p,k,g,t.replace(',','')))
 return a
def relation(a,b):
 if a.reg!=b.reg:return
 if a.f==b.f and a.face==b.face:
  if a.p==b.p:return 'same_other' if a.k!=b.k else None
  if not (a.p and b.p):return
  return ('near' if abs(a.p-b.p)==1 else 'gap')+('_other'if a.k!=b.k else '')
 if a.f==b.f:return 'back'+('_other'if a.k!=b.k else '')
 if abs(a.f-b.f)>=2:return 'far'+('_other'if a.k!=b.k else '')
def comp(a,b):
 x=pat(a);y=pat(b)
 if not x or not y or x.G!=y.G or x.kind==y.kind:return (False,)*4
 eq=len(a)==len(b) and x.off==y.off
 return True,eq,eq and (a[0],a[-1])==(b[0],b[-1]),x.plain==y.plain
def assess(v):
 patlist=[pat(x.w)for x in v]
 stats=defaultdict(Counter);hits=[];checks=[];strata=defaultdict(list);edges=defaultdict(list)
 for j,x in enumerate(v):
  z=patlist[j]
  if z:strata[(x.reg,x.k,z.kind,z.G,len(x.w),z.off)].append(j)
 for i,j in combinations(range(len(v)),2):
  x,y=v[i],v[j];rel=relation(x,y)
  if not rel:continue
  q=stats[x.reg+'-'+rel];q['slots']+=1
  if x.w==y.w:
   q['exact']+=1
   if rel.startswith('near'):checks.append([x.id,y.id,x.w])
  if not patlist[i] or not patlist[j]:continue
  aa,bb,cc,dd=comp(x.w,y.w)
  if aa:q['opposite']+=1
  if bb:
   q['length_offset']+=1;edges[rel].append((i,j))
  if cc:q['ends']+=1
  if dd:
   q['hits']+=1;hits.append([x.reg,rel,x.id,y.id,x.w,y.w,patlist[i].plain])
 # Simulated identity check only: replacing one already legitimate counterpart by the exact derived string.
 # No corpus write. Keeps G + offset + length; clips diagnostics to candidates actually eligible.
 forced=Counter()
 for e,ij in edges.items():
  for i,j in ij:
   a=v[i];b=v[j];z=patlist[i]
   exp=a.w[:z.off]+(('c'+z.G+'h')if z.kind=='serial'else z.G+'ch')+a.w[z.off+3:]
   if comp(a.w,exp)[3]:forced[e]+=1
 # Additional implementation test after seeing zero length-compatible close pairs.
 # At each opposed close slot independently force its right record to be a copy with transposed
 # motif, even if this entails a *different length* for the right token. Not a power estimate.
 synthetic=[]
 for i,j in combinations(range(len(v)),2):
  if patlist[i] is None or patlist[j] is None:continue
  a=v[i];b=v[j]
  if relation(a,b)!='near' or not comp(a.w,b.w)[0]:continue
  z=patlist[i];exp=a.w[:z.off]+(('c'+z.G+'h') if z.kind=='serial' else z.G+'ch')+a.w[z.off+3:]
  if exp==b.w:continue
  assert comp(a.w,exp)==(True,)*4
  synthetic.append([a.id,b.id,a.w,b.w,exp,len(exp)-len(b.w)])
 tax=Counter(x.reg+':'+p.kind for x,p in zip(v,patlist) if p)
 rng=random.Random(192014);perm={}
 for rel,ij in edges.items():
  g=[ps for ps in strata.values() if len(ps)>1];base=[key.plain if key else '' for key in patlist];out=Counter()
  for _ in range(5000):
   keys=base.copy()
   for ps in g:
    words=[base[k]for k in ps];rng.shuffle(words)
    for k,w in zip(ps,words):keys[k]=w
   out[sum(keys[i]==keys[j]for i,j in ij)]+=1
  perm[rel]=dict(out)
 return dict(labels=len(v),counts=Counter(x.reg for x in v),forms=tax,eligibility=stats,hits=hits,near_exact=checks,insertions=forced,artificial_only=synthetic,permutations=perm,forms_by_locus=[(x.id,x.w,key.kind)for x,key in zip(v,patlist)if key])
def run():
 assert comp('okchosam','ockhosam')==(True,)*4
 for a,b in [('okchosam','ochkosam'),('okchosam','octhosam'),('okchosam','ockhosai'),('kchosam','ckhosam'),('okch','ockh'),('okchoskcham','ockhoskcham'),('okchosam','okchosam')]:assert not comp(a,b)[-1]
 d={mode:assess(records(mode=='three'))for mode in ('three','ZL')}
 for k,z in d.items():
  print(k,z['counts'],z['forms'])
  for rel in ['near','near_other','same_other','gap','back','far','far_other']:
   x=sum((Counter(t) for h,t in z['eligibility'].items() if h.split('-')[-1]==rel),Counter())
   print(rel,*[x[b] for b in ('slots','exact','opposite','length_offset','ends','hits')],z['permutations'].get(rel,{}))
  print('hits',z['hits'][:8]);print('near exact',z['near_exact'][:3])
 dataout=json.dumps(d,indent=1,sort_keys=True)+'\n'
 if '--make' in sys.argv:(D/'summary.json').write_text(dataout)
 else:assert (D/'summary.json').read_text()==dataout
if __name__=='__main__':run()
