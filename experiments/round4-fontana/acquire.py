"""Download the public non-textual exemplars to the cache, never bundled here."""
import hashlib,urllib.request,os
from pathlib import Path
from PIL import Image
from blindprep import d,chart,panels
d.mkdir(exist_ok=True,parents=True)
items={
'font-ia0.pdf':('https://archive.org/download/bibliothequedel23fragoog/bibliothequedel23fragoog.pdf','a8f98f2b7f3e82f362816ec2721913340a60e34a0e68750c1c19559a87d9510a'),
'font-ia1.pdf':('https://archive.org/download/bibliothquedelc13fragoog/bibliothquedelc13fragoog.pdf','dc39becaa5c61252bb3c28c466b476c986ca34cb87137d7de37153f32ef75aaa'),
'font-sample.pdf':('https://media.dav-medien.de/sample/9783515115834_p.pdf','021f0b5ea00eaadf23a07558ec375d244232eefad5f92d9b49b933d67118d90a')}
for name,(url,sha) in items.items():
 p=d/name
 if not p.exists():
  with urllib.request.urlopen(url,timeout=200)as f:b=f.read()
  assert hashlib.sha256(b).hexdigest()==sha
  p.write_bytes(b)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
 print(name,'OK')
chart();panels()
for panel,bounds,dest in [('a',(1907,344,2182,935),'no-plaintext'),('b',(1194,1086,2054,1496),'plain-caption'),('b',(1121,486,1885,774),'plate-second')]:
 Image.open(d/f'plate-panel-{panel}.png').crop(bounds).save(d/f'{dest}.png')
for f in ['kranz-labels.png','plate-panel-a.png','plate-panel-b.png','plate-second.png']:print(hashlib.sha256((d/f).read_bytes()).hexdigest(),f)
