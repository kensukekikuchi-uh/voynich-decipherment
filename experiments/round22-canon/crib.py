"""Find which native EVA signatures CAN produce the author's published recurrence pattern.
No inference of the author's unpublished key or of Latin glosses. Only indicator/count data.
"""
import hashlib,sys,json,os,re,itertools
from pathlib import Path
from urllib.request import urlopen,Request
H=Path(__file__).resolve().parent;D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
def sha(b):return hashlib.sha256(b).hexdigest()
def lock(f='LOCK'):
 for line in (H/f).read_text().splitlines():
  h,k=line.split();assert sha((H/k).read_bytes())==h,k
def read(k):return json.loads((H/k).read_text())
def save(k,v):
 s=json.dumps(v,ensure_ascii=False,indent=2)+'\n';p=H/k
 if '--save' in sys.argv:p.write_text(s)
 else:assert p.read_text()==s,k
def source(k):
 m=read("sources.json")[k]
 p=next((b/k for b in [D,H.parent,H.parent/'structure'] if (b/k).exists()),D/k)
 if not p.exists() and '--fetch' in sys.argv:
  D.mkdir(exist_ok=True,parents=True)
  d=urlopen(Request(m['url'],headers={'User-Agent':'Academic manuscript comparison 1.0'}),timeout=120).read()
  assert sha(d)==m['sha256'],k
  p.write_bytes(d)
 assert sha(p.read_bytes())==m['sha256'],k
 return p
neg=['f'+str(i)+s for i in [9,11,13,14,15,16]for s in 'rv']
training={'T':['f58r','f67r1'],'C':['f34r']}
validation={'T':['f82r','f88v','f99r'],'C':['f57r']}
def stream(edition='ZL',subset=None):
 k,=[n for n in read('sources.json')if n.startswith(edition) and n.endswith('.txt')]
 for line in source(k).read_text('latin1').splitlines():
  q=re.fullmatch(r'<((f[^.,>]+)\.[^,>]+),.([A-Z][a-z0-9])>\s*(.*)',line.strip())
  if not q:continue
  n,f,cls,t=q.groups()
  if subset is not None and f not in subset:continue
  if cls=='Lx' or n=='f89v2.26':continue
  z=re.sub(r'<(?:![^>]*|[%$])>','',t)
  z=re.sub(r'<[-~]>','.',z)
  z=re.sub(r'\[[^\]]*\]|@\d+;','?',z)
  z=re.sub(r'[{} ]','',z)
  z=re.sub(r'[^a-z.,]','?',z)
  yield (f,n,cls[0],z)
def tokens(z,mode):
 if mode=='full':return z.replace(',','').split('.')
 if mode=='cut':return re.split('[.,]',z)
 if mode=='sub':return [z.replace(',','').replace('.','')]
 raise ValueError(mode)
def count(z,target,mode):
 if mode=='sub':return sum(tokens(z,mode)[0].startswith(target,k) for k in range(len(tokens(z,mode)[0])))
 return tokens(z,mode).count(target)
def origin(D,tgt,mode):
 if tgt=='T':
  z=next(t for f,n,cl,t in D if f=='f17r' and n=='f17r.1' and cl=='P')
  w=[''.join(tokens(z,'full')[:3])] if mode=='sub' else tokens(z,mode)[:3]
 else:
  w=list(itertools.chain.from_iterable(tokens(t,mode)for f,n,cl,t in D if n in {'f17r.4','f17r.5','f17r.6'} and cl=='P'))
 if mode=='sub':
  w=[s[i:i+j]for s in w for j in range(2,8)for i in range(0,len(s)-j+1)]
 return sorted(set(a for a in w if a and '?' not in a),key=lambda x:(-len(x),x))
def census(D,w,mode):
 counts={};pos=[]
 for f,n,cl,t in D:
  if (f in neg or f=='f17r') and cl!='P':continue
  total=count(t,w,mode)
  if total:
   counts[f]=counts.get(f,0)+total;pos.append([n,cl,total])
 return counts,pos
def train(tgt):
 ref=training[tgt]
 D=list(stream('ZL',set(neg+['f17r']+ref)))
 assert {f for f,n,cl,t in D}==set(neg+['f17r']+ref)
 res={}
 for mode in ['full','cut','sub']:
  cand=origin(D,tgt,mode);wins=[];aud={}
  for w in cand:
   c,loc=census(D,w,mode)
   x=[c.get('f17r',0),sum(c.get(f,0)for f in neg)]+[c.get(f,0)for f in ref]
   aud[w]=x
   if x[0]==1 and x[1]==0 and all(i>0 for i in x[2:]):
    wins.append({'candidate':w,'locations':loc})
  res[mode]={'eligible':wins,'counts_f17_12negative_then_training':aud}
 return {'training':ref,'modes':res}
if __name__=='__main__':
 lock()
 o={r:train(r)for r in training}
 save('training.json',o)
 for k,z in o.items():
  for mode,a in z['modes'].items():print(k,mode,[x['candidate']for x in a['eligible']],a['counts_f17_12negative_then_training']if mode=='full' else '')
