"""Recreate small regions for visual review. No output is included by default."""
from sources import path,BASE
from PIL import Image,ImageDraw
from pathlib import Path
import sys,subprocess
S=[
 ('f57v','57crop.jpg',(861,1048,1050,1228),None),
 ('f67r2','67r.jpg',(3585,1365,3795,1555),None),
 ('f68r3','68r.jpg',(5730,1604,6132,2060),None),
 ('heidelberg','geo103r.jpg',(739,941,958,1153),None),
 ('57r-rough-reverse','57r.jpg',(580,570,870,850),(725,710)),
 ('67v-rough-reverse','67v.jpg',(920,1120,1770,1780),(1335,1480)),
 ('68v-rough-reverse','68v.jpg',(1600,1360,2480,2180),(2035,1775))]
def run(dest):
    P=Path(dest);P.mkdir(exist_ok=True)
    for label,n,c,m in S:
        i=Image.open(path(n)).crop(c)
        i.thumbnail((490,520))
        if i.width<330:i=i.resize((i.width*2,i.height*2),Image.Resampling.NEAREST)
        if m:
            x=(m[0]-c[0])*i.width/(c[2]-c[0]);y=(m[1]-c[1])*i.height/(c[3]-c[1])
            ImageDraw.Draw(i).ellipse((x-12,y-12,x+12,y+12),outline='blue',width=1)
        i.save(P/(label+'.png'))
    subprocess.run(['pdfimages','-f','12','-l','12','-j',str(path('gwara.pdf')),str(P/'held_public_photo')],check=True)
    photo=next(Image.open(fn) for fn in sorted(P.glob('held_public_photo-*.jpg')) if Image.open(fn).size==(728,683))
    m=Image.new('RGB',(480,240),'white')
    for j,(x,y) in enumerate([(277,353),(458,347)]):
        p=photo.crop((x-28,y-28,x+28,y+28)).resize((240,240),Image.Resampling.NEAREST)
        m.paste(p,(j*240,0))
    m.save(P/'Gwara-fig17-review.png')
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else '/tmp/voynich_pivots')
