"""Test the hypothetical bijection only (stronger than the quoted paper).
No plaintext inferred. Uses fixed archive of round3-repeat-transfer."""
import json,hashlib,itertools,re,sys,os
import numpy as np
from pathlib import Path
d=Path(os.environ['VOY_MARG_DATA'])
root=Path('../round3-repeat-transfer')
sys.path.insert(0,str(root))
import image_repeat as ir
p=d/'m40ring.jpg'
ang=np.vstack([ir.TRAIN,np.array(json.loads((root/'held-centers.json').read_text())['target_angles'])])
def cuts(a):
 i=a[0]-3
 return ir.cut_centers(a,i,ir.polar(p,i,a[-1]+4))
cells=[cuts(x) for x in ang]
s=next(t for t in open('../ZL3b-n.txt') if t.startswith('<f57v.3,')).split('>')[-1].strip().split('.')
assert len(s)==68
r=[s[i:i+17] for i in range(0,68,17)]
assert all(x[3]==x[11]=='r' for x in r)
prefix='abcdefghiklmnopqr'
assert len(set(prefix))==17
def bij(values): return len(set(values))==len(values)
den=0;succ=0;over=[]
for direction,start in itertools.product([1,-1],range(17)):
 x=''.join(prefix[(start+direction*j)%17] for j in range(17))
 den+=1;succ+=int(x[3]==x[11])
 over.append([direction,start,x[3],x[11]])
out=dict(ring_tokens=[len(x) for x in r],distinct_as_written_per_quarter=[len(set(x)) for x in r],pair_4_12_runs=[[x[3],x[11]] for x in r],fits=succ,n=den,over=over)
def score_matrix(u,v):
 return ir.score(u,v)
def round5(x):
 return np.round(x,5).tolist()
def measure_pair(a,b):
 # all 12 previously specified parameter/style settings, no criterion learned here.
 sel=[[q[a],q[b]] for q in cells];configs=[]
 for param,style in itertools.product(ir.PARAM,ir.STYLES):
  views=[[ir.prep(g,*param,style) for g in q] for q in sel]
  if any(v[1]==0 for q in views for v in q):continue
  row=[]
  for i,j in itertools.combinations(range(4),2):
   z=(score_matrix(views[i],views[j])+score_matrix(views[j],views[i]).T)/2
   row.append((z[0,0]+z[1,1]-z[0,1]-z[1,0])/2)
  configs.append(row)
 if not configs:return None
 y=np.mean(configs,axis=0)
 alt=[]
 for perm in itertools.product([1,-1],repeat=3):
  sign=[1]+list(perm)
  alt.append(float(np.mean([sign[i]*sign[j]*e for (i,j),e in zip(itertools.combinations(range(4),2),y)])))
 return dict(nof_config=len(configs),quarter_pair_direct_minus_swapped=round5(y),positive=sum(int(k>0) for k in y),mean=round5(alt[0]),null=round5(alt),p=float(np.mean(np.array(alt)>=alt[0]-1e-12)))
out['focus']=measure_pair(3,11)
# Fixed immediate neighbors, not filtered by outcome; sequential and across-pair contrasts.
out['control']={str((a+1,b+1)):measure_pair(a,b) for a,b in [(2,3),(3,4),(10,11),(11,12),(2,10),(4,12)]}
print(json.dumps(out,indent=1))
