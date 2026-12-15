"""Rebuild trained best markers and phase scores without importing order.py."""
from witness import *
def jread(p):return json.loads((DIR/p).read_text())
exml();assert sha(C/'F219.xml')==XML['F219']
e=ET.parse(C/'F219.xml').getroot()
fmt=list(e.iter('tok_dipl'));ix={t.get('id'):i for i,t in enumerate(fmt)}
def subs(f):
 z=set()
 for w in f:
  raw=''.join(c for c in unicodedata.normalize('NFKD',w.get('utf').casefold())if c in 'abcdefghijklmnopqrstuvwxyz')
  z.update(zip(raw,raw[1:],raw[2:],raw[3:]))
 return set(''.join(v)for v in z)
A=[];rowIds=[]
for t in e.find('layoutinfo'):
 if t.tag=='page':leaf='f'+str(int(t.get('no')))+t.get('side')
 if t.tag=='line':
  ends=t.get('range').split('..')
  rowIds.append(leaf+'.'+str(int(t.get('name'))))
  A.append(subs(fmt[ix[ends[0]]:ix[ends[-1]]+1]))
assert len(A)==784 and len(set(rowIds))==784
mat=np.asarray(A,dtype=object).reshape((28,28));ids=np.asarray(rowIds).reshape((28,28))
assert list(ids[14:,2:].flat)==[f'f{n}{s}.{k}'for n in range(10,17)for s in 'rv'for k in range(3,29)]
byQ=[Counter()for i in range(28)]
for i,b in enumerate(mat[:14]):
 for u,gs in enumerate(np.roll(b,i+1)):byQ[u].update(gs)
allg=sum(byQ,Counter());L={}
for a,t in enumerate(byQ):
 valid=[s for s in t if t[s]>=3]
 if valid:L[a]=min(valid,key=lambda s:(allg[s]-28*t[s],allg[s],s))
fore=jread('forecast.json');res=jread('result.json')
assert {i+1:g for i,g in L.items()}=={int(k):v['mark'] for k,v in fore['learned'].items()}
for test,marks in [('A',{int(k)-1:v for k,v in fore['headings'].items()}),('B',L)]:
 z=res[test]
 answers=[[marks.get(i)for i in range(28)]for j in range(14)]
 for a in [-1,0,1]:
  counts=np.zeros(28,dtype=int)
  for j,orig in enumerate(mat[14:],15):
   labels=np.roll(np.array(answers[j-15],dtype=object),-a*j)
   for d in range(28):
    hits=[marker in gs for gs,marker in zip(orig[2:],np.roll(labels,-d)[2:])]
    counts[d]+=sum(hits)
  assert counts.tolist()==z['directions'][str(a)]
 assert z['n']==(154 if test=='A'else 208)
 assert sum(v['possible']for v in z['questions'].values())==(288 if test=='A'else 364)
for k,w in res['audit'].items():
 grid=mat[ids==k];assert len(grid)==1 and (w['expected']in grid[0])==w['detected']
assert [key for key,t in res['audit'].items()if not t['detected']]==['f12r.23']
entry=jread('entry.json')
for ed in ('ZL','IT'):
 a=[v[ed]['n']for v in entry['faces'].values()]
 assert len(a)==23 and min(a)==35 and max(a)==54
 assert sum(a)==(1080 if ed=='ZL'else 1079)
 assert all(v['stars']<28 for v in entry['faces'].values())
for text in ('PRE-ORDER','PRE-TEST'):
 for row in (DIR/text).read_text().splitlines():
  h,f=row.split('  ');assert sha(DIR/f)==h
print('Verified 784 records; 364 fixed cells; A=154 of 288, B=208 of 364, 2 x 3 x 28 phase totals independently recomputed; Q20 opportunity=0.')
