"""Independently evaluate stated token and label positions; parse source as text only."""
from pathlib import Path
import os,sys,re,itertools,json,ast,hashlib
from collections import Counter,defaultdict
from urllib.request import urlopen,Request
H=Path(__file__).resolve().parent;D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
def read(k):return json.loads((H/k).read_text())
def save(k,v):
 s=json.dumps(v,ensure_ascii=False,indent=2)+'\n'
 if '--save' in sys.argv:(H/k).write_text(s)
 else:assert (H/k).read_text()==s,k
def sha(b):return hashlib.sha256(b).hexdigest()
def lock(name='LOCK'):
 for line in (H/name).read_text().splitlines():
  h,f=line.split();assert sha((H/f).read_bytes())==h,f
def source(k,index='corpus.json'):
 m=read(index)[k]
 p=next((z/k for z in [D,H.parent,H.parent/'structure'] if (z/k).is_file()),D/k)
 if not p.is_file() and '--fetch' in sys.argv:
  D.mkdir(exist_ok=True,parents=True)
  data=urlopen(Request(m['url'],headers={'User-Agent':'Academic manuscript comparison 1.0'}),timeout=120).read()
  assert sha(data)==m['sha256'],k
  p.write_bytes(data)
 assert sha(p.read_bytes())==m['sha256'],k
 return p
G={'V':['okeeos','cheeos'],'L':['podair','chedar'],'I':['choto'],'A':['aral']}
plants={w:g for g,ws in G.items()for w in ws}
targets={'V':['f26v','f73r','f100r','f102v2'],'L':['f31v','f73r','f94v'],'I':['f8r','f115v'],'A':['f42v','f90r2','f94v']}
plate={'f26v.8':('V',[2,3,8]),'f73r.32':('V',[1]),'f100r.16':('V',[1]),'f113r.50':('V',[3]),'f114v.16':('L',[6]),'f115v.19':('I',[5])}
initial={'daiin','dain'};medial={'shedy','chedy','qokeedy','qokedy'}
functional=initial|medial|{'ol','kaiin','kain','qokaiin','qokain'}
def mappings():
 table={}
 for n in ast.parse(source('m22max.py.txt').read_text()).body:
  if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id in {'PLANTAS_4','FUNCIONALES_6','INICIALES','MEDIALES'}:table[n.targets[0].id]=ast.literal_eval(n.value)
 assert set(table['PLANTAS_4'])==set(plants)and set(table['FUNCIONALES_6'])==functional
 assert table['INICIALES']==initial and table['MEDIALES']==medial
 return table['PLANTAS_4']|table['FUNCIONALES_6']
def lines(k='m23eva.txt',mode='deposit'):
 pool=defaultdict(list)
 for row in source(k).read_text('utf8',errors='ignore').splitlines():
  a=re.match(r'^<(f[0-9]+[a-zA-Z0-9]*\.[0-9]+),([^>]+)>\s*(.*)',row.strip())
  if a:
   n,tc,z=a.groups()
   if n!='f89v2.26':pool[n].append((tc,z))
 for n in sorted(pool,key=lambda n:(int(re.match(r'f(\d+)',n)[1]),int(n.split('.')[-1]))):
  tc,z=min(pool[n],key=lambda p:(';H' not in p[0],p[0]))
  tc=tc.split(';')[0]
  if mode=='deposit':
   s=re.sub(r'\{[^}]*\}|<[^>]*>',' ',z.replace('<->',' '))
   words=[w for w in re.split(r'[.,|\s=]+',s)if re.fullmatch('[a-z]{2,}',w)]
  else:
   s=re.sub(r'<![^>]*>|<[%$]>','',z).replace('<->','.').replace('<~>','.')
   s=re.sub(r'\[[^\]]*\]|@\d+;','?',s).replace('{','').replace('}','')
   s=s.replace(',','.' if mode=='surface'else'')
   words=[w for w in s.split('.') if w]
  if words:yield n,tc,words
def census(k,mode):
 hits=[]
 for n,tc,x in lines(k,mode):
  for j,w in enumerate(x,1):
   if w in plants:hits.append([n,tc,j,w,plants[w]])
 a={};s={}
 for g,folios in targets.items():
  a[g]={}
  fs=[q for q in hits if q[-1]==g]
  for f in folios:a[g][f]=[q[:4]for q in fs if q[0].split('.')[0]==f]
  s[g]={'all':len(fs),'forms':dict(Counter(q[3]for q in fs)),'class':dict(Counter(q[1][1:]for q in fs)),'same_as_origin':[f for f in folios[1:]if set(b[3]for b in a[g][f])&set(b[3]for b in a[g][folios[0]])]}
 j={n:[(w,i)for l,t,i,w,r in hits if n==l and r==g]for n,(g,ids)in plate.items()}
 return {'all':len(hits),'specified':a,'stats':s,'table_forms':{n:[w for w,i in tup]for n,tup in j.items()},'label_hits':[q for q in hits if q[1][1]=='L' and q[1][1:]!='Lx']}
def assess():
 lock()
 map0=mappings();a=list(lines())
 core={}
 for row in source('m23core.txt').read_text().splitlines():
  x=re.match(r'^<(f[^ >]+)\s*> \[([^\] ]+)\s*\] (.*)$',row)
  if x:
   n,t,txt=x.groups();assert n not in core;core[n]=(t,txt)
 diff=[n for n,t,x in a if (t,' '.join(map0.get(w,w)for w in x))!=core.get(n)]
 assert not diff and len(core)==len(a)
 g=Counter(w for n,t,x in a for w in x)
 deposited={'lines':len(a),'diff_to_annotated':diff,'pages':len({n.split('.')[0]for n,t,x in a}),'all':sum(g.values()),'plant':sum(g[w]for w in plants),'func':sum(g[w]for w in functional),'mapped':sum(g[w]for w in map0),'vocab_counts':{w:g[w]for w in sorted(map0)}}
 exact=census('m23eva.txt','deposit')
 p4={}
 for n,(gr,ids)in plate.items():
  _,tc,x=next(e for e in a if e[0]==n)
  ix=[j for j,w in enumerate(x,1) if plants.get(w)==gr]
  p4[n]={'expected_positions':ids,'observed_positions':ix,'class':tc,'observed_forms':[x[j-1]for j in ix],'matches':ids==ix}
 compare={k:{m:census(k,m)for m in ['surface','strong']}for k in read('corpus.json')if k[:2]in ('ZL','IT','VT','RF')}
 reps={}
 for k in compare:
  records={}
  for n,tc,x in lines(k,'surface'):
   if n in ['f8v.8','f75r.38']:
    w,r=('chol',3)if n=='f8v.8'else('qokeedy',5)
    run=max((len(list(it))for key,it in itertools.groupby(x)if key==w),default=0)
    records[n]={'expected_word':w,'expected_run':r,'exact_longest':run,'segment_lengths':[[a,len(list(b))]for a,b in itertools.groupby(x)]}
  reps[k]=records
 return {'deposited':deposited,'p4':p4,'strict':exact,'other':compare,'repeats':reps}
if __name__=='__main__':
 a=assess();save('positions.json',a);print(a['deposited']);print(a['strict']['specified']);print(a['strict']['stats']);print(a['strict']['label_hits']);print(a['repeats'])
