from acquire import roman
from acquire import *
from PIL import Image,ImageDraw
q=json.loads(pathlib.Path('map.json').read_text())
# Text-only unmask after fixed positions, never adjusted to a fit.
cs=[(n,v) for n,v in q.items() if isinstance(v,list)]
for k in range(0,len(cs),9):
 p=Image.new('RGB',(760,9*74),'#888')
 for j,(n,v) in enumerate(cs[k:k+9]):
  top=min(w[1] for w in v)-10
  im=Image.open(cache/('nap'+roman(int(n))+'.jpg'))
  p.paste(im.crop((0,top,im.width,top+70)),(30,j*74))
  ImageDraw.Draw(p).text((3,j*74+8),n,fill='white')
 p.save(cache/f'n-titles{k//9}.png')
