#!/usr/bin/env python3
"""Optional reproduction helper. Only public immutable inputs whose expected SHA is recorded.
No overwrite, writes under specified **new** directory; no manuscript images needed for counts."""
import argparse,subprocess,hashlib
from pathlib import Path
a=argparse.ArgumentParser()
a.add_argument('directory')
a.add_argument('--skip-dictionary',action='store_true')
a.add_argument('--visual',action='store_true')
o=a.parse_args()
base=Path(o.directory)
base.mkdir(parents=True,exist_ok=False)
def grab(url,h,out):
    b=subprocess.check_output(['curl','-fLsS','--max-time','300','--retry','2',url])
    assert hashlib.sha256(b).hexdigest()==h,url
    out.parent.mkdir(exist_ok=True,parents=True)
    with out.open('xb')as fp:fp.write(b)
    print(out,h)
for s in Path('LOCK').read_text().splitlines():
    h,k=s.split()
    if k.endswith('.txt'):
        grab('https://www.voynich.nu/data/'+Path(k).name,h,base/k)
    if k.endswith('.zip') and not o.skip_dictionary:
        grab('https://www.adfontes.uzh.ch/media/files/5_Ressourcen/cappelli.zip',h,base/'cappelli.zip')
if o.visual:
    for n,id,h in [('f33v','1006139','41b148c40e9cf73c63044c5415d3c2bbeebffc20153a36762f35e8134da42941'),
                   ('f73v','1006207','4227e5261bb5986e605ddb4f58fa1526640955d778c06916a1c34734bb431141'),
                   ('f103r','1006254','28a65644ebf9a16dc41c073e6535117d924765fae6af474dbd1e3fe2b167beda')]:
        grab('https://collections.library.yale.edu/iiif/2/'+id+'/full/full/0/default.jpg',h,base/(n+'.jpg'))
