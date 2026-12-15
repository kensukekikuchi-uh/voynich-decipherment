"""Make polar strips for manual review, credited to the owning institutions.
The output folder is temporary; no manuscript image is included in the report.
No fitted angle->word or glyph segmentation is used by the statistical test."""
from format import BASE,inputfile
from PIL import Image,ImageDraw
import numpy as np
import io,sys
from pathlib import Path
MODEL={
 # Prefix, polar center in the named downloaded reproduction, vertical
 # radial sampling bounds, horizontal ellipse factor, sector start angle.
 'ms438-p52.jpg':('wellcome_52',609,783,145,251,.75,1,-9,4,2),
 '57crop.jpg':('yale_57v',960,1132,725,945,1,.984,-75,5,4),
}
def unroll(name,output):
    prefix,x,y,r0,r1,step,stretch,start,px,panels=MODEL[name]
    image=Image.open(io.BytesIO(inputfile(name))).convert('RGB')
    a=np.asarray(image)
    theta=np.radians(np.arange(360*px)/px+start)
    r=np.arange(r0,r1,step)[::-1]
    X=np.rint(x+stretch*r[:,None]*np.sin(theta)).astype(int)
    Y=np.rint(y-r[:,None]*np.cos(theta)).astype(int)
    use=(X>=0)&(X<a.shape[1])&(Y>=0)&(Y<a.shape[0])
    b=np.full((*X.shape,3),240,dtype='uint8')
    b[use]=a[Y[use],X[use]]
    strip=Image.fromarray(b)
    text=ImageDraw.Draw(strip)
    for k in range(0,360,10):
        text.line((k*px,0,k*px,7),fill='#2457a8',width=1)
        text.text((k*px,8),str(k+start),fill='#2457a8')
    width=strip.width//panels
    for j in range(panels):strip.crop((width*j,0,width*(j+1),strip.height)).save(output/f'{prefix}_{j+1}.jpg')
def run():
    path=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/voynich_calendar_strips')
    path.mkdir(exist_ok=True)
    for n in MODEL:unroll(n,path)
    print(path)
if __name__=='__main__':run()
