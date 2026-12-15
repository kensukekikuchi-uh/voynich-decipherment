from pathlib import Path
from PIL import Image,ImageDraw
import json,sys,math
from audit import D,points
P=Path(__file__).resolve().parent
rr=json.loads((P/'ranked.json').read_text())
dest=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/zodlayers/plates')
dest.mkdir(parents=True,exist_ok=True)
for i,(f,a) in enumerate(D.items()):
 x,y=a['center']; points_here=points(a)
 raw=rr[f]['raw']; center=a['center']
 allbox=[b for pos,wlist in raw.items() for w in wlist[:3] for b in [w['box']] if b]
 distance=max(250,max([max(abs(b[0]-x),abs(b[2]-x),abs(b[1]-y),abs(b[3]-y)) for b in allbox]))+45
 distance=max(distance,int(a['rim']*1.2))
 distance=min(distance,1350)
 Bt=(x-distance,y-distance,x+distance,y+distance)
 im=Image.open(P/'inputs'/f"{a['scan']}.jpg").crop(Bt).resize((600,600))
 g=ImageDraw.Draw(im);p=lambda x,y:((x-Bt[0])*600/(2*distance),(y-Bt[1])*600/(2*distance))
 h=a['rim'];g.ellipse((*p(x-h,y-h),*p(x+h,y+h)),outline='#6c9cae',width=1)
 l,t,r,b=a['month_box'];g.rectangle((*p(l,t),*p(r,b)),outline='#bd2750',width=1)
 for k,(pos,(xx,yy)) in enumerate(points_here.items()):
  cc=['#bb2929','#46802c','#137bb0','#a452bd'][k]
  X,Y=p(xx,yy);g.line((X-4,Y,X+4,Y),fill=cc);g.line((X,Y-4,X,Y+4),fill=cc)
  for j,e in enumerate(raw[pos][:3]):
   box=e['nearest_box'];line=e['id'].split('.')[-2:]
   if not box:continue
   l,t,r,b=box
   g.rectangle((*p(l,t),*p(r,b)),outline=cc,width=2 if j==0 else 1)
   X,Y=p(l,b);g.text((X+5*k,Y+6*j),('AMRL'[k])+'.'.join(line),fill=cc,stroke_width=1,stroke_fill='white')
 im.save(dest/f'{f}.jpg',quality=92)
