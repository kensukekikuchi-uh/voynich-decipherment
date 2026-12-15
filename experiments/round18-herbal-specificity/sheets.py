from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from urllib.request import Request,urlopen
import re,json,hashlib,os,sys
H=Path(__file__).resolve().parent
D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
V=json.loads((H.parent/'round11-italian-key/images.json').read_text())
PAIRS={581:('32v','7l'),582:('33v','11r'),583:('34r','11l'),584:('34v','2l'),586:('35v','2r'),593:('39v','15l'),594:('40v','15r'),595:('41v','14l'),596:('42v','14r'),597:('43v','26l'),598:('44v','17r'),599:('45v','18r')}
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha((H/'PLAN.md').read_bytes())=='a9e7d14c215fc88e2ffa785574f4c8560b25ff931ddb9853f919865cc9a94b0d'
def spec():
 out={}
 for i in range(33,41):
  for side in 'rv':
   p='f'+str(i)+side
   out['m11imgs/'+p+'.jpg']={'url':V[p]['url'],'sha256':V[p]['sha256'],'domain':'vms','code':p}
 for number,(j,k) in PAIRS.items():
  for t,y in [('jac',j),('nap',k)]:
   fn=t+'_'+y+'.jpg'
   out['m18'+fn]={'url':'https://tulip.hort.purdue.edu/herbalimages/data/images/'+fn,'domain':t,'code':number}
 return out
def stable(name):return sha(('herbal-r18|'+name).encode())
def build(part):
 out=H/('records'+part+'.json')
 data=spec()
 if out.exists():data.update(json.loads(out.read_text())['images'])
 names=sorted([n for n,r in data.items() if (r['domain']=='vms')==(part=='V')],key=stable)
 T=D/('r18'+part);T.mkdir(exist_ok=True,parents=True)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
 W=436;K=560
 lines={};papers={}
 for num,n in enumerate(names):
  q=data[n];p=D/n;label=part+str(num+1).zfill(2)
  if num%4==0:
   im=Image.new('RGB',(2*W,2*K),'#eeeeee');dr=ImageDraw.Draw(im)
  if not p.exists() and '--fetch' in sys.argv:
   b=urlopen(Request(q['url'],headers={'User-Agent':'Public-source botanical image study'}),timeout=120).read()
   if 'sha256' in q:assert sha(b)==q['sha256']
   p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(b)
  b=p.read_bytes()
  if 'sha256' in q:assert sha(b)==q['sha256'],n
  q['sha256']=sha(b);q['masked']=label;lines[n]=q
  a=Image.open(p).convert('RGB');a.thumbnail((W-12,K-41),Image.Resampling.LANCZOS)
  x=num%2*W; y=(num%4)//2*K
  dr.text((x+4,y+4),label,font=font,fill='#0e5771')
  im.paste(a,(x+(W-a.width)//2,y+34+(K-38-a.height)//2))
  if num%4==3:
   pic=T/(part+str(num//4+1)+'.png')
   im.save(pic)
   papers[pic.name]=sha(pic.read_bytes())
 obj={'images':lines,'sheets':papers}
 if out.exists():assert json.loads(out.read_text())==obj
 else:out.write_text(json.dumps(obj,indent=1)+'\n')
 print(part,len(lines),papers)
if __name__=='__main__':
 for part in ('V','X'):
  if part in sys.argv or not set(sys.argv)&{'V','X'}:build(part)
