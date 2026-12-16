from pathlib import Path
from PIL import Image, ImageDraw
import sys
P=Path(sys.argv[1]) if len(sys.argv)>1 else Path('inputs/legacy')
D={'f13r':(3987,5717),'f11v':(4259,5765),'f75r':(4313,5693),'f73v':(4509,5585)}
F=Image.new('RGB',(1200,790),'#ddd')
d=ImageDraw.Draw(F)
for k,(f,(w,h)) in enumerate(D.items()):
 for i,z in enumerate([2,3]):
  W,H=((w+(1<<(5-z))-1)>>(5-z),(h+(1<<(5-z))-1)>>(5-z))
  im=Image.new('RGB',(W,H),'#bbbbbb')
  running=[]
  for t in sorted(P.glob(f'{f}-{z}-*-*.webp')):
   y,x=map(int,t.stem.split('-')[-2:])
   tile=Image.open(t).convert('RGB')
   im.paste(tile,(x*256,y*256));running.append((y,x))
  if f.endswith('r'):roi=im.crop((0,0,200,im.height))
  else:roi=im.crop((max(0,im.width-260),0,im.width,im.height))
  if z==3:roi=roi.resize((roi.width,roi.height//2))
  x=k*300+5
  if z==2: F.paste(roi.resize((roi.width//2,roi.height)),(x,52))
  else: F.paste(roi.resize((roi.width//2,roi.height)),(x+140,52))
  d.text((x+140*i,10),f'{f} z{z}',fill='#000')
  print(f,z,im.size,running)
F.save('plates/legacy-visual.png')
