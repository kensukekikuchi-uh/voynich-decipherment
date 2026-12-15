"""Offline verification. Inputs are not distributed; print URLs with --list."""
from pathlib import Path
import sys,os,json,hashlib
from PIL import Image
D=Path(os.environ.get('VOY_MARG_DATA','.'))
I=Path(os.environ.get('VOY_IMG_DATA',D))
v='https://digi.vatlib.it/iiifimage/MSS_Vat.ebr.550/Vat.ebr.550_'
y='https://collections.library.yale.edu/iiif/2/'
suffix='/full/full/0/default.jpg'
imgs=[
 (D,'m45v141r.jpg',v+'0285_fa_0141r.jp2'+suffix,'f40294cc6385b37f8dbc3664bb5bb6947d9cdd0ae9a18d9683a77713d66a9861',(815,547,1034,691)),
 (D,'m45v147v.jpg',v+'0298_fa_0147v.jp2'+suffix,'b09ef7b695cb328eeff1e3dc8d3a6f02c36626ad980badfe6ae29fe62dbf6233',(747,1030,894,1168)),
 (I,'f99v.jpg',y+'1006247'+suffix,'111f6dfc34b8ecb9230cb5a0d144afef4cbd788048ddda2f440108941c91d5e5',(357,676,670,829)),
 (I,'f85r+f86v-part.jpg',y+'1006229'+suffix,'dde619e85e35601b9206051389873f6cb092a17f04a8fcd02b32fe3961ea37ce',(5500,2428,6326,2552)),
 (I,'f1r.jpg',y+'1006076'+suffix,'d02e73e9d81daa461d39beda0340b2acccadcd9db898605fc00b4f126e3e60bf',(975,1532,1246,1640)),
 (I,'f8r.jpg',y+'1006090'+suffix,'2dfbbfab02ca4220a7ad1ade4b6be69d0401df9a64762e3883ffa87640e07e7e',(1850,2040,2102,2128))]
if '--list' in sys.argv:
    for v in json.loads(Path('versions.json').read_text()):print(v+'.zip','https://codeload.github.com/scott-schechter/voynich-decoded/zip/'+v)
    print('m43repo.zip','https://codeload.github.com/mruckman1/voynich/zip/59472f00905ad923258bf529ea1420b35694ffa3')
    for _,n,u,_,_ in imgs:print(n,u)
    raise SystemExit
out={}
for root,n,url,h,crop in imgs:
    p=root/n
    if n=='f99v.jpg' and not p.is_file():p=D/'1006247.jpg'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h,p
    im=Image.open(p)
    c=im.crop(crop)
    x,y=crop[:2]
    u=url.replace('/full/full/',f'/{x},{y},{c.width},{c.height}/full/')
    out[n]={'sha256':h,'url':url,'size':im.size,'xyxy':crop,'region':u}
print(json.dumps(out,indent=2))
