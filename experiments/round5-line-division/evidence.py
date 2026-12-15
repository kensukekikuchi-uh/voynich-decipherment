"""Optional image audit for the four ZL matches. No scans are redistributed.
Use private input cache from ../round2-units, or use --fetch to fill only these files.
"""
from pathlib import Path
from zipfile import ZipFile
import hashlib,sys,json,subprocess,csv,io,importlib.util
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('p',here.parent/'round2-units'/'prepare.py')
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
# All coordinates are in native IIIF pixels, including f57r read on a 2200-wide rendition.
records=[
 ('f99r.42','f99r',1870,2170,554,165,'cheom','anchored by the preceding visible daiin; endpoint absent in Allen word list'),
 ('f99r.43','f99r',360,2225,360,170,'daiin','descender of preceding line nearby; do not normalize to dain'),
 ('f8r.11','f8r',421,2000,494,160,'cheodaiin','weak initial ink; not a claim that this is an indivisible word'),
 ('f108r.19','f108r',2020,1240,320,170,'om','o and m are not touching'),
 ('f108r.20','f108r',273,1240,300,180,'dain','nearby first-position loop and minims; spelling from two transcriptions'),
 ('f57r.1','f57r',597,199,347,135,'odain','matched 2200-pixel Yale rendition; low contrast'),
 ('f113v.18','f113v',2130,1100,320,180,'opam','a plus final tall descending form'),
 ('f113v.19','f113v',352,1205,320,190,'daiin','separate start on next line'),
 ('f86v6.20','f85r+f86v-part',6800,1495,400,245,'opdaiin','open space between p and d; segmentation is a transcription decision'),
 ('f104r.41','f104r',2160,2740,440,150,'dar','edge is distinct'),
 ('f104r.42','f104r',350,2760,530,180,'y','short separate start between lines 41 and 43; no Allen word box for this line'),
 ('f66r.69','f66r',1392,1662,320,160,'dary','rather faint central letters')]
def checked(path,url,sha):
    if not path.exists() and '--fetch' in sys.argv:
        path.parent.mkdir(exist_ok=True,parents=True)
        b=subprocess.check_output(['curl','-sfSL','--retry','1','--max-time','420',url])
        assert hashlib.sha256(b).hexdigest()==sha
        with path.open('xb')as f:f.write(b)
    assert p.digest(path)==sha,(path,'missing or wrong SHA256')
def main(root,out):
    m=root/'glyph.zip'
    checked(m,p.MAPURL,p.MAPSHA)
    with ZipFile(m)as z:pages={a['image']:a for a in p.table(z,'pages')}
    used={}
    for locus,sig,x,y,w,h,token,note in records:
        d=pages[sig];url=d['iiif_image'];path=root/'raw'/(sig+'.jpg')
        assert x+w<int(d['width'])and y+h<int(d['height'])
        source=url;sha=d['sha256']
        if sig=='f57r':
            source=url.replace('/full/full/','/full/2200,/')
            path=root/'raw'/'f57r2200.jpg'
            sha='c040461eb25a6060c318bd91ca7eeed502e19003afc55f67809c9be0ce79a4b7'
        checked(path,source,sha)
        used[locus]=dict(cover=url.replace('/full/full/',f'/{x},{y},{w},{h}/full/'),witness=token,note=note,
                         region_xywh=[x,y,w,h],fulldim=[int(d['width']),int(d['height'])],source=source,checked_sha256=sha)
    (out/'locations.json').write_text(json.dumps(used,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
