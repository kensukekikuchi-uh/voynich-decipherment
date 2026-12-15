"""Purely local image inspection. Never download automatically, write only in VM_KT_INSPECT."""
import csv,io,zipfile,os,json,hashlib,math,itertools,functools
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import carrier as c
D=Path(__file__).resolve().parent
M=Path(os.getenv('VM_INK',str(D/'photos')))
PATH=Path(os.environ['VM_KT_INSPECT'])
PATH.mkdir(parents=True,exist_ok=True)
PAGES={'f75r','f75v','f76r','f76v','f77v','f78v','f79r','f79v','f80r','f81r','f81v','f82r','f82v','f83r','f83v','f84r'}|{f'f{n}{s}'for n in [103,104,105,106,107,108,111,112,113,114,115,116]for s in 'rv'if (n,s)!=(116,'v')}
def sheet():
 a=c.vms('ZL');candidates={}
 for label in ('B2','S3'):
  for r in a[label]:
   if r.page not in PAGES or r.context[0] not in 'lo' or r.context[1]not in 'ae':continue
   x=r.masked.replace('_','k'if r.y else't')
   pg,no,w=r.loc.split('.')
   key=f'{pg}.{no}.w{w}'
   candidates[key]=(r,x,label)
 gz=M/'glyph.zip';assert c.sha(gz.read_bytes())=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
 with zipfile.ZipFile(gz)as z:
  def table(name):return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+name+'.tsv'),encoding='utf8'),delimiter='\t')
  lookup={x['image']:x for x in table('pages')if x['image']in PAGES}
  entries={x['word_id']:x for x in table('words')if x['word_id']in candidates}
  letters={}
  for x in table('letters'):
   if x['word_id']not in entries:continue
   letters[x['word_id'],int(x['letter'])]=x
 g={};pictures=[]
 for word,(r,x,label)in sorted(candidates.items()):
  if word not in entries:continue
  d=entries[word];j=r.masked.index('_');code=x[j-1:j+1]
  if d['reading'].replace(' ','').replace('+','')!=x or d['image']!=r.page:continue
  p,q=letters.get((word,j)),letters.get((word,j+1))
  if not p or not q or p['eva']!=code[0] or q['eva']!=code[1]:continue
  if not all(y['cx']and int(y['pixels']or 0)>0 for y in (p,q)):continue
  xy=[int(round(float(t['cx'])))for t in [p,q]]
  a0,a1=min(int(y['x0'])for y in [p,q])-12,max(int(y['x1'])for y in [p,q])+13
  b0,b1=min(int(y['y0'])for y in [p,q])-12,max(int(y['y1'])for y in [p,q])+13
  z=lookup[d['image']]
  rec=dict(site=r.loc,group=label,code=code,trust=d['trust'],url=z['iiif_image'],image=z['image'],sha=z['sha256'],crop=[a0,b0,a1,b1],peaks=xy)
  use='demo'if r.page=='f103r'else label
  g.setdefault((use,code),[]).append(rec)
 select=lambda t:c.sha(('uniform-kt-v1|'+t['site']).encode('utf8'))
 blind=lambda t:c.sha(('blind-kt-1|'+t['site']).encode('utf8'))
 demo=[];obs=[]
 for k,val in sorted(g.items()):
  print(k,len(val))
  val.sort(key=select)
  if k[0]=='demo':demo+=val[:3]
  else:obs+=val[:8]
 obs.sort(key=blind)
 return demo,obs
@functools.lru_cache(maxsize=4)
def raw(tag,h):
 f=M/'raw'/(tag+'.jpg')
 assert c.sha(f.read_bytes())==h,(tag,h)
 return Image.open(f).convert('RGB')
def draw(data,n,name,demo=False):
 w,h=228,182
 paper=Image.new('RGB',(w*n,h*math.ceil(len(data)/n)),'#ffffff')
 paint=ImageDraw.Draw(paper)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
 for i,r in enumerate(data):
  x=i%n*w;y=i//n*h
  paint.rectangle((x,y,x+w-1,y+h-1),outline='#a9a9a9')
  inp=raw(r['image'],r['sha']);snip=inp.crop(tuple(r['crop']))
  f=min((w-18)/snip.width,(h-45)/snip.height)
  u=snip.resize((round(f*snip.width),round(f*snip.height)),Image.Resampling.LANCZOS)
  xx=x+(w-u.width)//2;yy=y+23+(h-23-u.height)//2
  paper.paste(u,(xx,yy));paint.text((x+5,y+1),r['code'] if demo else '%02d'%(i+1),fill='#112255',font=font)
  for code,cx in zip(['#9a1f47','#2071c3'],r['peaks']):
   dx=xx+(cx-r['crop'][0])*u.width/snip.width
   for a,b in ((yy-10,yy-1),(yy+u.height,yy+u.height+9)):
    paint.line((dx,a,dx,b),fill=code,width=3)
 paper.save(PATH/(name+'.png'))
def main():
 demos,main=sheet()
 draw(demos,4,'demo',True)
 draw(main,8,'trial')
 blob={'calibration':demos,'test':main,'original_digests':{t:c.sha((PATH/(t+'.png')).read_bytes())for t in ['demo','trial']}}
 p=PATH/'registered.json';p.write_text(json.dumps(blob,sort_keys=True,indent=1)+'\n')
 print('chart samples',len(main),'sha',c.sha(p.read_bytes()))
if __name__=='__main__':main()

