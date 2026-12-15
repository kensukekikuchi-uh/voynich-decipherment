"""Fetch only frozen public evidence files to designated cache; never execute the downloaded verifier."""
import argparse,hashlib,subprocess,os,sys,json,re
from pathlib import Path
ST=Path(os.environ.get("SANTIAGO",".."))
BASE='https://raw.githubusercontent.com/lrozanova/voynich-units/956a7c4fc39981f4d116fa3f4edfccce6d065571/data/'
FILES={'ven.zip':('https://zenodo.org/api/records/24752243/files/voynich_venetian_decipherment_release.zip/content','5e3c3093749ab9de800d8e30228397c0fb58ffea4697443cf0869ea410fe4173'),
 'ZL3b.txt':(BASE+'voynich-units/ZL3b.txt','8384ef2572444d076a9dfb22bb069808e331546832e0b456a4507adb376e7657'),
 'fir.pdf':('https://www.pluteus.it/wp-content/uploads/2014/01/nuovo%20ricettario.pdf','91b2cede3fa9a7aa1a39c2c27202ba7676fbdde1f66ef1f8d83b39f46fb5f27c'),
 'berg.pdf':('https://edizionicafoscari.it/media/pdf/article/quaderni-veneti/2024/1/art-10.30687-QV-1724-188X-2024-01-003.pdf','8409d0d654f72dba616545fb92f2d53eba9a868cd4df499b461406b3d1e6c5f4')}
def fetch(path,url,digest):
 if path.exists():assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,path
 else:
  b=subprocess.check_output(['curl','--fail','-L','-sS','--max-time','900','--max-filesize','200000000',url])
  assert hashlib.sha256(b).hexdigest()==digest,(url,'mismatching check')
  path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('xb')as f:f.write(b)
 print(path.name,'OK')
if __name__=='__main__':
 for name,(url,digest)in FILES.items():fetch(ST/name,url,digest)
 if '--seams'in sys.argv:
  D=Path(os.environ['VM_INK']);R=Path(os.environ['VM_ROOT'])/'round2-units'
  for n,q in [('ink.py','a9ccd5a67b3548350e65a3aa18b24ba0d575300b85fd1bdb2b84a43eacf0aa84'),('ink_features.npz','29ed5e2c3d9064f05d46586a609f4b20d216505f11242557b7d097e007c83ed7'),('prepare.py','01f2692f2df2cd466f7b6ed1cb7cf04e4a07534f25872830c730f5b7132c58c2')]:
   assert hashlib.sha256((R/n).read_bytes()).hexdigest()==q
  fetch(D/'glyph.zip','https://ryanallen.com/voynich/glyph-map/glyph-map.zip','d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e')
  for p in json.load(open('panel.json')):
   if not p['target']:
    assert re.fullmatch(r'f[0-9]+[rv][0-9]*',p['page'])
    assert re.fullmatch(r'https://collections.library.yale.edu/iiif/2/[0-9]+/full/full/0/default.jpg',p['url'])
    fetch(D/'raw'/(p['page']+'.jpg'),p['url'],p['sha'])
  for p in json.load(open('seams.json'))['target']:
   assert re.fullmatch(r'https://collections.library.yale.edu/iiif/2/[0-9]+/[0-9]+,[0-9]+,900,260/full/0/default.jpg',p['url'])
   fetch(ST/'details'/({3:'a',8:'c',16:'b'}[p['index']]+'.jpg'),p['url'],p['sha'])
