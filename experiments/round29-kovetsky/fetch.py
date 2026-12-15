"""Only if needed: cache the public primary files; never import or run their code."""
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
import os,hashlib
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
K=Path(os.environ.get('VM_KOV',R/'kov'));K.mkdir(exist_ok=True,parents=True)
tip='646580b9f4d563230691a05a71cd9dc7ba83e8b1'
intro='8e0f7b83bc32fe7431cfc4a24b787761dbeddf99'
def path(name):
 c=intro if name.startswith('early-')else tip
 f=name.removeprefix('early-')
 if f=='f71r.jpg':return 'https://collections.library.yale.edu/iiif/2/1006202/full/full/0/default.jpg'
 prefix={'eva_ivtff.txt':'data/','README_TRANSLATION.md':'','f114r.md':'translated/'}.get(f,'results/')
 return 'https://raw.githubusercontent.com/MikeKovetsky/voynich-translation/'+c+'/'+prefix+f
def ingest(entry):
 expected,name=entry.split();p=K/name
 if p.exists():b=p.read_bytes()
 else:
  with urlopen(path(name),timeout=60)as r:b=r.read()
 assert hashlib.sha256(b).hexdigest()==expected,name
 if not p.exists():p.write_bytes(b)
 print(name,'ok')
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=3)as pool:list(pool.map(ingest,Path(__file__).with_name('INPUT.sha256').read_text().strip().splitlines()))

