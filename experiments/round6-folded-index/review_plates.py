from pathlib import Path
from PIL import Image,ImageDraw
import sys
BASE=Path(__file__).resolve().parent
D=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vfold6/review');D.mkdir(exist_ok=True,parents=True)
def plate(out, names, shape, maxsize):
 nx, ny = shape; w,h=maxsize
 p=Image.new('RGB',(nx*(w+15),ny*(h+28)),'white'); d=ImageDraw.Draw(p)
 for i,n in enumerate(names):
  a=Image.open(BASE/'inputs'/n).convert('RGB')
  a.thumbnail((w,h));x=(i%nx)*(w+15);y=(i//nx)*(h+28)
  p.paste(a,(x,y+23));d.text((x+3,y+4),n,fill='black')
 p.save(D/out)
plate('period-quarters.jpg',[f'wellcome-{i:02d}.jpg' for i in [6,7,8,9,16,17,18,19]],(4,2),(340,540))
plate('guide-model-states.jpg',[f'carey{i}.jpg' for i in [2,4,5,6,7]],(5,1),(205,380))
plate('native-exposures.jpg',['native-q9-67r.jpg','native-q9-68v.jpg','native-q14-85r1.jpg','native-q14-86v3-86v5.jpg'],(2,2),(550,420))
