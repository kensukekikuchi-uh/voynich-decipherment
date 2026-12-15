"""Local plate from published map. Co-ordinates refer only to m61project.jpg."""
import os, sys, random, hashlib
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
points={
 'Cosenza': (7009,5139),'Spesano':(7205,5207),'Rosano':(7317,4969),
 'C.Rose': (7096,5078),'Bisignano': (7193,5010),'Isola':(5562,3834),
 'S.Eufemia':(6862,5363), 'Alife':(6025,3887), 'Amal|fi.':(5949,4295),
 'Anfidena':(5675,3829),'Bena|fro':(5917,3917),'D3':(7091,5219)}
keys=list(points)
random.Random(6136).shuffle(keys)
def make():
 root=Path(os.environ.get("VOY_MARG_DATA","inputs"))
 im=Image.open(root/"m61project.jpg")
 plate=Image.new("RGB",(930,1132),"white")
 draw=ImageDraw.Draw(plate)
 for i,key in enumerate(keys):
  x=i%3*310
  y=i//3*283
  a,b=points[key]
  crop=im.crop((a-30,b-32,a+30,b+32)).resize((240,256),Image.Resampling.LANCZOS)
  plate.paste(crop,(x+55,y+13))
  draw.text((x+4,y+114),f"{i+1:02}",font=ImageFont.truetype("DejaVuSans.ttf",28),fill="darkblue")
  for yy in [y+1,y+269]:draw.line((x+175,yy,x+175,yy+11),fill="red",width=3)
 plate.save(sys.argv[1])
 print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
 print(*keys)
if __name__=='__main__':make()

