"""Local-only i-count clips. Numbers are analyst-defined order, not labels."""
import os, sys, random, hashlib
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
points={
 'r17.3':(1067,1398), 'r21.3':(1071,1624), 'r21.6':(1550,1602),
 'r26.4':(1330,1930), 'r26.5':(1647,1940), 'r26.6':(1904,1947),
 'v20.1':(1105,1544), 'v20.3':(1414,1534), 'v21.1':(1071,1606),
 'v21.3':(1486,1592), 'v24.2':(1189,1795), 'v25.1':(1104,1865),
 'v35.1':(1052,2570), 'v35.2':(1255,2570)}
def make():
 root=Path(os.environ.get("VOY_MARG_DATA","inputs"))
 im={p:Image.open(root/("100618"+n+".jpg")) for p,n in [('r','8'),('v','9')]}
 keys=list(points)
 random.Random(6026).shuffle(keys)
 plate=Image.new("RGB",(994,1540),"white")
 draw=ImageDraw.Draw(plate)
 for i,key in enumerate(keys):
  x=i%2*497
  y=i//2*220
  a,b=points[key]
  crop=im[key[0]].crop((a-72,b-34,a+72,b+34)).resize((432,204),Image.Resampling.LANCZOS)
  plate.paste(crop,(x+54,y+8))
  draw.text((x+4,y+88),f"{i+1:02}",font=ImageFont.truetype("DejaVuSans.ttf",28),fill="darkblue")
 plate.save(sys.argv[1])
 print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
 print(*keys)
if __name__=='__main__':make()

