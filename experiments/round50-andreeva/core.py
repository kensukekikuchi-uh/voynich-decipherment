"""Intervals from local comma choices. Every interval is over atomic hard-or-soft pieces."""
from pathlib import Path
from collections import defaultdict,Counter
from itertools import accumulate,combinations,product
import os,sys,json,re,hashlib
R,C,D=[Path(os.environ[k])for k in ('VM_ROOT','VM_ASC','VOY_MARG_DATA')]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def get(f):return json.loads(Path(f).read_text())
def save(f,v,indent=1): Path(f).write_text(json.dumps(v,ensure_ascii=False,indent=indent,sort_keys=True)+'\n')
for manifest in ('PRE','PANEL','LOCK','FIGURE-LOCK','LOCATION-LOCK'):
 for row in Path(manifest).read_text().splitlines():
  h,f=row.split('  ')
  assert sha(Path(f))==h,f
FILES=dict(ZL=R/'ZL3b-n.txt',IT=R/'calendar/IT2a-n.txt',RF=R/'calendar/RF1b-er.txt')
PAGES=set(get(R/'round19-linear-leaf/images.json'))
assert sha(R/'round19-linear-leaf/images.json')=='d5bfe7afdc31d645dc17e973a43b0fd9e7faf7895a9615f4ad8e6cb4025bccd5'
for k,p in FILES.items():assert sha(p)==get(R/'round49-roncero/SOURCES.json')[k]['sha256']
CHART=get('chart.json')
assert len(CHART)==30
ONE=defaultdict(set);TWO=defaultdict(set)
for sym,choices in CHART.items():
 for w in choices:
  p=w.split('.')
  assert len(p)<=2
  if len(p)==1:ONE[w].add(sym)
  else:TWO[tuple(p)].add(sym)
def cls(s,k):
 return s if k==30 else s[:3] if k==16 and s[1:3] in ('04','12','13') else s[1:3]
def classes(k):return sorted({cls(s,k)for s in CHART})
assert all(len(classes(k))==k for k in (13,16,30))
def read(src,scope):
 faces=defaultdict(list)
 for t in src.read_text().splitlines():
  m=re.fullmatch(r'<(f[^.,\s]+)\.(\d+),([^>]+)>\s*(.*)',t)
  if not m:continue
  face,i,role,s=m.groups()
  if scope=='HerbP' and (face not in PAGES or not re.match(r'.P\d',role)):continue
  s=re.sub(r'<[^>]+>','',re.sub(r'<[-~]>','|',s))
  # No split inside ambiguous [a:b], {complex} present in these sources.
  assert not re.search(r'[\[{][^\]}]*[,.\s|][^\]}]*[\]}]',s),s
  faces[face].append((int(i),s))
 assert scope!='HerbP' or PAGES-set(faces)=={'f57v','f65r'}
 return faces
def graph(records):
 # u and v are zero-based start/end in face-level stream; strict pairs use same (row,picture-compartment).
 paths=defaultdict(list);pos=0
 for row,(i,s) in enumerate(records):
  for compartment,part in enumerate(s.split('|')):
   for run in re.split(r'[.\s]+',part):
    aa=[v for v in run.split(',')if v]
    for start in range(len(aa)):
     w=''
     for stop in range(start+1,len(aa)+1):
      w+=aa[stop-1]
      paths[pos+start].append((pos+stop,(row,i,compartment),w))
    pos+=len(aa)
 return paths
def simple(z):return z.isascii() and z.isalpha() and z.islower()
MODES=['whole','pairRelaxed','embedded','unknown']
def matches(paths):
 # Atomic single-word incidence, then ordered double incidence. The 'unknown'
 # branch is an upper bound: any non-simple ONE token can spend its one slot arbitrarily.
 out={m:defaultdict(set)for m in MODES}
 for u,edges in paths.items():
  for v,id1,a in edges:
   ok=simple(a);exact=ONE.get(a,())
   for m in MODES:
    if m=='unknown' and not ok:items={s for w in ONE for s in ONE[w]}
    elif m=='embedded' and ok:items={s for w in ONE if w in a for s in ONE[w]}
    else:items=exact
    for item in items:out[m][item].add((u,v,id1[1],a))
   for w,id2,b in paths.get(v,()):
    contiguous=id1==id2
    # 'embedded' means a substring of the dot-joined pair: suffix of first, prefix of second.
    for (x,y),items in TWO.items():
     ok2=simple(b)
     exact=a==x and b==y
     for m,matches in [('whole',exact and contiguous),('pairRelaxed',exact),
      ('embedded',contiguous and ok and ok2 and a.endswith(x) and b.startswith(y)),
      ('unknown',(not ok or a==x)and(not ok2 or b==y))]:
      if matches:
       for item in items:out[m][item].add((u,w,id1[1],a+'.'+b))
 return out
def role(row,side=''):
 return [q for q in CHART if q[1:3]==row and q[0].startswith(side)]
def tests():
 for loose in [False,True]:
  stem=role('12','' if loose else 'L')
  root=role('04','' if loose else 'R')
  seed=role('01')
  growth=role('07')
  for label,roles in [('both2',[stem,root]),('p672',[stem,root,growth]),('p636',[stem,seed,root])]:
   for direction in (1,-1):
    yield ('wide' if loose else 'narrow')+'-'+label+('-rev' if direction<0 else ''),roles[::direction]
def first(m,roles):
 # Earliest finishing interval permits at least as many successors as any other candidate.
 bound=0;ans=[]
 for row in roles:
  candidates=[(v,u,line,key,w) for key in row for u,v,line,w in m.get(key,[]) if u>=bound]
  if not candidates:return None
  v,u,line,key,w=min(candidates)
  ans.append([line,u,v,key,w]);bound=v
 return ans
def catalog():
 covers={};chains={};at9v={};totals={};counts={}
 for scope in ('HerbP','All'):
  for edit,f in FILES.items():
   src=read(f,scope);totals[scope+'-'+edit]={'faces':len(src),'loci':sum(map(len,src.values()))}
   for face,records in src.items():
    g=graph(records);witness=matches(g)
    for typ,m in witness.items():
     key=scope+'-'+typ+'-'+edit
     covers.setdefault(key,{})[face]=sorted(m)
     counts.setdefault(key,Counter()).update({k:len(z)for k,z in m.items()})
     passes={name:w for name,roles in tests() if (w:=first(m,roles))}
     chains.setdefault(key,{})[face]=sorted(passes)
     if face=='f9v' and scope=='HerbP':
      at9v[key]={'chart':{k:sorted(z)for k,z in m.items()},'examples':passes}
   for typ in MODES:
    key=scope+'-'+typ+'-'+edit
    print(key,totals[scope+'-'+edit], 'f9v',','.join(chains[key]['f9v']))
  for typ in MODES:
   for v in (covers,chains):
    tmp=defaultdict(set)
    for edit in FILES:
     for face,items in v[scope+'-'+typ+'-'+edit].items():tmp[face].update(items)
    v[scope+'-'+typ+'-Union']={face:sorted(items)for face,items in tmp.items()}
 stats={}
 for key,faces in covers.items():
  c={str(K):{k:sum(k in {cls(x,K)for x in v}for v in faces.values())for k in classes(K)}for K in (13,16,30)}
  seq={name:sum(name in v for v in chains[key].values()) for name,_ in tests()}
  stats[key]={'faces':len(faces),'support':c,'sequences':seq}
  if key.endswith('Union'):
   print(key,'>=4 faces', {k:sum(z>=4 for z in a.values()) for k,a in c.items()})
 save('incidence.json',covers,None);save('order.json',chains,None)
 save('f9v.json',at9v);save('frequencies.json',dict(datasets=totals,uncollapsedHits=counts,cases=stats))
if __name__=='__main__':catalog()
