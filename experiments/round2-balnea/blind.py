"""Create order-masked inspection sheets in cache; not for publication or distribution."""
import json,random,re,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fetch import D
def build(group):
 rows=json.loads(Path('sources_'+('AP' if group=='A' else group)+'.json').read_text())
 rows.sort(key=lambda x:(int(re.findall(r'\d+',x['file'])[0]),x['file'][-5]))
 random.Random('balnea:morphology:trial01:'+group).shuffle(rows)
 keys={f'{group}{i+1:02}':x['file'] for i,x in enumerate(rows)}
 # Original-page order is intentionally not printed. The keyed index is opened only after coding.
 (D/f'blind_{group}.json').write_text(json.dumps(keys,indent=2))
 for j in range(0,len(rows),6):
  w,h=500,665
  canvas=Image.new('RGB',(w*3,h*2),'#e9e9e9')
  pen=ImageDraw.Draw(canvas)
  for q,(code,name) in enumerate(list(keys.items())[j:j+6]):
   im=Image.open(D/name).convert('RGB')
   x,y=im.size
   im=im.crop((int(x*.025),int(y*.045),int(x*.975),int(y*.961)))
   if group in ["A","V","M"]:
    ImageDraw.Draw(im).rectangle((int(im.width*.765),0,im.width,int(im.height*.065)),fill="#e9e9e9")
   im.thumbnail((w-4,h-30))
   X,Y=w*(q%3),h*(q//3)
   canvas.paste(im,(X+(w-im.width)//2,Y+28))
   pen.text((X+8,Y+2),code,fill='black',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20))
  canvas.save(D/f'{group}_sheet{j//6}.jpg',quality=92)
if __name__=='__main__':
 import sys
 for g in sys.argv[1:]:build(g)
