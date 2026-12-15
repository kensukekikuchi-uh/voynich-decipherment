"""Fixed transcription and legend. No discretionary filtering or language-model ranking."""
from pathlib import Path
from urllib.request import urlopen
from collections import defaultdict,Counter
from functools import lru_cache
from itertools import product
import hashlib,sys,re,os,json
H=Path(__file__).resolve().parent;D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(name):return json.loads((H/name).read_text())
def check(name):
 for s in (H/name).read_text().splitlines():
  h,n=s.split();assert sha(H/n)==h, n
check('frozen.txt');check('second.lock')
mappings=load('bridge.json')
def tx(s):
 spec=load('transcriptions.json')[s];fn=spec['source']
 p=next((p/fn for p in (D,H.parent,H.parent/'structure') if (p/fn).exists()),D/fn)
 if not p.exists() and '--fetch' in sys.argv:
  D.mkdir(exist_ok=True,parents=True)
  b=urlopen('https://www.voynich.nu/data/'+fn,timeout=60).read()
  if hashlib.sha256(b).hexdigest()!=spec['sha256']:raise ValueError(fn)
  p.write_bytes(b)
 if sha(p)!=spec['sha256']:raise ValueError(fn)
 return p.read_text('latin1').splitlines()
def herbal():
 return {m[1] for x in tx('ZL') if (m:=re.match('^<f([^>.]+)>.*[$]I=H',x))}
def corpus(s):
 # Include all numeric folio names (incl. suffix panels) and fRos if P0 exists.
 # Keep invalid tokens as obstructions rather than joining over them.
 rows=defaultdict(list)
 for line in tx(s):
  m=re.fullmatch(r'<f([0-9]+[rv][0-9]*|Ros)\.([^,>]+),.([A-Z][a-z0-9])>\s*(.*)',line.strip())
  if not m:continue
  page,n,typ,raw=m.groups()
  if typ!='P0':continue
  clean=re.sub(r'<(?:![^>]*|%|\$)>','',raw).translate(str.maketrans('','','{} '))
  words=re.split(r'\.|<->|<~>',clean)
  for i,w in enumerate(words):rows[page].append((n,i+1,w))
 return dict(rows)
def windows(rows):
 for i,(l,a,x) in enumerate(rows):
  for j in range(i,min(i+3,len(rows))):
   r,b,w=rows[j]
   if not re.fullmatch('[a-z]+',w):break
   yield (l,a,r,b),tuple(z for _,_,z in rows[i:j+1])
MODES=['strict','notes','uncertain']
def make(m):
 b={k:[v] for k,v in mappings['strict'].items()}
 for k in MODES[1:MODES.index(m)+1]:
  for p,vs in mappings[k].items():b.setdefault(p,[]).extend(vs)
 keys=sorted(b,key=lambda z:(-len(z),z))
 return b,keys
PAIRS={m:make(m) for m in MODES}
@lru_cache(maxsize=None)
def parse(w,m):
 b,keys=PAIRS[m]
 seq=[]
 while w:
  p=next((k for k in keys if w.startswith(k)),None)
  if p is None:return ()
  seq.append(b[p]);w=w[len(p):]
 return tuple(''.join(x) for x in product(*seq))
def ava(seq,m):
 return {''.join(x) for x in product(*(parse(w,m) for w in seq))}
def bag(x):return ''.join(sorted(x))
def assert_core():
 assert ava(['orchochor'],'strict')=={'orcocor'}
 assert ava(['choldain'],'strict')==ava(['chol','dain'],'strict')=={'coiban'}
 assert ava(['chol','daiin'],'strict')=={'coibam'}
 assert ava(['otaiin'],'strict')=={'olam'}
 assert ava(['oaiir'],'strict')=={'oaiir'}
 assert not ava(['ky'],'strict')
 assert not ava(['@163;s'],'strict')
 assert ava(['ee'],'strict')=={'u'}
 assert ava(['e','e'],'strict')=={'ee'}
 assert not ava(['ch?l','dain'],'uncertain')
 assert bag('orb')==bag('rob')!=bag('rrob')
 assert [w for loc,w in windows([('1',1,'ch'),('1',2,'?'),('2',1,'o'),('3',1,'l')])]==[('ch',),('o',),('o','l'),('l',)]
assert_core()
