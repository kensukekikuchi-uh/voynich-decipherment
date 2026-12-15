from pathlib import Path
from hashlib import sha256
import json,sys,os,zipfile
from collections import defaultdict
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round9-bax-anchor'))
import measure as m,photos as v
def hash0(text):return sha256(('bax2-v1|'+text).encode()).hexdigest()
def save(data,name):
 j=json.dumps(data,sort_keys=True,ensure_ascii=False,indent=1)+'\n';p=D/name
 if '--make'in sys.argv:p.write_text(j)
 else:assert p.read_text()==j
def select():
 reg=json.loads((D.parent/'round11-italian-key'/'images.json').read_text());valid={p for p,r in reg.items()if 'full/full' in r['url']}&m.herbs()-{'f3v','f29v'}
 zz={e:dict(t for pg,ts in m.read(e).items()for t in ts)for e in m.ED[:3]}
 want=[('f3v.1.w1',3),('f3v.1.w6',4),('f29v.1.w1',3)];pool=defaultdict(list)
 with zipfile.ZipFile(v.u.glyph())as z:
  for t in v.u.prepare.table(z,'words'):
   if t['image']not in valid:continue
   a=t['reading'].split();s=''.join(a)
   if len(a)<4 or a[-4]not in ('a','o') or a[-3:]!=['i','i','n']:continue
   if all(zz[e].get(t['locus'],()).count(s)==1 for e in m.ED[:3]):pool[t['image'],a[-4]].append((t['word_id'],len(a)-3))
  pgs=sorted((pg for pg in valid if pool[pg,'a']and pool[pg,'o']),key=hash0)
  samples=[min(pool[pg,ch],key=lambda k:hash0(k[0]))for ch in ('o','a')for pg in pgs[:3]]
  group=sorted([min(pool[pg,ch],key=lambda k:hash0(k[0]))for ch in ('o','a')for pg in pgs[3:]]+want,key=lambda k:hash0('mix'+k[0]))
  keys=set(samples+group);results={}
  for r in v.u.prepare.table(z,'letters'):
   key=r['word_id'],int(r['letter'])
   if key not in keys:continue
   box=[int(r[t])for t in ['x0','y0','x1','y1']]
   results[key]=dict(word=key[0],letter=key[1],box=box,target=key in want,photo=r['image'],group='A'if r['eva']=='o'else'B')
  assert len(keys)==len(group)+6 and all(k in results for k in keys)
 out={'demo':[results[k]for k in samples],'test':[results[k]for k in group]}
 assert all(d['group']=='A'for d in out['demo'][:3])
 crops={}
 for r in results.values():
  pg=r['photo'];tp=reg[pg].copy()
  if pg=='f3v':tp=json.loads((D.parent/'round9-bax-anchor'/'selected.json').read_text())['line']['f3v']
  p=v.C/'bax-f3v-first.jpg'if pg=='f3v'else D.parent.parent/'voy_marginal'/'m11imgs'/(pg+'.jpg')
  if not p.exists()or v.sha(p)!=tp['sha256']:
   p=v.u.resolve(pg,tp['sha256'])or v.u.get(v.C/('bax-o-'+pg+'.jpg'),tp['url'],tp['sha256'])
  assert v.sha(p)==tp['sha256']
  crops[pg]=p
 out['photos']={k:dict(url=reg[k]['url'],sha256=reg[k]['sha256'])for k in crops if k!='f3v'}
 out['photos']['f3v']=json.loads((D.parent/'round9-bax-anchor'/'selected.json').read_text())['line']['f3v']
 return out,crops
def render(out,paths):
 folder=v.C/'blindpair9';folder.mkdir(exist_ok=True)
 for kind,cols in [('demo',3),('test',5)]:
  rows=out[kind];n=len(rows);z=3;cw=68*z+9;ch=56*z+39;bg='#393736'
  image=Image.new('RGB',(cw*cols,ch*((n+cols-1)//cols)),bg);d=ImageDraw.Draw(image)
  for i,r in enumerate(rows):
   pg=r['photo'];x0,y0,x1,y1=r['box'];x=(x0+x1)//2;y=(y0+y1)//2-(313 if pg=='f3v'else 0)
   with Image.open(paths[pg])as src:p=src.crop((x-34,y-28,x+34,y+28)).resize((68*z,56*z),Image.Resampling.NEAREST)
   a=(i%cols)*cw+4;b=i//cols*ch+29
   image.paste(p,(a,b));d.text((a+1,b-27),r['group']+str(i%3+1) if kind=='demo'else '%02d'%(i+1),fill='white',font=ImageFont.load_default(size=18))
   xc=a+34*z+1
   d.line((xc,b-19,xc,b-1),fill='#ff5551',width=3);d.line((xc,b+168,xc,b+175),fill='#ff5551',width=3)
  image.save(folder/(kind+'.png'))
  print(kind,n,v.sha(folder/(kind+'.png')))
if __name__=='__main__':
 o,paths=select();save(o,'key.json')
 if '--preview'in sys.argv:render(o,paths)
