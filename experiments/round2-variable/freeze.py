"""Freeze split using metadata only. Does not read line body text."""
from pathlib import Path
import json,hashlib
home=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
path=Path('folds.json')
assert sha(path)=='f1527169fc3ddb3da44bc5cbdf4cd1ca3c9238fdb199f9c86241d31dd1179d89'
d=json.loads(path.read_text())
groups={v['bifolium']for v in d.values()if v['phase']=='train'}
assert groups.isdisjoint({v['bifolium']for v in d.values()if v['phase']=='test'})
assert len(groups)==37
order=sorted((hashlib.sha256(('R2-PFX/2026:'+b).encode('ascii')).hexdigest(),b)for b in groups)
out={b:dict(digest=tag,phase='test'if i<8 else 'validation' if i<16 else 'train')for i,(tag,b)in enumerate(order)}
allrows={p:dict(bifolium=v['bifolium'],**out.get(v['bifolium'],dict(phase='excluded')))for p,v in d.items()}
f=home/'r2_folds.json'
s=json.dumps(allrows,indent=2)+'\n'
if f.exists():assert f.read_text()==s
else:f.write_text(s)
print(sha(f),sha(home/'prereg.txt'))
for name in ['test','validation','train']: print(name,[b for b,v in out.items()if v['phase']==name])

