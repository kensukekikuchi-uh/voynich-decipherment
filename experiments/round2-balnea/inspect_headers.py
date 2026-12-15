"""Blinded order for direct ID/check of poem incipits. Keep local in cache."""
from fetch import *
import random
from PIL import ImageDraw,ImageFont
r=json.loads(Path('sources_poems.json').read_text())
random.Random('UV:poem:title:20528').shuffle(r)
D.joinpath('poem_anon.json').write_text(json.dumps({i+1:v['file'] for i,v in enumerate(r)},indent=2))
for start in range(0,len(r),10):
 canvas=Image.new('RGB',(1120,5*226),'white');draw=ImageDraw.Draw(canvas)
 for i,row in enumerate(r[start:start+10]):
  img=Image.open(D/row['file']).convert('RGB')
  crop=img.crop((int(img.width*.31),int(img.height*.136),int(img.width*.965),int(img.height*.337)))
  crop.thumbnail((511,222))
  x,y=(i%2)*560,(i//2)*226
  draw.text((x+2,y+7),str(i+start+1),fill='black',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',21))
  canvas.paste(crop,(x+40,y))
 canvas.save(D/('open_%02d.jpg'%start),quality=95)

