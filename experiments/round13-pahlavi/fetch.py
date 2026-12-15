"""Retrieve only the linked primary documents. No execution of downloaded code."""
from pathlib import Path
import json,sys,os,hashlib
from urllib.request import Request,urlopen
H=Path(__file__).resolve().parent;D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
D.mkdir(exist_ok=True,parents=True)
docs={
 'm13-titbs.html':('https://titus.uni-frankfurt.de/didact/idg/iran/mpers/mpersbsx.htm','83799d34776b726d74a8fd4477a21fc8d449dc72fccb3c4f06fb5237e8796b0b'),
 'm13-ii.html':('https://titus.uni-frankfurt.de/texte/etcs/iran/miran/mpers/bundahis/bunda002.htm','196bffd44f28e36c47be19d232bf23a954bfa9d1906adb8040eccc18d9c426e8'),
 'm13-xxii.html':('https://titus.uni-frankfurt.de/texte/etcs/iran/miran/mpers/bundahis/bunda022.htm','4b1811306a2b856e1b2dcf2461d08a8c9da182b9ac96cfdb9ce5b659ed0ef06d'),
}
for v in json.loads((H/'transcriptions.json').read_text()).values():
 docs[v['source']]=('https://www.voynich.nu/data/'+v['source'],v['sha256'])
if '--images' in sys.argv:
 docs.update({
 'm13phrsrc.tar.gz':('https://arxiv.org/src/1709.01634v2','e9ec91e7f4463d87166cf902849861649d52406f75c9a789e57eb9a6aa2c7912'),
 'm13phr.pdf':('https://arxiv.org/pdf/1709.01634v2','f56d0f861084e3b31196f351d3bf643044ac4e3d20c828aa410f618694ff746e'),
 'm13-titkap.jpg':('https://titus.uni-frankfurt.de/didact/idg/iran/mpers/kap1.jpg','80f5bf294e114d10000587975415bcdea13c2c6a1cf5df34f96c3efacbe07d06')})
 for name,j in json.loads((H/'yale.json').read_text()).items():docs[name]=(j['url'],j['sha256'])
for name,(url,sha) in docs.items():
 paths=[D,H.parent,H.parent/'structure',H.parent/'calendar'/'yale']
 old=next((d/name for d in paths if (d/name).is_file()),None)
 if old:
  assert hashlib.sha256(old.read_bytes()).hexdigest()==sha,name
  print(name,'OK');continue
 if '--offline' in sys.argv:raise FileNotFoundError(name)
 with urlopen(Request(url,headers={'User-Agent':'VoynichControl/1.0 (reproducibility)'}),timeout=120) as r:b=r.read()
 assert hashlib.sha256(b).hexdigest()==sha,(name,'different file; inspect version, do not override')
 (D/name).write_bytes(b);print(name,len(b))

