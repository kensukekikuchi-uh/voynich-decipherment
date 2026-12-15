"""Same physical leaf rare triple recurrence. Inputs are pinned public editions."""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
from itertools import product,combinations
from functools import lru_cache
from fractions import Fraction as F
import subprocess,sys,tarfile,os,re,random,json,math,unicodedata
from xml.etree import ElementTree as ET
D=Path(__file__).resolve().parent
C=Path(os.environ.get('LEAF_CACHE','/tmp/voy_rv'))
PRE='b745e7082368318226d3b53fac9c40f6c54d8c7bc69289a71e956afd0c36d5c8'
HASH={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc','IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5','RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782','GC2a-n.txt':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f','F167.xml':'75cfc001be7c2fa1eaeddf78dc9324e76efd5d03e89076e136afc3c8c03a3563','ReF.tgz':'288a478d02de5796d14faa0b669879dc6bf67c47e2d7ee261815e15120b99f0e'}
def sha(b):return sha256(b).hexdigest()
def source(name):
 for base in (C,D.parent,D.parent/'calendar',D.parent/'structure',D.parent.parent/'voy_language'/'abbr'):
  p=base/name
  if p.exists()and sha(p.read_bytes())==HASH[name]:return p
 if '--fetch' not in sys.argv:raise FileNotFoundError(name)
 C.mkdir(exist_ok=True,parents=True);p=C/name
 if name=='F167.xml':
  with tarfile.open(source('ReF.tgz'),'r:gz')as arc:
   b=next(arc.extractfile(f).read() for f in arc if f.isfile() and Path(f.name).name==name)
 else:
  url=('https://zenodo.org/api/records/5793616/files/ReF-v1.0.2.tar.gz/content' if name=='ReF.tgz' else 'https://www.voynich.nu/data/'+name)
  b=subprocess.check_output(['curl','-fsSL','--max-time','360','--retry','2',url])
 assert sha(b)==HASH[name]
 with p.open('xb')as fh:fh.write(b)
 return p
def meta():
 d={};ok=set(range(1,59))|{65,66,87,88,93,94,96,99,100}|set(range(75,85))|set(range(103,117))
 for l in source('ZL3b-n.txt').read_text('latin1').splitlines():
  m=re.match(r'^<f(\d+)([rv])>\s*<! (.*)>',l)
  if not m:continue
  k=int(m[1]);s=m[2];z=dict(re.findall(r'\$(\w)=([^ >]+)',m[3]))
  if k in ok:d[k,s]=tuple(z.get(x,'?')for x in 'QI LHB'.replace(' ',''))
 return d
def voy(name):
 d=meta();lines=defaultdict(list);valid=re.compile(r'[A-Za-z0-9]+' if name.startswith('GC')else r'[a-z]+').fullmatch
 for line in source(name).read_text('latin1').splitlines():
  m=re.match(r'^<(f(\d+)([rv])\.\d+),.P0>\s*(.+)$',line)
  if not m:continue
  loc,f,s,t=m.groups();k=(int(f),s)
  if k not in d:continue
  words=re.sub(r'<![^>]*>|<%>|<\$>','',t).strip().split('.')
  lines[k].append((loc,tuple(w if valid(w)else None for w in words)))
 return d,lines
def halle():
 z=ET.parse(source('F167.xml')).getroot();units=[];ix={};d={};lines=defaultdict(list)
 for t in z.findall('token'):
  parts=t.findall('tok_dipl')
  for part in parts:
   ix[part.get('id')]=len(units)
   w=part.get('utf','')
   units.append(w if w and len(parts)==1 and all(unicodedata.category(c)[0] in 'LM'for c in w) else None)
 last=-1
 for x in z.find('layoutinfo'):
  if x.tag=='page':
   f=int(x.get('no'));s=x.get('side')
   a=next(i for i,j in [(1,22),(82,107),(183,200)]if i<=f<=j)
   d[f,s]=(str(a),'Ha1','de','1','?')
  if x.tag=='line':
   a=x.get('range').split('..');i=ix[a[0]];j=ix[a[-1]]
   assert i==last+1 and j>=i,(i,j,last)
   last=j
   lines[f,s].append((f'f{f}{s}.'+x.get('name'),tuple(units[i:j+1])))
 assert last==len(units)-1
 return d,lines
def occurrences(lines):
 z=defaultdict(list);wc=Counter()
 for n,w in lines:
  wc.update(x for x in w if x)
  for i in range(len(w)-2):
   u=w[i:i+3]
   if all(u):z[u].append(n+':'+str(i+1))
 return dict(z),wc
def signflip(x):
 x=[a for a in x if a]
 if not x:return dict(n=0,draws=1,p=1)
 l=math.lcm(*(a.denominator for a in x));wt=[int(a*l)for a in x];obs=sum(wt);n=len(x)
 if n<=17:
  p=sum(sum(b*c for b,c in zip(wt,u))>=obs for u in product((1,-1),repeat=n))/2**n
  return dict(n=n,draws=2**n,p=p)
 rng=random.Random(102327);t=sum(sum(w if rng.getrandbits(1)else -w for w in wt)>=obs for i in range(20000))
 return dict(n=n,draws=20000,p=(t+1)/20001)
def match(group,ok,cost):
 # Exact general-graph matching by trying the fewest unmatched vertices first.
 @lru_cache(None)
 def inner(v,skip):
  if len(v)==skip:return (0,())
  if len(v)<skip or skip<0:return
  i=v[0];res=[]
  if skip:
   a=inner(v[1:],skip-1)
   if a is not None:res.append(a)
  for m,j in enumerate(v[1:],1):
   if not ok(i,j):continue
   a=inner(v[1:m]+v[m+1:],skip)
   if a is not None:res.append((a[0]+cost(i,j),((i,j),)+a[1]))
  return min(res)if res else None
 for skip in range(len(group)%2,len(group)+1,2):
  z=inner(tuple(sorted(group)),skip)
  if z is not None:
   inner.cache_clear()
   return list(z[1])
def process(ed,metadata,lines):
 z={};wc=Counter();groups=defaultdict(list);eligible=[];loss={}
 for f in sorted(set(k[0] for k in metadata)):
  keys=((f,'r'),(f,'v'))
  if f==10 and ed!='Ha1':loss[f]='discovery';continue
  if any(k not in metadata for k in keys):loss[f]='no_opposite';continue
  a,b=(metadata[k] for k in keys)
  if a[3]not in ('1','2','3','4','5')or a[:4]!=b[:4]:loss[f]='stratum_or_hand';continue
  pairs=[occurrences(lines[k])for k in keys]
  if not all(occ for occ,_ in pairs):loss[f]='no_triples';continue
  for key,(occ,w)in zip(keys,pairs):z[key]=occ;wc.update(w)
  groups[a[:4]].append(f);eligible.append(f)
 freq=Counter()
 for pg in z.values():freq.update({w:len(v)for w,v in pg.items()})
 sizes={k:len(v)for k,v in z.items()}
 def ok(i,j):
  return all(max(sizes[i,s],sizes[j,s])<=2*min(sizes[i,s],sizes[j,s])for s in 'rv')
 def cost(i,j):
  return round(1e12*sum(abs(math.log(sizes[i,s]/sizes[j,s]))for s in 'rv'))
 blocks=sorted(x for fr in groups.values()for x in match(fr,ok,cost))
 matched={i for b in blocks for i in b}
 assert len(matched)==2*len(blocks)
 def faces(k,l):
  both=z[k].keys()&z[l].keys();rare=[w for w in both if freq[w]==2]
  return (len(rare),len(both),sizes[k],sizes[l])
 def orbits(i,j):
  return [('true',[(i,'r',i,'v'),(j,'r',j,'v')]),
        ('cross',[(i,'r',j,'v'),(j,'r',i,'v')]),('same',[(i,'r',j,'r'),(i,'v',j,'v')])]
 def nraw(pairs):
  return [faces((i,s),(j,t))for i,s,j,t in pairs]
 def rate(rows,idx=0,plus=0):
  return sum((F((r[idx]+plus)*10**6,(r[2]+plus)*(r[3]+plus))for r in rows),F(0))/len(rows)if rows else F(0)
 recs=[];controls=defaultdict(list);xrate=defaultdict(list)
 for i,j in blocks:
  d={n:nraw(a)for n,a in orbits(i,j)}
  for k in d:controls[k]+=d[k]
  for ix,label in enumerate(('rare','all')):
   for ref in ('cross','same'):xrate[label+'_'+ref].append(rate(d['true'],ix)-rate(d[ref],ix))
  recs.append([i,j,d])
 def stats(rows):
  return dict(pairs=len(rows),rare=sum(a for a,b,c,d in rows),all=sum(b for a,b,c,d in rows),possible=sum(c*d for a,b,c,d in rows),rare_rate=float(rate(rows)),all_rate=float(rate(rows,1)))
 context=[]
 for g in groups.values():
  for i,j in combinations(g,2):
   if not ok(i,j):continue
   if j==i+1:controls['adjacent'].append(faces((i,'v'),(j,'r')))
   if ed!='Ha1' and metadata[i,'r'][-1]==metadata[j,'r'][-1]!='?':
    controls['conjugate'].extend(nraw(dict(orbits(i,j))['cross']))
   for s,t in ('rv','vr','rr','vv'):
    u=(i,s);v=(j,t)
    for w in sorted(z[u].keys()&z[v].keys()):
     if freq[w]==2:context.append([i,s,j,t,' '.join(w),z[u][w],z[v][w]])
 hits=[]
 for f in eligible:
  a=z[f,'r'];b=z[f,'v']
  for t in sorted(a.keys()&b.keys()):
   hits.append(dict(f=f,triple=' '.join(t),frequency=freq[t],wordfreq=[wc[w]for w in t],one_rare_word=any(wc[w]==2 for w in t),r=a[t],v=b[t],matched=f in matched))
 stress={}
 for m in [1,3,5,10]:
  vals=[]
  for j,(i,k,d) in enumerate(recs):
   # A novel type on i.r and i.v; i is the first (lower ordinal) leaf in block j.
   if j<m:
    tr=d['true'];cr=d['cross']
    a=(rate(tr[:1],plus=1)+rate(tr[1:]))/2
    b=rate([(w,t,n+1,k) if di==0 else(w,t,n,k+1) for di,(w,t,n,k)in enumerate(cr)])
   else:a=rate(d['true']);b=rate(d['cross'])
   vals.append(a-b)
  stress[m]=dict(inserted=min(len(recs),m),**signflip(vals))
 return dict(corpus=ed,excluded=loss,eligible=eligible,matched=sorted(matched),groups={'_'.join(a):b for a,b in groups.items()},
         ntypes=len(freq),triples=sum(freq.values()),raretypes=sum(v==2 for v in freq.values()),
         controls={k:stats(v)for k,v in controls.items()},signed={k:dict(**signflip(v),mean=float(sum(v,F(0))/len(v)))for k,v in xrate.items()},
         all_hits=hits,rare_other_faces=context,artificial=stress,blocks=recs)
def main():
 assert sha((D/'before.md').read_bytes())==PRE
 assert match([1,2,3,4],lambda i,j:(i,j)not in {(3,4)},lambda i,j:1)==[(1,3),(2,4)]
 assert signflip([F(1)]*5)['p']==1/32
 out={}
 for f in ['ZL3b-n.txt','IT2a-n.txt','GC2a-n.txt','RF1b-e.txt','F167.xml']:
  name=f[:2]if f.endswith('txt') else 'Ha1'
  d=process(name,*(voy(f)if name!='Ha1'else halle()));out[name]=d
  print(name,len(d['eligible']),len(d['blocks']),d['triples'],d['raretypes'],len(d['all_hits']))
  print('controls:',{k:(v['pairs'],v['rare'],v['all'])for k,v in d['controls'].items()},d['signed']['rare_cross'])
  if name=='ZL':print('same folio hits',d['all_hits'][:12],d['artificial'])
 b=json.dumps(out,ensure_ascii=False,indent=1,sort_keys=True)+'\n'
 if '--make' in sys.argv:(D/'scores.json').write_text(b)
 else:assert (D/'scores.json').read_text()==b
if __name__=='__main__':main()
