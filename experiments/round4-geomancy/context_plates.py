from pathlib import Path
import sys
from PIL import Image
P=Path(__file__).resolve().parent
out=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vgeom');out.mkdir(parents=True,exist_ok=True)
# Crop positions below are measured on 633-wide Cambridge and 871-wide Yale review image.
rows=[
 ('cam-f039v.jpg',633,(146,398,580,497),'f39v-roster-1to4.png'),
 ('cam-f034v.jpg',633,(132,468,578,533),'f34v-chemin-context.png'),
 ('cam-f034v.jpg',633,(132,532,574,612),'f34v-poeple-context.png'),
 ('cam-f033v.jpg',633,(112,457,475,557),'f33v-raw-training.png'),
 ('v68-held.jpg',871,(330,155,665,350),'f68v1-N.png'),
 ('v68-held.jpg',871,(574,249,750,540),'f68v1-E.png'),
 ('v68-held.jpg',871,(365,578,680,739),'f68v1-S.png'),
 ('v68-held.jpg',871,(155,208,397,633),'f68v1-W.png'),
]
for f,w,b,fn in rows:
 im=Image.open(P/'inputs'/f)
 im.crop(tuple(round(x*im.width/w) for x in b)).save(out/fn)
 im.close()
