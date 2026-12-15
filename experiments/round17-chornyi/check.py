"""Predict published consonant strings, not meanings. Sources are hash pinned, not included."""
import json,sys,os,subprocess,hashlib,re,fitz
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from statistics import mean
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round12-hannig-terms'))
import study
C=Path(os.environ.get('LEAF_CACHE','/tmp/voy_rv'))
FACES=[str(k)+s for k in range(2,10) for s in 'vr']
TRAIN={2,3,6,7};TEST={4,5,8,9}
TARGETS={'ZL':{'kchsy':'ТПДС','chydaiin':'ПВКБЖЙ','ol':'ВЛ'},'IT':{'kchsy':'ТПДС','chadaiin':'ПВКБЖЙ','ol':'ВЛ'}}
letters='бвгґджзйклмнпрстфхцчшщ'
alphabet=set(letters+'аеєиіїоуюяь')
def cons(s):return ''.join(c for c in s.lower()if c in letters).upper()
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(d):return sha(json.dumps(d,sort_keys=True,ensure_ascii=False).encode())
def load():
 for l in (D/'START').read_text().splitlines():
  h,f=l.split('  ',1);assert sha((D/f).read_bytes())==h
 for name,data in json.loads((D/'sources.json').read_text()).items():
  p=C/name
  if not p.exists():
   if '--fetch'not in sys.argv:raise FileNotFoundError(p)
   b=subprocess.check_output(['curl','-fsSL','--max-time','120','--retry','2',data['url']])
   assert sha(b)==data['sha256'],name;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb')as f:f.write(b)
  assert sha(p.read_bytes())==data['sha256']
 return fitz.open(C/'uk20.pdf')
def body(d):
 for i in range(4,17):
  lines=defaultdict(list)
  for b in d[i].get_text("dict")["blocks"]:
   for l in b.get('lines',[]):
    for sp in l['spans']:
     if round(sp['size'],1)>=11.9:lines[round(sp['origin'][1])].append((sp['origin'][0],sp['text']))
  for y,t in sorted(lines.items()):
   s=''.join(t for x,t in sorted(t)).replace('\xa0',' ').strip()
   if s:yield i+1,y,s
def parse(d):
 p=None;key=None;r={};where={}
 for j,y,t in body(d):
  if re.fullmatch(r'\d+[rv]',t):p=t;key=None;continue
  if p not in FACES+['1v']:continue
  if p=='1v'and (j>5 or y>455):continue
  if t.startswith(('!', '( 5 рядок з правого','( 10 рядок з правого')) or not t.strip(' .'):continue
  z=re.fullmatch(r'(\d+)\s*\.\s*([лп]?)\s*(.*)',t)
  if z:
   n,side,t=z.groups();key=p+':'+n+side
   assert key not in r,key;r[key]='';where[key]=[j,y]
  assert key is not None,(j,y)
  r[key]+=' '+t
 slots={}
 for k,t in r.items():
  assert not(set(c for c in t.lower()if c.isalpha())-alphabet),k
  chunks=[s.strip()for s in t.split('/') if any(z.isalpha()for z in s)]
  slots[k]=[cons(x)for x in chunks]
 assert slots['1v:1л']==list(TARGETS['IT'].values())
 return {k:v for k,v in slots.items()if not k.startswith('1v:')},{k:v for k,v in where.items()if not k.startswith('1v:')}
def alternatives(d):
 grid=defaultdict(lambda:[[],[],[]])
 for x,y,x1,y1,w,*_ in d[2].get_text('words'):
  if not 309<y<671:continue
  i=0 if x<248 else 1 if x<380 else 2
  grid[round(y)][i].append(w)
 out=[]
 for j,target in enumerate(TARGETS['IT'].values()):
  v=[(' '.join(cols[j]),y) for y,cols in sorted(grid.items()) if cols[j]]
  assert cons(v[0][0])==target
  unique={s.lower().strip(' ,;.!?')for s,y in v}
  counts=Counter(cons(s)for s in unique)
  out.append(dict(target=target,cells=len(v),distinct_renderings=len(unique),exact_distinct=counts[target],lines=[dict(y=y,matches=cons(s)==target)for s,y in v]))
 return out
def words(row):
 spans=[[]]
 for j,t in enumerate(row['w']):
  if j and row['b'][j-1]=='<->':spans.append([])
  spans[-1].append(t.replace(',',''))
 return spans
def valid(w):return bool(re.fullmatch('[a-z]+',w))
def align(slots,ed,split):
 source=study.read(ed,split)[1];targets=TARGETS[ed]
 assert words(source['f1v.1'])[0]==list(targets.keys())
 diag={};eligible=[];full=[];epages={}
 for p in FACES:
  pick=[(k,row)for k,row in source.items()if row['page']=='f'+p and(row['kind']=='P0'or row['kind']=='Pc'and p=='9r')]
  printed={int(re.search(r':(\d+)',k)[1])for k in slots if k.startswith(p+':')}
  assert printed==set(range(1,len(pick)+1)),(p,len(pick),printed)
  epages[p]=len(pick)
  for ix,(loc,row) in enumerate(pick,1):
   q=words(row);whole=sum(q,[])
   full.extend([(p,w)for w in whole if valid(w)])
   k=p+':'+str(ix);L=k+'л';R=k+'п'
   if k in slots:parts={k:whole}
   elif len(q)==2 and L in slots and R in slots:parts={L:q[0],R:q[1]}
   elif len(q)==1 and L in slots and R not in slots:parts={L:q[0]}
   else:
    for key in (L,R):
     if key in slots:diag[key]=dict(iv=loc,nwords=list(map(len,q)),nsrc=len(slots[key]),status='column_mismatch')
    continue
   for key,w in parts.items():
    a=slots[key];ok=len(w)==len(a)
    diag[key]=dict(iv=loc,nwords=len(w),nsrc=len(a),status='eligible'if ok else 'unequal')
    if not ok:continue
    diag[key]['invalid_positions']=[j+1 for j,token in enumerate(w)if not valid(token)]
    eligible.extend([dict(face=p,leaf=int(p[:-1]),span=key,loc=loc,j=j+1,w=t,c=a[j])for j,t in enumerate(w)if valid(t)])
 assert set(diag)==set(slots)
 return dict(pages=epages,status=Counter(x['status']for x in diag.values()),all_eligible=len(eligible),rows=diag),eligible,full
def judge(data,pred,full,detail=False):
 byspan=defaultdict(list);bylength=defaultdict(list)
 for t in data:
  byspan[t['span']].append(t);bylength[(t['face'],len(t['w']))].append(t)
 shifted=[];alt=[];raw=[];hist=Counter({0:1});block_n=0;rows=[]
 for key,ts in byspan.items():
  positions=[(j,pred[t['w']])for j,t in enumerate(ts)if t['w']in pred]
  if not positions:continue
  if len(ts)>1:
   rot=Counter(sum(ts[(j+d)%len(ts)]['c']==p for j,p in positions)for d in range(len(ts)))
   hh=Counter()
   for a,b in hist.items():
    for c,f in rot.items():hh[a+c]+=b*f
   hist=hh;block_n+=1
  for j,p in positions:
   t=ts[j];hit=t['c']==p
   other=[v['c'] for v in ts if v is not t]
   peers=[v['c']for v in bylength[(t['face'],len(t['w']))]if v is not t]
   if other:shifted.append((hit,Fraction(other.count(p),len(other))))
   if peers:alt.append((hit,Fraction(peers.count(p),len(peers))))
   rows.append(dict(span=t['span'],iv=t['loc'],j=t['j'],w=t['w'],length=len(p),correct=hit,same_span=[other.count(p),len(other)],same_size=[peers.count(p),len(peers)]))
 def fraction(pr):
  return dict(comparable=len(pr),correct=sum(int(x[0])for x in pr),expected=round(float(sum(x[1]for x in pr)),6))
 results=dict(unfiltered_occurrences=sum(w in pred for f,w in full),eligible=len(rows),correct=sum(x['correct']for x in rows),distinct=len(set(x['w']for x in rows)),same_span=fraction(shifted),same_size=fraction(alt))
 # Diagnostic null includes shift 0; the descriptive expected counts above use nonzero shifts only.
 h=sum(1 for t in rows if t['correct']and t['same_span'][1])
 results['rotation_null']=dict(blocks=block_n,states=sum(hist.values()),ge=sum(n for i,n in hist.items()if i>=h),observed=h)
 if detail:results['positions']=rows
 return results
def run(slots,ed,split):
 diag,data,full=align(slots,ed,split);pred=TARGETS[ed]
 raw=dict(all=judge(data,pred,full,True),without8=judge([v for v in data if v['leaf']!=8],pred,[(f,w)for f,w in full if f!='8r'and f!='8v']))
 for w in pred:raw[w]=judge(data,{w:pred[w]},full)
 train=defaultdict(Counter)
 for t in data:
  if t['leaf']in TRAIN and t['w']not in pred:train[t['w']][t['c']]+=1
 learned={};stats={}
 for w,tab in sorted(train.items()):
  if sum(tab.values())<2:continue
  ranked=tab.most_common()
  unique=len(ranked)<2 or ranked[0][1]!=ranked[1][1]
  stats[w]=dict(n=sum(tab.values()),different=len(tab),top=ranked[0][1],unique_mode=unique)
  if unique:learned[w]=ranked[0][0]
 seen=[v for v in data if v['leaf']in TEST];others=[(f,w)for f,w in full if int(f[:-1])in TEST]
 judge2=judge(seen,learned,others,True);p=judge2['positions']
 return dict(source=study.ED[ed],hash=study.triples.HASH[study.ED[ed]],coverage=diag,anchors=raw,secondary=dict(training=stats,mode_sha=digest(learned),usable_modes=len(learned),testing=judge2,illustrative_only=judge2['distinct']<12))
def main():
 d=load();slots,where=parse(d)
 result=dict(source_hash=digest(slots),locations=where,alternatives=alternatives(d),editions={})
 print('alt',[(x['cells'],x['distinct_renderings'],x['exact_distinct'])for x in result['alternatives']])
 for ed in ('ZL','IT'):
  for split in (False,True):
   key=ed+('-split'if split else '-join')
   a=result['editions'][key]=run(slots,ed,split)
   print(key,a['coverage']['status'],a['coverage']['all_eligible'])
   for z in [a['anchors']['all'],a['secondary']['testing']]:
    print(z['unfiltered_occurrences'],z['eligible'],z['distinct'],z['correct'],z['same_span'],z['same_size'])
 f=D/'result.json'
 s=json.dumps(result,ensure_ascii=False,indent=1)+'\n';print(sha(s.encode()))
 if '--record'in sys.argv:
  with f.open('x')as ff:ff.write(s)
 if '--check'in sys.argv:assert f.read_text()==s
if __name__=='__main__':main()
