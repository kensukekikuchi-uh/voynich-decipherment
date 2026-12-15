"""Rehydrate only pinned, public source data. Supply a new or existing folder argument.
No downloaded code is imported or run. Cached files are verified, never replaced.
"""
from pathlib import Path
import urllib.request,sys,hashlib
commits=['c83cd1dc1520d2224c861bf731ad671deb5533ae','1d703f81a2ca967560bf32e6a54782ff6651d086']
py=['f32a43bf23c0645cfc1bc20777689f9493bd65d626e114be1830ae26fc903b31','b3c397b3c2a4412bc28f0a486416c09f29d8bdcb5be0d4ea90a1440ec745a804']
readme='5bb50338d66a7e646baca29c7f92809f5acfd56ab6d336b414e8121786f585de'
yale={
 'f1r':(1006076,'d02e73e9d81daa461d39beda0340b2acccadcd9db898605fc00b4f126e3e60bf'),
 'f1v':(1006077,'43065eacad8a743816eb2b7d9acd8cf882a9bb498f1cea84602d12fede99f77d'),
 'f88r':(1037112,'a1d21ccad0df430b47f3b3df2829bbefb8c4d1644cb70310e6d1de4b01c20013')}
def sources():
 for i,c in enumerate(commits):
  for name,h in [('README.md',readme),('voynich_decoder.py',py[i])]:
   yield f'{i}-{name}',f'https://raw.githubusercontent.com/HRZULU/voynich-decoder/{c}/{name}',h
 for f,(oid,h) in yale.items():
  yield f'{f}.jpg',f'https://collections.library.yale.edu/iiif/2/{oid}/full/full/0/default.jpg',h
if __name__=='__main__':
 p=Path(sys.argv[1]);p.mkdir(exist_ok=True,parents=True)
 for name,url,h in sources():
  x=p/name
  if x.is_file():b=x.read_bytes()
  else:
   with urllib.request.urlopen(url,timeout=250)as resp:b=resp.read()
  if hashlib.sha256(b).hexdigest()!=h:raise ValueError('pinned hash mismatch: '+name)
  if not x.exists():
   with x.open('xb')as out:out.write(b)
  print(h,name)

