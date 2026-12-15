"""Source locks, facsimile-independent p.23 and LL transducers, edition-specific cluster readers."""
from pathlib import Path
import collections,hashlib,itertools,json,os,re,sys,unicodedata
from functools import lru_cache
import fitz
C=Path(os.environ.get('VM_ASC','.'))
D=Path(os.environ.get('VOY_MARG_DATA','../../voy_marginal'))
R=Path(os.environ.get('VM_ROOT','..'))
edits={'ZL':R/'ZL3b-n.txt','IT':R/'calendar/IT2a-n.txt','RF':R/'calendar/RF1b-er.txt'}
pdfpath=C/'51Vatne.pdf'
def load(name):return json.loads(Path(name).read_text())
def save(name,x):Path(name).write_text(json.dumps(x,ensure_ascii=False,indent=1,sort_keys=True)+'\n')
def digest(v):return hashlib.sha256(v.encode() if type(v)==str else v).hexdigest()
def validate():
 for k,obj in load('SOURCES.json').items():
  pre,p=k.split(':')
  f={'C':C,'R':R,'D':D}[pre]/p
  assert f.stat().st_size==obj['bytes'] and digest(f.read_bytes())==obj['sha256'],str(f)
def clean(s):return ''.join(x for x in unicodedata.normalize('NFC',s) if x.isalpha())
def code(s):return clean(s).lower()
def latin(s):return code(s).replace('ſ','s')
def ij(s):return latin(s).translate(str.maketrans('jv','iu'))
def sk(s):return re.sub('[aeiouywjvæéí]','',latin(s))
K=load('p23.json')
L=load('LL.json')
H=load('Place.json')
assert set(H)==set(L)==set(K)
LL={}
for key,(stems,side) in L.items():
 cand=set()
 for b in stems.split():
  for v in ('','e','i','ei','ai'):
   if not side:cand.add(b)
   if 'R' in side:cand.add(b+v)
   if 'L' in side:cand.add(v+b)
 LL[key]=sorted(cand)
modes={'literal':{k:[v] for k,v in K.items()},'fold':{k:[v.lower()] for k,v in K.items()},'ll':LL,
 'ij':{k:sorted(set(map(ij,v)))for k,v in LL.items()},'sk':{k:sorted(set(map(sk,v)))for k,v in LL.items()}}
def target(t,m):return {'literal':clean,'fold':latin,'ll':latin,'ij':ij,'sk':sk}[m](t)
def atoms(s,p):
 for k in (3,2,1):
  if p+k<=len(s) and s[p:p+k] in K:yield s[p:p+k]
def greedy(s):
 acc=[];i=0
 while i<len(s):
  x=next(atoms(s,i),None)
  if not x:return None
  acc.append(x);i+=len(x)
 return tuple(acc)
def out(a):return ''.join(K[k]for k in a)if a is not None else None
def fits(s,t,m='literal',witness=False):
 """Exact finite reachability, all source factorizations. Each step consumes at least one source symbol."""
 tg=target(t,m); table=modes[m]
 if tg=='' or not s:return None if witness else False
 @lru_cache(None)
 def dp(i,j):
  if i==len(s):return () if j==len(tg) else None
  for k in atoms(s,i):
   for v in table[k]:
    if tg.startswith(v,j):
     w=dp(i+len(k),j+len(v))
     if w is not None:return ((k,v),)+w
  return None
 ans=dp(0,0)
 return ans if witness else ans is not None
def diagnostics(s):
 a=greedy(s)
 if a is None:return None
 return [i+1 for i,k in enumerate(a) if ('S' if len(a)==1 else 'B' if i==0 else 'E' if i==len(a)-1 else 'M') not in H[k] or k=='q' and (i+1==len(a) or a[i+1]!='o')]
def fields(p):
 spans=[(s['origin'][0],s['origin'][1],s['font'],s['text']) for b in p.get_text('dict',flags=0)['blocks'] if 'lines'in b for line in b['lines']for s in line['spans']if s['text'].strip()]
 return spans
def first_table(p):
 # One table, one mechanical baseline. No changing source rows after comparison.
 spans=fields(p)
 if not any(w.strip()=='Cipher' and y<190 for x,y,f,w in spans):return {}
 rects=[a['rect']for a in p.get_drawings() if a['rect'].height>140 and a['rect'].width<1]
 x=sorted({round(v.x0,1)for v in rects})
 if len(x)<4:return dict(norules=True)
 top=min(a.y0 for a in rects)
 cols=[sorted([(round(y,2),round(xx,2),fn,t)for xx,y,fn,t in spans if x[i]<xx<x[i+1] and top+1<y<518]) for i in range(3)]
 def grp(c):
  a=[]
  for y,u,f,w in c:
   if not a or y-a[-1][0]>3:a.append([y,[]])
   a[-1][1].append((u,f,w))
  return [(y,' '.join(w.strip() for u,f,w in sorted(x)).strip(),'+'.join(dict.fromkeys(f for u,f,w in sorted(x))))for y,x in a]
 q=[grp(c) for c in cols]
 fo=q[0][0][1] if q[0] else ''
 r1=next((v for v in q[0][1:] if v[1].strip().strip('/').strip()),(None,'',''))
 a,b=[h[0] if h else (None,'','')for h in q[1:]]
 return dict(folio=fo,pos=r1[1],cipher=a[1],tr=b[1],font=a[2],ay=a[0],by=b[0],py=r1[0],top=round(top,1),cols=q)
def get_tables(doc):
 return {i:first_table(doc[i-1])for i in range(63,324,2)}
def source_44(doc):
 p=doc[43]
 s=fields(p)
 ans=[]
 for x,y,font,w in s:
  if not 'Voynich' in font:continue
  c=''.join(z[3]for z in sorted(s) if 10<=z[1]-y<=17)
  ans.append((w,c))
 assert len(ans)==6
 return ans
def body(path):
 outer=collections.defaultdict(dict);positions=collections.defaultdict(dict)
 par=0;t=0
 for ln in path.read_text(encoding='latin1').splitlines():
  m=re.match(r'^<f(\d+[rv]\d*)\.(\d+),.P0>\s*(.+)$',ln)
  if not m:continue
  face,no,raw=m.groups();no=int(no)
  if not outer[face]:par=0;t=0;lastend=False
  if not par or '<%>' in raw or lastend:par+=1;t=0
  lastend='<$>' in raw
  t+=1
  assert no not in outer[face]
  outer[face][no]=raw
  positions[face][par,t]=no
 return outer,positions
def form(raw):
 raw=re.sub(r'<[~-]>','.',raw)
 raw=re.sub(r'<[^>]*>','',raw)
 raw=re.sub(r'\{[^}]*\}|\[[^]]*\]','?',raw)
 return re.sub('[!%]','',raw)
def choices(raw):
 t=form(raw)
 parts=t.split(',')
 for marks in itertools.product(('.', ''),repeat=len(parts)-1):
  x=parts[0]+''.join(a+b for a,b in zip(marks,parts[1:]))
  yield tuple(j for j in x.split('.') if j)
def plain(tok):return bool(re.fullmatch('[a-z]+',tok))
def pathwords(raw):return tuple(sorted(set(choices(raw))))
