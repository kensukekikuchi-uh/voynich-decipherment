"""Hannig test. Falsifiable subsequences, with no key extensions. All output loci IVTFF."""
import sys,json,re,math,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction as Q
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round5-face-repeat'))
import triples
ANN=D.parent/'round11-italian-key'
ED={'GC':'GC2a-n.txt','ZL':'ZL3b-n.txt','IT':'IT2a-n.txt'}
HOLD={1,2,3,8,17,116}
def physical(p):return 85 if p.startswith(('fRos','f85','f86')) else int(re.match(r'f(\d+)',p)[1])
def held(p):return physical(p) not in HOLD
def pin():
 for line in (D/'START').read_text().splitlines():
  h,n=line.split('  ',1)
  assert hashlib.sha256((D/n).read_bytes()).hexdigest()==h,n
def read(ed,comma=False):
 pages={};lines={}
 for line in triples.source(ED[ed]).read_text('latin1').splitlines():
  h=re.match(r'^<(f[^.>]+)>\s+<!\s+(.*?)>',line)
  if h:
   pages[h[1]]=dict(re.findall(r'\$([A-Z])=([^ >]+)',h[2]))
   hand=pages[h[1]].get('H','?')
  m=re.fullmatch(r'<(f[^.>]+)\.([^,>]+),(.)([A-Z][a-z0-9])>\s*(.*)',line.strip())
  if not m:continue
  p,n,sep,t,raw=m.groups();l=p+'.'+n
  if (x:=re.search(r'<@H=(.)>',raw)):hand=x[1]
  s=re.sub(r'<(?:![^>]*|%|\$|@H=.)>','',raw).translate(str.maketrans('','','{} ')).strip()
  if comma:s=s.replace(',','.')
  parts=re.split(r'(\.|<->)',s);w=parts[::2];b=parts[1::2]
  assert p in pages and l not in lines
  lines[l]=dict(page=p,kind=t,hand=hand,w=w,b=b)
 return pages,lines
def valid(w):return bool(re.fullmatch(r'(?:[a-zA-Z0-9!#()+]+|@[0-9]+;)+',w))
CG=['8aM','8am','okoe.8aM','29.8aM.1@231;9','29.8aM','8aM.1@231;9','1oe.8aM','1oe.8am','8oeo89','h98an9.9g1oe.8am.ok1ae.9j1am.Hoes9','ok1ae.9j1am','ok1ae','9j1am','1op']
EV=['daiiin','daiin','otol.daiiin','shy.daiiin','chol.daiiin','chol.daiin','otchal.ypchaiin','otchal','ypchaiin','chom']
def count(ed,lines):
 answers={}
 for patt in CG if ed=='GC' else EV:
  seq=patt.split('.');first=seq[0];n=len(seq)
  hits=[]
  for l,r in lines.items():
   for i,w in enumerate(r['w']):
    if w!=first or r['w'][i:i+n]!=seq:continue
    f='<->' in r['b'][i:i+n-1]
    hits.append(dict(loc=l,index=i+1,kind=r['kind'],image_break=f,holdout=held(r['page']),leaf=physical(r['page'])))
  def summarize(hits):
   return dict(total=len(hits),leaves=len(set(h['leaf']for h in hits)),new=sum(h['holdout']for h in hits),new_leaves=len(set(h['leaf']for h in hits if h['holdout'])),across_figure=sum(h['image_break']for h in hits),new_across_figure=sum(h['image_break']and h['holdout']for h in hits),loci=[h['loc']+':'+str(h['index'])+('^' if h['image_break'] else '')for h in hits]if len(hits)<=50 else None)
  answers[patt]={'all':summarize(hits),'P0':summarize([h for h in hits if h['kind']=='P0']),'kinds':Counter(h['kind']for h in hits)}
 return answers
def exact(rows,keys):
 # Collapse into strata and convolve hypergeometric probabilities as integers. x=exposed, y=Y.
 d=defaultdict(Counter)
 for r in rows:d[tuple(str(r[k])for k in keys)][int(r['x']),int(r['y'])]+=1
 a=b=c=e=free=0;pm={0:1};den=1;details={}
 for s,t in sorted(d.items()):
  f,g,h,i=t[1,1],t[1,0],t[0,1],t[0,0];a+=f;b+=g;c+=h;e+=i
  n=f+g+h+i;m=f+g;k=f+h
  q={j:math.comb(k,j)*math.comb(n-k,m-j) for j in range(max(0,m+k-n),min(m,k)+1)}
  nxt=Counter()
  for v,u in pm.items():
   for j,w in q.items():nxt[v+j]+=u*w
  pm=nxt;den*=math.comb(n,m)
  if len(q)>1:free+=1
  details['/'.join(s)]=[f,g,h,i]
 assert sum(pm.values())==den and a in pm
 avg=Q(sum(k*v for k,v in pm.items()),den)
 pv=Q(sum(v for k,v in pm.items()if k>=a),den);minp=Q(pm[max(pm)],den)
 eligible=all(z>=5 for z in (a+b,c+e,a+c,b+e))
 return dict(n=len(rows),joint=[a,b,c,e],n_exposed=a+b,n_positive=a+c,leaves_exposed=sorted({physical(r['page']) for r in rows if r['x']}),
  difference=(a/(a+b)-c/(c+e)if(a+b)*(c+e)else None),varying=free,support=[min(pm),max(pm)],mean=float(avg),
  p=float(pv),p_fraction=str(pv),minp=float(minp),eligible_margins=eligible,within=details)
def repetition(pages,lines):
 rows=[];events=[]
 for l,r in lines.items():
  if r['kind']!='P0':continue
  p=r['page'];meta=pages[p];w=r['w']
  for i,v in enumerate(w):
   if v not in ('8aM','8am'):continue
   pos='initial' if i==0 else 'end' if i==len(w)-1 else 'internal'
   previous=w[i-1] if i and valid(w[i-1]) else None
   linked=(previous=='1oe')
   rec=dict(loc=l,term=v,position=pos,previous=previous,next=w[i+1] if i+1<len(w) and valid(w[i+1]) else None,holdout=held(p))
   if v=='8aM' or linked:events.append(rec)
   # Candidates with a slot to their left on the same written line.
   if not i or not held(p):continue
   rows.append(dict(page=p,hand=r['hand'],section=meta.get('I','?'),currier=meta.get('L','?'),x=int(v=='8aM'),y=int(linked),position=pos,left_known=(previous is not None)))
 ans={'events':events}
 for strict in [False,True]:
  for keys in [('page',),('page','position'),('currier','section','hand','position')]:
   rs=[r for r in rows if not strict or r['left_known']]
   t=exact(rs,keys)
   ans['+'.join(keys)+(':clear_left' if strict else '')]=t
 return ans
def flowers(data):
 imgs=json.loads((ANN/'images.json').read_text())
 A,B=[(ANN/f'view{i}.txt').read_text().split()for i in(1,2)]
 assert len(A)==len(B)==len(imgs)==102 and sorted(v['index'] for v in imgs.values())==list(range(1,103))
 pages=data['ZL'][0]
 counts={};len_gc=Counter()
 for ed,(pp,lines) in data.items():
  grouped=defaultdict(Counter)
  for l,r in lines.items():
   if r['kind']!='P0':continue
   p=r['page'];w=r['w']
   if ed=='GC':len_gc[p]+=sum(valid(x) for x in w)
   n=w.count('1op'if ed=='GC'else'chom')
   if n:grouped[p][l]=n
  counts[ed]=grouped
 rows=[]
 for p,record in imgs.items():
  if not held(p):continue
  j=record['index'];a,b=A[j-1][0],B[j-1][0]
  assert a in 'YN?' and b in 'YN?'
  r={e:dict(counts[e][p])for e in ED};n=sum(r['GC'].values())
  rows.append(dict(page=p,ref=j,language=pages[p].get('L','?'),n=len_gc[p],x=int(n>0),A=a,B=b,both=a if a==b else '?',
   stable=(r['GC']==r['IT']==r['ZL']),loci=r))
 rows.sort(key=lambda r:(physical(r['page']),'v' in r['page'],r['page']))
 # Keep recto first for each physical leaf, before excluding missing ratings or unstable spellings.
 select={}
 cuts=np.quantile([r['n']for r in rows],[1/3,2/3])
 for r in rows:
  k=physical(r['page']);r['first']=k not in select;select.setdefault(k,r['page'])
  r['tercile']=int(np.searchsorted(cuts,r['n'],side='left'))
 assert all('r' in f or f.replace('v','r')not in imgs for f in select.values())
 tests={}
 for stable in (False,True):
  for first in (False,True):
   label=('stable'if stable else 'gc')+('_one'if first else '_all')
   eligible=[r for r in rows if r['n'] and (not first or r['first'])and(not stable or r['stable'])]
   tests[label]=dict(faces=len(eligible),ambiguous=dict(Counter(r['both']for r in eligible)))
   for key in ('A','B','both'):
    rs=[dict(**r,y=int(r[key]=='Y'))for r in eligible if r[key] in 'YN']
    tests[label][key]=exact(rs,('language','tercile'))
 return dict(cuts=cuts.tolist(),n=len(rows),leaves=len(select),tests=tests,rows=rows)
def run():
 pin();z=dict(sha256={e:triples.HASH[f]for e,f in ED.items()},excluded=sorted(HOLD))
 for comma in (False,True):
  data={ed:read(ed,comma)for ed in ED}
  counts={e:count(e,v[1])for e,v in data.items()}
  s='commas_split' if comma else 'primary'
  z[s]=dict(counts=counts,flowers=flowers(data))
  if not comma:
   z['repetition']=repetition(*data['GC'])
   assert counts['GC']['1oe.8aM']['P0']['loci']==['f17r.11:4','f27r.11:1']
   for term in ['8aM','8am','okoe.8aM','29.8aM','1oe.8aM','1oe.8am','8oeo89','ok1ae.9j1am','ok1ae','9j1am','1op']:
    r=counts['GC'][term];print(term,r['all']['total'],r['P0']['total'],r['P0']['new'],r['kinds'])
   for key,v in z['repetition'].items():
    if key!='events':print(key,v['joint'],v['mean'],v['p'],v['minp'])
   for l,m in z[s]['flowers']['tests'].items():
    for k in ('A','B','both'):
     v=m[k];print(l,k,v['joint'],v['varying'],v['mean'],v['p'],v['minp'])
 (D/'result.json').write_text(json.dumps(z,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':run()
