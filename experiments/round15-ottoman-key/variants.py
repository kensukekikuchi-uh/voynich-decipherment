"""Exploratory alternative delimiters and direct locate comparison; read-only in data dir."""
import hashlib,json,itertools,sys,os,re,io,zipfile,csv,math
from collections import Counter,defaultdict
from pathlib import Path
from urllib.request import urlopen,Request
H=Path(__file__).resolve().parent;D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
J=lambda p:json.loads(p.read_text())
for ln in (H/'locked-variant.txt').read_text().splitlines():
 h,n=ln.split();assert hashlib.sha256((H/n).read_bytes()).hexdigest()==h
p=J(H/'plan.json');ro=J(H/'results.json')
z=zipfile.ZipFile(D/'m15sha.zip');assert z.comment.decode()==p['commit']
def raw(q):
 fn=next(s for s in z.namelist() if s.endswith('/'+q));b=z.read(fn);assert hashlib.sha256(b).hexdigest()==ro['hashes'][q]
 return b.decode()
prep='o qo ch sh da ok ot ol so yk yt sa y po to do al ar s d k t'.split()
post='y dy edy eedy ain in an on ey hy ry ly my sy ky ty al ol ar or am em n s r l m d g'.split()
def slots(w):
 a=max(['']+[t for t in prep if w.startswith(t) and w!=t],key=len);w=w[len(a):]
 b=max(['']+[t for t in post if w.endswith(t)and t!=w],key=len)
 return a,w[:-len(b)] if b else w,b
lex={v['root']:v['meaning_core']for v in json.loads(raw('lexicon/voynich_ottoman_lexicon_top500.json'))}
r0=raw('data/voynich_raw.txt')
entries=list(csv.reader(io.StringIO(raw('results/voynich_full_sequence.csv'))))[1:]
for t in entries:assert slots(t[3])==tuple('' if q=='[NONE]'else q for q in t[4:])
def text(s,comma,skip):
 data=defaultdict(list)
 for ln in s.splitlines():
  m=re.fullmatch('<(f[0-9]+[rv][0-9]*|fRos)[.]([^>,]+),[^>]*>(.*)',ln)
  if not m:continue
  k,n,body=m.groups()
  for x in re.split(r'[.;\s]+',re.sub('<[^>]*>','',body).replace(',','.' if comma else '')):
   if skip and '?'in x:continue
   w=''.join(q for q in x.lower()if q.isalpha())
   if w:data[(k,n)].append(w)
 return data
def distrib(s):
 words=[(f,w)for (f,n),ls in s.items() for w in ls]
 fr=Counter(slots(w)[1]for f,w in words)
 return dict(n=len(words),types=len({w for f,w in words}),stems=len(fr),hit=sum(v for k,v in fr.items()if k in lex),matches=dict((q,int(fr[q])) for q in ('fachy','ach')))
def lcs(a,b):
 v=[0]*(1+len(a))
 for w in b:
  q=[0]
  for i,t in enumerate(a):
   q.append(max(q[i],v[i+1],v[i]+int(w==t)))
  v=q
 return v[-1]
variants={};comparisons={}
paper=raw(p['paper']).splitlines()
queries={};gl={}
for f,j in ro['examples']['rows'].items():
 i=j['paper_line_no']-1
 queries[f]=paper[i].split(r'\texttt{')[1].split('}')[0].split()
 gl[f]=[u.lower().split('+') for u in re.findall(r'\[([^\]]+)\]',paper[i+1].split(r'\texttt{')[1])]
for comma,skip in itertools.product((True,False),repeat=2):
 name=('split'if comma else 'join')+('_skip' if skip else '_strip')
 obj=text(r0,comma,skip);variants[name]=distrib(obj)
 if name=='split_strip':assert [q for k,v in obj.items()for q in v]==[t[3]for t in entries]
 for f,qs in queries.items():
  a=obj.get((f,'1'),[]);b=[w for (q,_),ls in obj.items()if q==f for w in ls]
  same=any(b[i:i+len(qs)]==qs for i in range(1+len(b)-len(qs)))
  comparisons.setdefault(f,{})[name]=dict(n=len(a),lcs=lcs(qs,a),is_subseq=lcs(qs,a)==len(qs),contiguous_on_leaf=same)
def compare_external(fn,sha):
 f=next((h/fn for h in (D,H.parent,H.parent/'structure') if (h/fn).exists()),None)
 if f is None and '--fetch'in sys.argv:
  f=D/fn
  with urlopen(Request('https://www.voynich.nu/data/'+fn,headers={'User-Agent':'VoynichControl/1.0'}),timeout=100)as r:data=r.read()
  assert hashlib.sha256(data).hexdigest()==sha;f.write_bytes(data)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==sha
 ext={}
 for k,qs in queries.items():
  ls=[line for line in f.read_text('latin1').splitlines() if line.startswith('<'+k+'.1,')]
  if not ls:ext[k]=None;continue
  # Preserve all alternatives as an opaque token rather than cherry-pick one.
  assert len(ls)==1
  rawline=ls[0];stripped=re.sub(r'<[^>]+>','',rawline.replace('<->','.')).strip().replace('{','').replace('}','')
  q=[x.replace(',','') for x in stripped.split('.')if x]
  ext[k]={'locus':rawline.split('>')[0][1:],'n':len(q),'initial':q[0]if q else None,'equal':q==qs,'lcs':lcs(q,qs)}
 return ext
ed=J(H.parent/'round13-pahlavi'/'transcriptions.json')
ext={k:compare_external(ed[k]['source'],ed[k]['sha256'])for k in ['IT','VT','ZL','RF']}
rawg=[]
for f,qs in queries.items():
 for i,w in enumerate(qs):
  a,r,b=slots(w);z=lex.get(r)
  choices=[s.strip().lower()for s in z.split('(')[0].split(',')]if z else []
  rawg.append((f,w,any(q in choices for q in gl[f][i])))
def sim(x):
 _,fid,ln,w,pr,r,suf=x
 cp=lex[r].split('(')[0].split(',')[0].strip()if r in lex else '[UNKNOWN / Hapax: '+r+']'
 return [w,pr+'-'+r+'-'+suf,'['+pr+'+'+cp+'+'+suf+']']
src=['f1r','f57r','f57v','f86v4','f103r']
out={'variants':variants,'locations':comparisons,'other_editions':ext,'synonym_hits':[[f,w]for f,w,t in rawg if t],
     'f1r1_first':sim(entries[0]),'immutable_examples':{f:{'source_no':[i for i,v in enumerate(r0.splitlines(),1)if v.startswith('<'+f+'.1,')],'source_id':next(e[0]for e in entries if e[1]==f)}for f in src}}
print(variants);print(out['synonym_hits'],out['f1r1_first']);print({k:[v['split_strip'],v['join_strip']] for k,v in comparisons.items()});print(out['immutable_examples'])
(H/'variants.json').write_text(json.dumps(out,sort_keys=True,indent=1,ensure_ascii=False)+'\n')
