"""Optional exact-version input retrieval. No downloaded code is executed."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
import argparse, json, hashlib, os, sys
H=Path(__file__).resolve().parent
D=Path(os.environ.get("VOY_MARG_DATA","inputs"))
def items(include_pictures=False):
    pins=json.loads((H/'pinned.json').read_text())
    assert pins['prefix']=='https://raw.githubusercontent.com/keninayoung/Voynich_Pipeline/c7c3b66fe6c4e5ea8c172df4c607befeae823740/'
    for k,v in pins['files'].items():yield v['local'],pins['prefix']+k,v['sha256']
    yield "m27hil-1.html","https://monumenta.ch/latein/text.php?domain=&hide_apparatus=&inframe=1&lang=0&level=&links=1&rumpfid=Hildegardis+Abbatissa%2C+Physica%2C+1&tabelle=Hildegardis_Abbatissa&translation_links=","f21f63b62749f4957309df7de8f69be245e9756f9c23f5e321da78e22d58e897"
    yield "m26alc.zip","https://zenodo.org/records/21065898/files/alcorpus_0.4.0.zip?download=1","6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1"
    if include_pictures:
        yield "m27f3r.jpg","https://collections.library.yale.edu/iiif/2/1006080/311,475,1169,473/full/0/default.jpg","89582693083ec920f6c226e4b57e9c7a66a36c0e0cc4e4059c2353c8ec00cc8f"
        for n,h in [(2,"8b592e5770fcc8126447603f85c3c37a30e668d1de214e5cd5455372337d0feb"),(9,"cad67600de6d9cb0c82c2da7502dc478045b4169234f2b0f23ec9ed68d83be78"),(10,"11877d771516c0f3d9f286eeeebc8d1d9624e7fdfa66bf9f05032bac1f0b9cf5")]:
            yield f'm27G{n}.jpg',f'https://archive.org/download/bub_gb_rExBAAAAcAAJ/page/n{n}.jpg',h
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--plates',action='store_true',help='include 4 optional visual evidence files')
    ap.add_argument('--download',action='store_true',help='allow missing files to be downloaded')
    args=ap.parse_args()
    failed=0
    for name,url,sha in items(args.plates):
        assert Path(name).name==name and urlsplit(url).scheme=='https'
        target=D/name
        try:
            if target.exists():blob=target.read_bytes()
            elif args.download:
                with urlopen(Request(url,headers={'User-Agent':'Academic source comparison/1.0'}),timeout=90)as req:
                    blob=req.read()
            else:raise FileNotFoundError(name)
            hit=hashlib.sha256(blob).hexdigest()
            if hit!=sha:raise ValueError('expected '+sha+'; saw '+hit)
            if not target.exists():
                D.mkdir(exist_ok=True,parents=True)
                with target.open('xb')as h:h.write(blob)
            print(name,'ok')
        except Exception as e:
            failed+=1;print(name,e,url,file=sys.stderr)
    if failed:raise SystemExit(str(failed)+' missing or unverified source files')
if __name__=='__main__':main()

