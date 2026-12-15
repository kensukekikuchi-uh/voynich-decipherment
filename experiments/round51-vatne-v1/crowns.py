"""Materialize the masked chart only when requested; all points in original Yale native pixels."""
from PIL import Image,ImageDraw,ImageFont
import os,sys,hashlib
from pathlib import Path
D=Path(os.environ.get('VOY_MARG_DATA','../../voy_marginal'))
def make(out):
 p=D/'m19imgs/f9v.jpg'; assert hashlib.sha256(p.read_bytes()).hexdigest()=='790a7493a31133cf9375fb7471d1d1167df4988bcadeb74ea2528a0ba562e693'
 im=Image.open(p);c=Image.new('RGB',(4*208,3*160),'#fff');d=ImageDraw.Draw(c)
 cells=[('2.3',1043,639,'k'),('2.4',1231,624,'A'),('2.9',2067,595,'t'),('2.10',2225,604,'k'),('3.1',674,707,'k'),('3.3',975,709,'k'),('3.5',1376,699,'t'),('3.6',1545,697,'t'),('3.7',1763,696,'k'),('4.1',669,781,'t'),('4.3',941,781,'B'),('4.4',1147,763,'t')]
 cells.sort(key=lambda z:hashlib.sha256(('R51p44/'+z[0]).encode()).digest())
 for i,(name,x,y,k) in enumerate(cells):
  a=i%4*208;b=i//4*160
  c.paste(im.crop((x-44,y-43,x+44,y+13)).resize((176,112),Image.Resampling.LANCZOS),(a+16,b+23))
  d.text((a+4,b+2),'%02d'%(i+1),fill='black',font=ImageFont.load_default(size=16))
  d.rectangle((a+103,b+8,a+105,b+21),fill='#ef2222')
  d.rectangle((a+103,b+136,a+105,b+149),fill='#ef2222')
 c.save(out)
 print(cells,hashlib.sha256(Path(out).read_bytes()).hexdigest())
if __name__=='__main__':make(sys.argv[1])
