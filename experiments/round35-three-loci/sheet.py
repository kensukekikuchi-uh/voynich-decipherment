from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os,hashlib,json
D=Path(os.environ['VOY_MARG_DATA'])
ims={'55':Image.open(D/'m31f55r.jpg'),'116':Image.open(D/'m35f116r.jpg')}
entries=[
('55.4.4',(839,625,866,681),'r/s'),('116.18.12',(1997,1099,2038,1157),'s-target'),
('55.1.8',(1755,464,1786,516),'s/r'),('55.8.5',(1088,941,1124,993),'s/r'),
('55.8.6',(1412,959,1447,1009),'s'),('116.12.3',(686,867,714,903),'s'),
('116.23.8',(1533,1435,1564,1480),'s'),('116.25.8',(1724,1556,1767,1597),'s'),
('55.1.3',(917,432,952,487),'r'),('55.2.2',(508,506,538,558),'r'),
('55.8.2',(617,926,655,982),'r'),('116.18.7',(1241,1172,1275,1223),'r')]
out=Image.new('RGB',(1000,828),'white');dr=ImageDraw.Draw(out)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
ordered=sorted(entries,key=lambda z:hashlib.sha256(('f-contact35'+z[0]).encode()).digest())
for i,(k,(a,b,c,d),v) in enumerate(ordered):
 x=(a+c)//2;y=(b+d)//2
 tile=ims[k.split('.')[0]].crop((x-50,y-46,x+50,y+46)).resize((250,230),Image.Resampling.LANCZOS)
 l=250*(i%4);t=276*(i//4)
 out.paste(tile,(l,t+23));dr.text((l+7,t+2),'%02d'%(i+1),font=font,fill='black')
 for j in [0,254]:dr.line((l+125,t+j+2,l+125,t+j+20),fill='red',width=4)
fn=D/'m35tiles.png';out.save(fn)
print(hashlib.sha256(fn.read_bytes()).hexdigest())
Path('positions.json').write_text(json.dumps(ordered,indent=2)+'\n')
