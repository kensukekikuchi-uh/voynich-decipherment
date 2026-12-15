"""Local plate from published map. Co-ordinates refer only to m61zb1595.jpg."""
import os, sys, random, hashlib
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
points={
 'Cosenza':(6241,4972),'C Rose':(6363,4931),'Bisignano':(6376,4880),
 'Rosano':(6452,4834),'Isola':(4751,3756),'Alife':(5244,3789),
 'Benafro':(5108,3790),'Anfridena':(4947,3734),'S Eufemia':(6004,5202),
 'D3':(6217,5075),'Polosa':(5410,3906),'Postiza':(6490,4384)}
keys=list(points)
random.Random(6137).shuffle(keys)
def make():
 root=Path(os.environ.get("VOY_MARG_DATA","inputs"))
 im=Image.open(root/"m61zb1595.jpg")
 plate=Image.new("RGB",(930,1132),"white")
 draw=ImageDraw.Draw(plate)
 for i,key in enumerate(keys):
  x=i%3*310
  y=i//3*283
  a,b=points[key]
  crop=im.crop((a-25,b-28,a+25,b+28)).resize((240,256),Image.Resampling.LANCZOS)
  plate.paste(crop,(x+55,y+13))
  draw.text((x+4,y+114),f"{i+1:02}",font=ImageFont.truetype("DejaVuSans.ttf",28),fill="darkblue")
  for yy in [y+1,y+269]:draw.line((x+175,yy,x+175,yy+11),fill="red",width=3)
 plate.save(sys.argv[1])
 print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
 print(*keys)
if __name__=='__main__':make()

