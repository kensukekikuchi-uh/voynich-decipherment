from extend import *
import random
I=Path(os.environ.get('DAY_IMAGES','/tmp/zodlayers/frozen-inputs.uhwyKHwV/inputs'))
gdir=Path(os.environ.get('DAY_META','../round4-zodiac-layers'))
geo=json.loads((gdir/'geometry.json').read_text())['data']
src=json.loads((gdir/'sources.json').read_text())
v={c:get_records(p)[0]for c,p in sources.items()}
items=[]
for (p,i),w in sorted(v['ZL'].items()):
 if not (re.fullmatch('o[a-z]{3}',w) and all(d[p,i]==w for d in v.values())):continue
 pg=panels[p];scan=geo[pg]['scan']; q=json.loads((I/(pg+'.json')).read_text())
 idx,u=next((ii,u)for ii,u in enumerate(q['words'])if u[0]==f'{pg}.{i}.w1')
 glyphB=[z[2]for z in q['glyphs']if z[0]==idx]
 items.append((scan,pg,i,w,u[2],glyphB))
from PIL import Image, ImageDraw, ImageFont, __version__ as pil
assert len(items)==13
def half(a):return (a[0]+a[2])/2,(a[1]+a[3])/2
def generate():
 task=Path(os.environ.get('DAY_PLATE','/tmp/vm-units/kq13'))
 task.mkdir(exist_ok=True,parents=True)
 selected={path:src[path]for (scan,pg,*_)in items for path in [f'{scan}.jpg',pg+'.json']}
 for key,record in selected.items(): assert sha(I/key)==record['sha256']
 random.Random(326913).shuffle(items)
 tile=Image.new('RGB',(3*340,5*252),'white')
 fontsrc=Path(os.environ.get('DAY_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
 font=ImageFont.truetype(str(fontsrc),17)
 meta={};scans={}
 for j,(scan,pg,i,w,b,gb)in enumerate(items):
  if scan not in scans:scans[scan]=Image.open(I/f'{scan}.jpg')
  x,y=map(round,half(b));x0,y0=half(gb[0]);x2,y2=half(gb[2]);a=math.degrees(math.atan2(y2-y0,x2-x0))
  sq=scans[scan].crop((x-120,y-120,x+120,y+120)).convert('RGB').rotate(a,resample=Image.Resampling.BICUBIC)
  detail=sq.crop((36,58,204,182)).resize((336,248),Image.Resampling.BICUBIC)
  tag=f'{j+1:02d}'
  left=2+(j%3)*340;top=2+(j//3)*252
  tile.paste(detail,(left,top))
  pen=ImageDraw.Draw(tile);pen.rectangle((left,top,left+27,top+23),fill='white')
  pen.text((left+2,top+1),tag,fill='black',font=font)
  info=selected[f'{scan}.jpg'];url=info['url'].replace('full/full/',f'{x-100},{y-85},200,170/full/')
  meta[tag]={'locus':f'{pg}.{i}','spelling':w,'bbox':b,'angle':a,'url':url,'scan':scan}
 out=task/'plate.png';tile.save(out)
 print(out,sha(out))
 return dict(keys=meta,sources=selected,plate_hash=sha(out),PIL=pil,fontHash=sha(fontsrc))
if __name__=='__main__':write('image_key.json',generate())
