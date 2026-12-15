"""Post hoc r/s perturbation of the illustrative Q20 pair, no reselection."""
import os,sys,json
from pathlib import Path
from fractions import Fraction
import audit
A=json.loads(Path('distance.json').read_text())['dist']
B=json.loads(Path('control_dist.json').read_text())['dist']
k=audit.IDs.index(8)
data=Path('variant.json');result={}
if len(sys.argv)>1:
 m=audit.read_manual(sys.argv[1],audit.read(Path(os.environ['VOY_MARG_DATA'])))
 assert audit.make(m)['dist']==A
 L={name:[round(Fraction(1000*audit.lev('pura',s),max(4,len(s)))) for s in m[name].values()] for name in ['Sh','Bell']}
 if not data.exists():data.write_text(json.dumps(L,indent=1)+'\n')
 else:assert L==json.loads(data.read_text())
L=json.loads(data.read_text())
for name in L:
 mat=B['Alternative to '+name].copy()
 mat[k]=L[name]
 result['pura to '+name]=audit.calc(mat)
audit.IDs=tuple(i for i in audit.IDs if i!=8)
for name in L:
 for tag,d in [('Alternative',B),('V7',A)]:
  mat=d[tag+' to '+name].copy()
  del mat[k]
  result['drop8 '+tag+' to '+name]=audit.calc(mat)
print(json.dumps(result,indent=1))
