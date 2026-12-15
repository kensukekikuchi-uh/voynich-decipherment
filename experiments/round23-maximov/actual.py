from lexicon import *
from PIL import Image,ImageDraw
import random
def plate():
 plate={r['plate']:Image.open(source(k,'images.json')).convert('RGB')for k,r in read('images.json').items() if r['plate']in ('f73r','f26v','f100r','f102v-part','f75r')}
 data=[['f73r',[944,1373,1061,1497],-42,'f73r.32','1/2'],['f73r',[516,1381,618,1556],-59,'f73r.20','1'],['f26v',[844,1020,1079,1105],0,'f26v.8-w2','2'],['f100r',[638,2003,837,2140],0,'f100r.16','2'],['f102v-part',[1664,1250,1912,1378],0,'f102v2.19','2']]
 for j,(a,b)in enumerate([(401,657),(670,899),(912,1128),(1151,1364),(1376,1597)]):
  data.append(['f75r',[a,2656,b,2766],0,'f75r.38-w'+str(j+1),'22112'[j]])
 random.Random(931342).shuffle(data)
 out=Image.new('RGB',(1080,560),'#f3f1ef');d=ImageDraw.Draw(out)
 for i,(f,b,rot,loc,_)in enumerate(data):
  s=plate[f].crop(b)
  if rot:
   s=s.rotate(rot,resample=Image.Resampling.BICUBIC,expand=True,fillcolor=(255,255,255))
   if f=='f73r'and loc.endswith('.32'):s=s.crop((28,43,143,128))
   else:s=s.crop((35,72,155,157))
  scale=min(205/s.width,220/s.height)
  s=s.resize((round(s.width*scale),round(s.height*scale)),Image.Resampling.LANCZOS)
  x,y=(i%5)*216,(i//5)*280
  out.paste(s,(x+108-s.width//2,y+153-s.height//2))
  d.text((x+90,y+9),f'{i+1:02}',fill='black',font_size=17)
 return out,data
if __name__=='__main__':
 lock()
 im,data=plate();im.save(D/'m23marks.png');print(sha((D/'m23marks.png').read_bytes()))
 save('marks.json',data)
