import re,hashlib,json
from pathlib import Path
p=Path('ZL3b-n.txt')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
split={}
for line in p.read_text(encoding='latin-1').splitlines():
 m=re.match(r'^<(f[^>.]+)>\s+<!',line)
 if not m: continue
 meta=dict(re.findall(r'\$(\w)=([^ >]+)',line))
 b=meta['Q']+'/'+meta['B']
 h=hashlib.sha256(b.encode('ascii')).hexdigest()
 split[m[1]]=dict(bifolium=b,digest=h,phase='test' if int(h,16)%5==0 else 'train',currier=meta.get('L','?'))
f=Path('folds.json'); payload=json.dumps(split,ensure_ascii=True,indent=2)+'\n'
if f.exists():assert f.read_text()==payload
else:f.write_text(payload)
print('SHA256',hashlib.sha256(payload.encode('ascii')).hexdigest(),len(split),'pages')
print([k for k,v in split.items() if v['phase']=='test'])
