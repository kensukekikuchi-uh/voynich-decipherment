"""Recreate the anonymous endpoint panel from Yale's photographs; no output saved in the bundle."""
import os,json,hashlib,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(os.environ.get('TRDIR','/tmp/vm-units/turkic'))
RAW=Path(os.environ.get('VM_INK','/tmp/vm-units'))/'raw'
# Page coords x0,y0 start of first letter (from Allen except 78v.19), then local x-height = height of the next c, in original pixels.
L={
 'f75r.10.w10':(2301,917,21),'f75v.10.w4':(1134,654,21),'f76r.20.w4':(693,1091,18),'f76v.21.w9':(2302,1656,17),
 'f77v.12.w1':(797,1224,24),'f79v.4.w8':(2268,533,20),'f83r.14.w6':(1451,1155,23),
 'f78v.16.w5':(1938,1269,21),'f78v.19.w1':(1043,1422,20),'f78v.29.w1':(1038,2767,26)}
# orientation correction: use line spanning adjacent c..e bottoms, averaged angular slope dY/dX with absolute cap .12. Keep raw endpoint gaps separately.
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 out=D/'blind';out.mkdir(exist_ok=True,parents=True)
 named=list(L);random.Random(757879311).shuffle(named)
 refs={};seq=[]
 for i,r in enumerate(named):
  key=chr(65+i);n=r.split('.')[0];p=RAW/(n+'.jpg')
  if not p.exists():p=D/(n+'.jpg')
  if n not in refs:refs[n]=sha(p)
  x,y,h=L[r];x-=35;y-=20
  size=(112,94)
  raw=Image.open(p).convert('RGB').crop((x,y,x+size[0],y+size[1]))
  width,height=448,376
  buf=Image.new('RGB',(532,428),'white')
  buf.paste(raw.resize((width,height),Image.Resampling.LANCZOS),(42,26))
  draw=ImageDraw.Draw(buf);f=ImageFont.load_default(size=13)
  for j in range(0,111,5):
   a=42+4*j
   for b,s in [(26,-1),(26+height,1)]:draw.line((a,b,a,b+s*(8 if j%10==0 else 4)),fill='#30056e',width=1)
   if j%10==0:
    for b in (8,418):draw.text((a,b),str(j),font=f,anchor='mm',fill='#160040')
  for j in range(0,91,5):
   b=26+4*j
   for a,s in [(42,-1),(42+width,1)]:draw.line((a,b,a+s*(8 if j%10==0 else 4),b),fill='#30056e',width=1)
   if j%10==0:
    for a in (20,510):draw.text((a,b),str(j),font=f,anchor='mm',fill='#160040')
  draw.text((11,11),key,font=ImageFont.load_default(size=21),anchor='mm',fill='#15004d')
  seq.append(dict(panel=key,id=r,xywh=[x,y,*size],h=h))
  buf.save(out/(key+'.png'))
 for j in range(5):
  p=Image.new('RGB',(1064,428),'white')
  for sub in range(2):
   panel=seq[2*j+sub]['panel'];p.paste(Image.open(out/(panel+'.png')),(532*sub,0))
  p.save(out/('Sheet'+str(j+1)+'.png'))
 scores={p.name:sha(p) for p in sorted(out.glob('Sheet*.png'))}
 print(scores)
 data=dict(order=seq,photos=refs,panels=scores)
 t=Path('packet.json');s=json.dumps(data,sort_keys=True,indent=1)+'\n'
 if t.exists():assert t.read_text()==s
 else:t.write_text(s)
if __name__=='__main__':run()
