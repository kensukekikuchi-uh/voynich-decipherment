"""Frozen answer-order test; physical opportunities checked before any MS408 scoring."""
from witness import *
assert sha(DIR/'PRE-ORDER')=='8f30c583741febf7c771b43ce3a2c32a9e016717f067fded871d24b1f274cd52'
def check(name):
 for line in (DIR/name).read_text().splitlines():
  h,f=line.split('  ');assert sha(DIR/f)==h,f
check('PRE-ORDER')
HEAD={1:'rich',2:'kley',4:'gefa',6:'vien',7:'hoff',8:'gewi',9:'gluc',10:'erbe',11:'tedi',12:'trou',13:'kauf',14:'tube',15:'frun',16:'wege',17:'libe',19:'siec',21:'schu',22:'vorh',23:'lebe',24:'buwe',26:'wand',28:'wuns'}
def put(n,d):
 p=DIR/(n+'.json');b=json.dumps(d,ensure_ascii=False,indent=1,sort_keys=True)+'\n'
 if '--make'in sys.argv and not p.exists():
  with p.open('x')as f:f.write(b)
 else:assert p.read_text()==b,n
def q(j,r,d=0,slope=1):return (slope*j+r+d-1)%28+1
def loc(j,r):return 'f'+str((j-1)//2+3)+('r'if j%2 else 'v')+'.'+str(r)
def norm(w):return re.sub('[^a-z]','',unicodedata.normalize('NFKD',w.casefold()))
def features(words):
 return frozenset(x[i:i+4]for w in words for x in [norm(w)] for i in range(len(x)-3))
def read(split):
 exml();f=C/'F219.xml';assert sha(f)==XML['F219']
 xml=ET.parse(f).getroot();iv={};d={};last=-1;j=0
 tokens=xml.findall('token/tok_dipl')
 for i,v in enumerate(tokens):iv[v.get('id')]=i
 for t in xml.find('layoutinfo'):
  if t.tag=='page':
   j+=1;pg='f'+str(int(t.get('no')))+t.get('side')
  if t.tag!='line':continue
  r=int(t.get('name'));a=t.get('range').split('..');x=iv[a[0]];y=iv[a[-1]]+1
  assert x==last+1 and y>x and loc(j,r)==pg+'.'+str(r);last=y-1
  if (split=='train' and j<=14)or(split=='test' and j>14 and r>=3):
   assert (j,r)not in d;d[j,r]=features([w.get('utf')for w in tokens[x:y]])
 assert j==28 and len(tokens)==last+1 and len(d)==(392 if split=='train'else 364)
 return d
def learn(tr):
 byq={i:Counter()for i in range(1,29)};allg=Counter()
 for (j,r),gs in tr.items():
  byq[q(j,r)].update(gs);allg.update(gs)
 picks={};notes={}
 for i,z in byq.items():
  candidates=sorted((-(28*v-allg[a]),allg[a]-v,a)for a,v in z.items()if v>=3)
  if not candidates:continue
  score,b,a=candidates[0];picks[i]=a;notes[i]=dict(mark=a,at=z[a],away=b)
 return picks,notes
def occupancy():
 m=DIR.parent/'round3-starheads/margins.json'
 assert sha(m)=='7f6ab29bcdd758aedaec4e45cc9e356b6e1253ae1a39decc3467662874c4f3f6'
 stars=json.loads(m.read_text())
 faces=['f'+str(f)+s for f in range(103,117)if f not in(109,110)for s in 'rv'if f!=116 or s=='r']
 assert set(faces)==set(stars)
 tab={k:dict(stars=len(stars[k]))for k in faces}
 for ed in ['ZL','IT']:
  rows={k:[]for k in faces};starts={k:[]for k in faces}
  for line in triples.source(V[ed]).read_text('latin1').splitlines():
   h=re.match(r'^<(f\d+[rv])\.(\d+),.P0>',line)
   if not h or h[1]not in rows:continue
   p,no=h[1],int(h[2]);rows[p].append(no)
   if '<%>'in line:starts[p].append(no)
  for k in faces:tab[k][ed]={'n':len(rows[k]),'exact28':rows[k]==list(range(1,29)),'tag':len(starts[k])}
 for k,u in tab.items():
  u['lines']=all(u[e]['exact28']for e in ('ZL','IT'))
  u['marked']=u['stars']==28 and all(u[e]['tag']==28 for e in ('ZL','IT'))
 out={'faces':tab,'eligible':{}}
 for mode in ['lines','marked']:
  match=[k for k,v in tab.items()if v[mode]]
  runs=[]
  for seg in (faces[:12],faces[12:]):
   for ok,items in itertools.groupby(seg,lambda k: k in match):
    if ok:runs.append(list(items))
  out['eligible'][mode]=dict(match=match,runs=runs,disjoint_pairs=sum(len(r)//2 for r in runs),long_runs=sum(len(r)>=8 for r in runs))
 assert sum(u['ZL']['n']for u in tab.values())==1080 and sum(u['ZL']['tag']for u in tab.values())==285
 assert sum(u['stars']for u in tab.values())==324
 return out
def train():
 tr=read('train');p,n=learn(tr)
 for i,js in [(1,[28,27]),(10,[9,8]),(13,[12,11]),(14,[13,12])]:
  for j,r in enumerate(js,1):assert q(j,r)==i and HEAD[i]in tr[j,r],(i,j,r)
 put('forecast',{'headings':HEAD,'learned':n,'training':len(tr),'holdout':364,'frozen_slots':{loc(j,r):q(j,r)for j in range(15,29)for r in range(3,29)}})
 print('frozen lexical marks:',len(HEAD),len(p))
 gate=occupancy();put('entry',gate)
 print('native eligible:',gate['eligible'])
def score(te,m):
 def evaluate(s,d):
  return [(loc(j,r),i,m[i])for (j,r),gs in te.items() if (i:=q(j,r,d,s)) in m and m[i]in gs]
 votes={s:[len(evaluate(s,d))for d in range(28)]for s in [1,0,-1]}
 hits=evaluate(1,0);w=len(hits);support=sum(n>=w for n in votes[1])
 qs=Counter(i for _,i,_ in hits);pages=Counter(k.split('.')[0]for k,i,v in hits)
 passed=bool(w>=15 and len(qs)>=5 and len(pages)>=5 and support==1 and w>max(votes[0]+votes[-1]))
 return dict(hits=hits,n=w,distinct=len(qs),n_pages=len(pages),directions=votes,pages=pages,questions={i:dict(mark=mk,hits=qs[i],possible=sum(q(j,r)==i for j,r in te))for i,mk in m.items()},at_least=support,rank_mass=support/28,passed=passed)
def trial():
 check('PRE-TEST');te=read('test')
 old=json.loads((DIR/'forecast.json').read_text())
 assert old['frozen_slots']=={loc(j,r):q(j,r)for j,r in te}
 assert {int(k):v for k,v in old['headings'].items()}==HEAD
 learned={int(k):v['mark']for k,v in old['learned'].items()}
 ans={n:score(te,m)for n,m in [('A',HEAD),('B',learned)]}
 for n,z in ans.items():print(n,z['n'],z['distinct'],z['n_pages'],z['directions'],z['passed'])
 ans['pass_both']=all(v['passed']for v in ans.values())
 ans['audit']={loc(j,r):dict(q=q(j,r),expected=HEAD[q(j,r)],detected=HEAD[q(j,r)]in te[j,r])for j in [15,19,28]for r in range(3,29)if q(j,r)in (13,14)}
 print('photo check:',ans['audit'])
 put('result',ans)
 gate=json.loads((DIR/'entry.json').read_text())
 if any(v['match']for v in gate['eligible'].values()):raise RuntimeError('Verify physical faces before proceeding')
if __name__=='__main__':
 if '--test'in sys.argv:trial()
 else:train()
