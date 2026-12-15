"""Same-page shape check. Crops from rotated regions; no stroke operations."""
from inverse import *
from PIL import Image,ImageDraw,ImageFont
import random
boxes=[[686,490,956,765,-50],[1920,1030,2250,1320,54],[1790,1470,2070,1795,58],[1175,1360,1610,1675,-52],[1760,1310,2170,1730,42],[1340,1300,1860,1810,145],[1450,1060,1770,1440,-125]]
picks=[(0,240,202,1,5),(0,168,202,1,2),(1,154,236,6,1),(1,216,234,6,3),
       (1,271,236,6,5),(3,286,349,9,1),(3,353,325,9,3),(3,441,301,9,6),
       (2,71,252,12,1),(5,286,341,13,1),(5,441,341,13,7),(5,532,341,13,10)]
def make():
    src=Path(os.environ.get('F57_IMAGE','/tmp/vm-units/sign/f57v.jpg'))
    checked(src,'2bf46dbeaaaab4a97075f46f503582da0eef2b352eb92277d7a3b6db1a3a0b8c')
    im=Image.open(src)
    random.Random(57001).shuffle(picks)
    out=Image.new('RGB',(4*232,3*200),'white');d=ImageDraw.Draw(out)
    try:font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    except:font=ImageFont.load_default()
    for i,(k,x,y,row,g) in enumerate(picks):
        b=boxes[k]
        z=im.crop(b[:4]).rotate(b[4],expand=True,resample=Image.Resampling.BICUBIC)
        t=z.crop((x-23,y-17,x+23,y+17)).resize((230,170),Image.Resampling.LANCZOS)
        l=i%4*232; top=i//4*200
        out.paste(t,(l,top+27));d.text((l+8,top+1),f'{i+1:02d}',font=font,fill='black')
        for j,h in [(27,45),(181,196)]:d.line((l+115,top+j,l+115,top+h),fill='red',width=3)
    out.save(P/'round.png')
    print(json.dumps(picks))
if __name__=='__main__': make()
