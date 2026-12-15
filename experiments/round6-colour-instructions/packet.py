"""A fixed anonymous reader packet. No tracing, generated marks or external labels. Never distribute crops with this repository."""
from acquire import D,path,sha,Image,Path,json
from PIL import ImageFilter,ImageDraw,ImageFont
import numpy as np,hashlib,random,os
T=Path(os.environ.get('MS_READ','/tmp/vm/read-6t'))
T.mkdir(parents=True,exist_ok=True)
loc=json.load(open('boxes.json'))
src=json.load(open('sources.json'))
perm=list(range(len(loc)))
random.Random(864007).shuffle(perm)
font=ImageFont.load_default(size=18)
assert len(loc)==29
def prep():
 manifest={}
 cache={}
 for t in range(3):
  base=Image.new('L',(1080,1000),245)
  drawer=ImageDraw.Draw(base)
  for i in range(10):
   a=10*t+i
   if a>=len(loc):break
   row=loc[perm[a]]
   shape,f,x,y,w,h,note=row
   x-=w//2;y-=h//2
   if f not in cache:
    assert sha(path(f))==src[f+'.jpg']['sha']
    cache[f]=Image.open(path(f)).convert('L')
   im=cache[f].crop((x,y,x+w,y+h))
   smooth=np.asarray(im.filter(ImageFilter.GaussianBlur(.8)),float)
   ref=np.asarray(im.filter(ImageFilter.GaussianBlur(9)),float)
   cont=Image.fromarray(np.clip(166+3.8*(smooth-ref),0,255).astype(np.uint8))
   scale=min(239/w,188/h,2.1)
   pw,ph=round(scale*w),round(scale*h)
   x0=540*(i%2);y0=200*(i//2)
   drawer.rectangle((x0+1,y0+1,x0+538,y0+198),outline=210)
   slot=f'{a+1:02}'
   drawer.text((x0+4,y0+6),slot,fill=32,font=font)
   for k,u in enumerate((im,cont)):
    base.paste(u.resize((pw,ph),Image.Resampling.LANCZOS),(x0+32+250*k+(250-pw)//2,y0+(200-ph)//2))
   manifest[slot]={'line':perm[a]+1,'folio':f,'name':shape,'location':note,'roi':[x,y,w,h],'url':src[f+'.jpg']['url'].replace('/full/full/',f'/{x},{y},{w},{h}/full/')}
  out=T/f's{t+1}.png'
  base.save(out)
  print(out,sha(out))
  manifest[out.name]=dict(sha=sha(out),pixels=hashlib.sha256(base.tobytes()).hexdigest())
 s=json.dumps(manifest,indent=1,sort_keys=True)+'\n'
 p=Path('key.json')
 if p.exists():assert p.read_text()==s
 else:p.write_text(s)
if __name__=='__main__':prep()
