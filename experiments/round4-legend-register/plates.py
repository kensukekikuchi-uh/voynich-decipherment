import json,math,sys
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent
data=json.loads((P/'geometry.json').read_text())['panels']
output=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vlegend/overlay')
output.mkdir(parents=True,exist_ok=True)
for name,g in data.items():
 im=Image.open(P/'inputs'/g['image']).convert('RGB').resize((g['width'],g['height']))
 d=ImageDraw.Draw(im)
 for k,v in g['zones'].items():
  if v is None:continue
  x,y=v; h=2*g['local_h'];d.ellipse((x-h,y-h,x+h,y+h),outline='#286980',width=2)
  d.text((x+h+3,y-12),k,fill='#286980',stroke_width=1,stroke_fill='white')
 for k,(x,y) in g['terminal_only'].items():
  h=2*g['local_h'];d.ellipse((x-h,y-h,x+h,y+h),outline='#974781',width=2)
  d.text((x+h+3,y+9),k,fill='#974781',stroke_width=1,stroke_fill='white')
 for x,y,glyph,quality in g.get('reference_candidate_points',[]):
  d.rectangle((x-10,y-11,x+10,y+11),outline='#b31621' if quality=='confirmed' else '#98611c',width=2)
  d.text((x-10,y-21),glyph,fill='#b31621',stroke_width=1,stroke_fill='white')
 im.save(output/(name+'.jpg'),quality=94)
