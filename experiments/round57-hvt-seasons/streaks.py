"""Prepare an anonymized local-only reading plate. No outside artwork is packaged."""
from pathlib import Path
import os,hashlib,random,sys
from PIL import Image,ImageDraw,ImageFont
panels=[[[1295,712,2300,1170],0],[[2310,1110,2790,2410],90],[[1280,2317,2350,2870],180],[[787,1063,1282,2400],270]]
# Each rect is local to one panel after rotation. .16a/b/c: groups with return-like letters.
boxes={
'2a':(103,149,231,227),
'2b':(391,103,519,181),
'3':(583,157,711,235),
'4-control':(242,264,370,342),
'8':(1155,115,1283,193),
'9a':(133,232,261,310),
'12':(645,70,773,148),
'13':(667,112,795,190),
'16a':(471,307,599,385),
'16b':(647,279,775,357),
'16c':(740,258,868,336),
'18':(329,61,457,139),
'19':(404,121,532,199),
'20b':(557,159,685,237)}
def panel(k):
 n=int(k.rstrip('abc').split('-')[0]); return int(n>6)+int(n>11)+int(n>17)
im=Image.open(Path(os.environ['VOY_MARG_DATA'])/'1006229.jpg')
local=[im.crop(q).rotate(ang,expand=True) for q,ang in panels]
keys=list(boxes);random.Random(5740).shuffle(keys)
plate=Image.new('RGB',(2*483,7*266),'white');draw=ImageDraw.Draw(plate)
for j,k in enumerate(keys):
 x=j%2*483;y=j//2*266
 tile=local[panel(k)].crop(boxes[k]).resize((416,254),Image.Resampling.LANCZOS)
 plate.paste(tile,(x+56,y)); draw.text((x+1,y+120),f'{j+1:02}',font=ImageFont.truetype('DejaVuSans.ttf',28),fill='darkblue')
plate.save(sys.argv[1]); print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest());print(*keys)
