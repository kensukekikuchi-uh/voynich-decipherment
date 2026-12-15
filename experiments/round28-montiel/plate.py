"""Blinded screen: crops only, order locked by hash before reading the visual calls."""
from packet import *
import zipfile,csv,io
from PIL import Image,ImageDraw,ImageFont
def make():
 gfile=Path(os.environ.get('GLYPH_MAP','/tmp/vm-units/glyph.zip'))
 imfile=Path(os.environ.get('F107R','/tmp/vm-units/raw/f107r.jpg'))
 raw=checked(imfile,'eb97d7b784be55eaa92781031d3ccefc3e37f9eda41314a9ed996e711a041a58');im=Image.open(io.BytesIO(raw)).convert('RGB')
 assert digest(gfile.read_bytes())=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
 zipf=zipfile.ZipFile(gfile)
 src=csv.DictReader(io.TextIOWrapper(zipf.open('glyph-map/letters.tsv')),delimiter='\t')
 D={r['word_id']:r for r in src if r['image']=='f107r'and r['letter']=='1'and r['eva']in('d','s','r')}
 target=['f107r.3.w8','f107r.22.w4','f107r.31.w1','f107r.35.w1']
 text={e:iv.sample(e)['f107r']for e in iv.files}
 def control(a):
  r=D[a];k,m=a.split('.w');n=int(m)-1
  if a in target or int(r['pixels'])<200 or int(r['y1'])-int(r['y0'])<23:return False
  parts={e:iv.terms(t[k],False)for e,t in text.items()}
  if n>=min(map(len,parts.values())):return False
  words=[q[n]for q in parts.values()]
  return all(iv.clear(x)and x[0]==r['eva']and not x.startswith('sh')for x in words)
 ctrl=sorted((a for a in D if control(a)),key=lambda p:digest(('617869|'+p).encode()))
 selected=target+sum(([p for p in ctrl if D[p]['eva']==c][:n]for c,n in [('r',3),('s',2),('d',3)]),[])
 if len(selected)<12:selected+=[p for p in ctrl if p not in selected][:12-len(selected)]
 assert len(selected)==12
 selected.sort(key=lambda p:digest(('729133|'+p).encode()))
 F=Image.new('RGB',(4*224,3*204),'white');draw=ImageDraw.Draw(F);rows=[]
 for i,id in enumerate(selected):
  r=D[id]
  x0,y0,x1,y1=[int(r[k])for k in ('x0','y0','x1','y1')]
  cx=(x1+x0)//2;cy=(y1+y0)//2;box=(cx-32,cy-37,cx+32,cy+37)
  pad=im.crop(box).resize((128,148),Image.Resampling.NEAREST)
  x=224*(i%4);y=204*(i//4)
  F.paste(pad,(x+50,y+28))
  draw.text((x+10,y+86),'%02d'%(i+1),fill=(30,30,30),font=ImageFont.load_default(size=18))
  for b in [12,180]:draw.rectangle((x+113,y+b,x+116,y+b+10),fill=(180,60,51))
  rows.append(dict(cell=i+1,word_id=id,first=r['eva'],box=box,target=id in target))
 F.save('mont.png')
 print(json.dumps(dict(crop_sha256=digest(Path('mont.png').read_bytes()),items=rows),indent=2))
if __name__=='__main__':make()
