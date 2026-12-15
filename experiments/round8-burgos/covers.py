"""Rebuild original image coordinate list from checked Yale photographs and Ryan Allen glyph map, no image redistribution."""
import sys,zipfile,csv,io,hashlib
from pathlib import Path
def digest(x):return hashlib.sha256(Path(x).read_bytes()).hexdigest()
boxes=[
 ('f1r','f1r.1 fields 5-10 portion',1410,362,880,255),
 ('f7v','f7v.1',458,296,1940,287),
 ('f7v','f7v.7 interrupted by plant (also .8-9)',1370,847,800,406),
 ('f68r','f68r1.1 beginning',302,315,875,265),
 ('f101v+f102r-part','f102r1.3-4 beginning on first f102r panel',2960,760,1340,320)]
def inventory(zipf,paths):
    assert digest(zipf)=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
    with zipfile.ZipFile(zipf) as z:
        data={x['image']:x for x in csv.DictReader(io.StringIO(z.read('glyph-map/pages.tsv').decode()),delimiter='\t')}
    records=['image\tlocus\tx\ty\twidth\theight\toriginal\tsha256']
    for i,k,x,y,w,h in boxes:
        r=data[i];assert x+w<=int(r['width']) and y+h<=int(r['height'])
        if i in paths:assert digest(paths[i])==r['sha256'],i
        records.append('\t'.join(map(str,(i,k,x,y,w,h,r['iiif_image'],r['sha256']))))
    Path('images.tsv').write_text('\n'.join(records)+'\n')
    print('Indexed',len(records)-1,'crops, validated',len(set(z[0] for z in boxes)&set(paths)),'source photographs')
if __name__=='__main__':inventory(sys.argv[1],dict(s.split('=',1) for s in sys.argv[2:]))
