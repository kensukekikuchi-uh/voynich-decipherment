"""Use archival pixels without altering colour or drawing on the items; marks are in the margins."""
import hashlib,json,os
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(os.environ["VOY_MARG_DATA"])
boxes=[[248,688,210],[248,1200,144],[248,972,2076],[248,1846,1637],[252,645,553],[252,877,550],[252,1895,540],[252,1047,1015],[252,2108,1128],[252,2518,1195],[277,716,566]]
refs=['f100r.1','f100r.3','f100r.18','f100r.20','f102v2.3','f102v2.4','f102v2.7','f102v2.11','f102v2.14','f102v2.15','f116v.1.first']
s=json.loads(Path("sources.json").read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def orig(src):
 f=f"1006{src}.jpg"
 assert sha((D/f).read_bytes())==s[f]['sha256']
 return Image.open(D/f)
imgs={src:orig(src) for src,x,y in boxes}
seed=Path('ADDENDUM.md').read_bytes()
order=sorted(range(len(boxes)),key=lambda i:sha(seed+refs[i].encode('ascii')))
t=Image.new("RGB",(4*216,3*256),"white")
draw=ImageDraw.Draw(t)
for i,j in enumerate(order):
 src,x,y=boxes[j];r,c=divmod(i,4)
 a,b=216*c,256*r
 t.paste(imgs[src].crop((x-49,y-54,x+49,y+54)).resize((196,216),Image.Resampling.NEAREST),(a+10,b+22))
 draw.text((a+3,b+2),f'{i+1:02}',fill='black',font_size=16)
 for y1 in [4,240]: draw.line((a+108,b+y1,a+108,b+y1+14),fill="#dd1b17",width=3)
out=D/'m49cells.png';t.save(out)
print(sha(out.read_bytes()))
print([refs[j] for j in order])
