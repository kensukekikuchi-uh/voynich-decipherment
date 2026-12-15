"""Build two reading plates for the publicly scanned 12-field control."""
from sources import data
import numpy as np,json,sys,io
from PIL import Image,ImageDraw
from pathlib import Path
HERE=Path(__file__).resolve().parent
def run(output):
    P=Path(output);P.mkdir(exist_ok=True)
    I=Image.open(io.BytesIO(data('well-41r-hi.jpg'))).convert('RGB')
    t=np.asarray(I)
    d=json.loads((HERE/'control-41r.json').read_text())
    cx,cy=d['angle_seed_rough']
    th=np.deg2rad(np.linspace(0,360,4000,endpoint=False))
    r=np.arange(960,1220)[::-1]
    x=np.rint(cx+r[:,None]*np.sin(th)).astype(int)
    y=np.rint(cy-r[:,None]*np.cos(th)).astype(int)
    z=Image.fromarray(t[y,x]);full=Image.new('RGB',(800,z.height),'white')
    q=Image.new('RGB',(z.width*2,z.height),'white');q.paste(z,(0,0));q.paste(z,(z.width,0))
    for k in range(2):
        p=Image.new('RGB',(640,525),'white');dr=ImageDraw.Draw(p)
        for j,(name,angle,form) in enumerate(d['heading_and_first_visible_abbreviation_in_order'][k*6:(k+1)*6]):
            a=int(angle*z.width/360);b=q.crop((a-25,52,a+185,145)).resize((302,115))
            dr.text(((j%2)*320+5,(j//2)*175+15),name+' | '+form,fill='black')
            p.paste(b,((j%2)*320,(j//2)*175+34))
        p.save(P/f'wellcome-41r-opening-plate{k+1}.jpg',quality=95)
if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else '/tmp/voynich_fields_control_review')
