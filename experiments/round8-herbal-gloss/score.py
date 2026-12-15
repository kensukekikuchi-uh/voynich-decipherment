#!/usr/bin/env python3
"""Known languages, not a VMS decoder. No simulated truth for blank aliases."""
from pathlib import Path
from urllib.request import urlopen
import hashlib,sys,os,re,json,itertools,collections
from PIL import Image
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs')).resolve()
def sha(b):return hashlib.sha256(b).hexdigest()
files={'mn539-x.json':'https://digi.ub.uni-heidelberg.de/diglit/iiif/cpg539/manifest.json'}
for suffix in ('007r','007v','008r','051v'):
 files['m539-'+suffix+'.jpg']='https://digi.ub.uni-heidelberg.de/diglitData/image/cpg539/4/'+suffix+'.jpg'
src={}
if '--fetch' in sys.argv:D.mkdir(parents=True,exist_ok=True)
for f,url in files.items():
 p=D/f
 if not p.exists() and '--fetch' in sys.argv:
  buf=urlopen(url,timeout=80).read()
  if f.endswith('jpg') and buf[:2]!=b'\xff\xd8':raise SystemExit('Not an available JPEG: '+url)
  if f.endswith('json'): json.loads(buf)
  p.write_bytes(buf)
 src[f]=dict(url=url,sha256=sha(p.read_bytes()))
if (H/'checked.json').exists() and json.loads((H/'checked.json').read_text())['sources']!=src:raise SystemExit('Input has changed. Not overwriting result.')
meta=json.loads((D/'mn539-x.json').read_bytes())
crops={}
for label,f,area in [('train','007r',(260,1125,1470,2040)),('left','007v',(365,236,666,721)),('right','007v',(680,236,939,721))]:
 img=Image.open(D/f'm539-{f}.jpg').crop(area)
 crops[label]=dict(folio=f,crop=area,pixel_sha256=sha(img.tobytes()))
 if '--reader' in sys.argv:
  folder=D/'m539-reader'
  folder.mkdir(exist_ok=True)
  img.save(folder/(label+'.png'))
def norm(t):
 return t.casefold().replace('ſ','s').replace('v','u').replace('j','i').replace(' ','')
def score(left,right):
 return int(left!='?' and right!='' and norm(left)==norm(right))
def audit(a,b):
 def count(perm):
  return sum(score(a[i],b[j]) for i,j in enumerate(perm))
 indices=list(range(8));assert len(a)==len(b)==len(indices)
 hits=[i+1 for i,j in enumerate(indices) if score(a[i],b[j])]
 freq=collections.Counter(count(q) for q in itertools.permutations(indices))
 return dict(hits=hits,n=len(hits),total=8,rotation_match_counts=[count(indices[i:]+indices[:i]) for i in indices],permutations=sum(freq.values()),hist={str(k):freq[k] for k in sorted(freq)},at_least=sum(n for k,n in freq.items() if k>=len(hits)))
assert sha((H/'PREDICTION.md').read_bytes())=='f3cfacf5d1cf9443aadd769a2287ecbb061e117667cd87e42fa7b1d6341ab90e'
pred=[z.split('|')[3] for z in (H/'PREDICTION.md').read_text().splitlines() if re.match(r'^\|[1-8]\|',z)]
# A deliberate transcription of f7v current left pair (declared graphical stream).
# Independently read then checked with Erbar & Zimmermann, tab. 1–2 nos. 18,19,21–26.
right=['betonie','ossenzung','romsch kolle','beysgrese','binsange','pfeffer','','']
# Modern German names in tab.2, not spellings of any medieval German glyph group.
# Still blank if there is no physical target. No credit for general Kohl vs Gemüse-Kohl.
semantic=['Heil-Ziest','Ochsenzunge','Gemüse-Kohl','Mangold','Melisse','Pfeffer','','']
other=[t.replace('-','') for t in semantic]
resp={'sources':src,'manifest_ranges':[meta['structures'][i] for i in (3,14)],'reader':crops,
 'predicted':pred, 'attested_right':right, 'modern_right_not_diplomatic':semantic,
 'literal':audit(pred,right),'modern_gloss_only':audit(pred,other),
 'semantic_without_hyphen_variance':audit(pred,semantic)}
(H/'checked.json').write_text(json.dumps(resp,ensure_ascii=False,indent=2)+'\n')
print(sha((H/'checked.json').read_bytes()))
for k in ('literal','modern_gloss_only','semantic_without_hyphen_variance'):print(k,resp[k])

