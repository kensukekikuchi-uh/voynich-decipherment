"""Produce crop recipes, not copies of images. Input is the Allen public text/coordinate archive, then key=value file names to verify."""
from pathlib import Path
import csv,io,zipfile,hashlib,sys
SHA='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
def digest(x):return hashlib.sha256(Path(x).read_bytes()).hexdigest()
def inventory(zipf,boxes,paths,output='images.tsv'):
    assert digest(zipf)==SHA
    with zipfile.ZipFile(zipf) as z:
        data={x['image']:x for x in csv.DictReader(io.StringIO(z.read('glyph-map/pages.tsv').decode()),delimiter='\t')}
    records=['image\tlocus\tx\ty\twidth\theight\tdegrees\toriginal\tsha256']
    for i,k,x,y,w,h,a in boxes:
        r=data[i];assert x+w<=int(r['width']) and y+h<=int(r['height'])
        if i in paths:assert digest(paths[i])==r['sha256'],i
        records.append('\t'.join(map(str,(i,k,x,y,w,h,a,r['iiif_image'],r['sha256']))))
    Path(output).write_text('\n'.join(records)+'\n')
    print('Indexed',len(records)-1,'crops, validated',len(set(z[0] for z in boxes)&set(paths)),'source photographs')
cases=[
 ('f77r','f77r.5 and .6',1310,115,640,352,0),
 ('f23v','f23v.1',1110,275,1150,290,0),
 ('f85v+f86r','fRos.45',6312,2450,495,260,180),
 ('f53r','f53r.5 and .9',225,2505,560,505,0),
 ('f3r','f3r.5',330,815,380,200,0),
 ('f3r','f3r.16',1360,1989,430,177,0),
 ('f3r','f3r.18',1750,2164,502,295,0),
 ('f3r','f3r.20',1320,2340,505,210,0),
 ('f6r','f6r.2',1680,390,440,180,0)]
if __name__=='__main__':
    inventory(sys.argv[1],cases,dict(s.split('=',1) for s in sys.argv[2:]))
