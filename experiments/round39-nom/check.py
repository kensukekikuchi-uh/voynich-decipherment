import os,json,re,collections
from pathlib import Path
from collections import Counter,defaultdict
root=Path(os.environ['VOY_MARG_DATA'])
src=[('f36v','pcharasy'),('f77v','sosoral'),('f96v','teo'),('f68r3','doaro'),('f21r','pchor'),('f21r','oeeockhy'),('f41v','keerodal'),('f3v','koaiin'),('f1r','dchaiin'),('f1r','daiin'),('f2r','kydainy'),('f1r','ydaraishy')]
blind={1,2,3,21,36,41,68,77,96,37,42,83,84,115}
terms={x for f,x in src}
X='daiin'
def exposed(l):return int(re.match(r'f([0-9]+)',l)[1]) in blind
def read(name):
 rows={}
 for line in (root/name).read_text(encoding='latin-1').splitlines():
  m=re.fullmatch(r'<(f[0-9]+[rv][0-9]*\.[0-9]+),.([A-Za-z0-9]+)>\s*(.+)',line)
  if not m:continue
  key,t,s=m.groups()
  s=s.strip()
  # plant break marks a boundary but forbids a pair across it. Keep slots in the physical line; no comma splitting.
  s=s.removeprefix('<%>').removesuffix('<$>').strip('. ')
  ws=[];gaps=set()
  for j,x in enumerate(s.split('<->')):
   if j:gaps.add(len(ws))
   ws.extend(x.split('.'))
  if key in rows:rows[key]=None
  else:rows[key]=(t,ws,gaps)
 return {k:v for k,v in rows.items() if v}
def clear(u):return bool(re.fullmatch(r'[a-z]+',u))
def words(book):
 return [(key,t,i+1) for key,(t,ws,g) in book.items() for i,u in enumerate(ws) if u==X]
def examples(book):
 return {f+':'+u:[(line,t,i+1) for line,(t,ws,g) in book.items() if line.split('.')[0]==f for i,w in enumerate(ws) if w==u] for f,u in src}
def covers(ws,gaps,i,u):
 return i<len(ws) and ws[i]==u and (i==0 or i not in gaps)
def runs(book):
 out=set()
 for key,(t,ws,gaps) in book.items():
  if t!='P0':continue
  for pos,w in enumerate(ws):
   if w!=X:continue
   if pos and pos not in gaps and ws[pos-1]==X:continue
   end=pos+1
   while covers(ws,gaps,end,X):end+=1
   if end-pos>=2:
    order=ws[:pos].count(X)+1
    out.add((key,order,end-pos,pos+1))
 return out
def neighbors(book):
 out=set()
 for line,(t,ws,gaps) in book.items():
  if t!='P0':continue
  nth=0
  for pos,u in enumerate(ws):
   if u!=X:continue
   nth+=1
   for d in (-1,1):
    j=pos+d
    if 0<=j<len(ws) and max(pos,j) not in gaps and clear(ws[j]):out.add((line,nth,pos+1,d,ws[j]))
 return out
def describe(q):
 def group(q):
  return {'all':len(q),'adjacent_already_keyed':sorted(x for x in q if x[-1] in terms),'known_nonself':dict(Counter(x[-1] for x in q if x[-1] in terms and x[-1]!=X))}
 return {'full':group(q),'reserved':group([x for x in q if not exposed(x[0])])}
def stats(q):
 return {'all':sorted(q),'reserved':sorted(x for x in q if not exposed(x[0]))}
books={n[:2]:read(n) for n in ('ZL3b-n.txt','RF1b-e.txt','IT2a-n.txt','VT0e-n.txt')}
runs0={k:runs(book) for k,book in books.items()}
ngr={k:neighbors(book) for k,book in books.items()}
pairs0=set.intersection(*runs0.values())
ng0=set.intersection(*ngr.values())
whole={k:examples(v) for k,v in books.items()}
assert all('f1r.28' in [x[0] for x in v['f1r:dchaiin']] for v in whole.values())
out={'examples':whole,'n_daiin':{k:{'all':len(words(b)),'P0':sum(t=='P0' for _,t,_ in words(b))} for k,b in books.items()},'runs':{k:stats(v) for k,v in runs0.items()}|{'all4':stats(pairs0)},'neighbors':{k:describe(v) for k,v in ngr.items()}|{'all4':describe(ng0)}}
print(json.dumps(out,indent=1))
