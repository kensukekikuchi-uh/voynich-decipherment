from corpus import *
from PIL import Image,ImageDraw
from random import Random
def form():
 lock()
 cells=[
 ('f99r.28',4,2,1168,1524,'a/o'),('f99r.35',1,2,990,1812,'a/o'),
 ('f99r.28',1,4,648,1524,'a'),('f99r.31',5,2,1296,1755,'a'),
 ('f99r.43',1,2,499,2330,'a'),('f99r.43',10,1,2087,2331,'a'),('f99r.44',8,1,1730,2392,'a'),
 ('f99r.28',1,2,597,1525,'o'),('f99r.28',5,5,1399,1539,'o'),('f99r.31',4,4,1182,1747,'o'),('f99r.42',1,2,519,2256,'o'),('f99r.43',4,2,1259,2325,'o')]
 Random(24772).shuffle(cells)
 data={f:{n:x for s,j,l,n,t,x in load(f,True)if s=='f99r'}for f in read('sources.json') if f.endswith('.txt')}
 im=Image.open(src('1006246.jpg')).convert('RGB')
 out=Image.new('RGB',(912,696),'#f4f4f4')
 d=ImageDraw.Draw(out)
 q=[]
 for i,(n,w,c,x,y,truth)in enumerate(cells):
  tx={f:dct[n][w-1] for f,dct in data.items()}
  if len(truth)==1:assert all(a[c-1]==truth for a in tx.values()),(i,tx,c,truth)
  q.append([i+1,n,w,c,x,y,truth,tx])
  crop=im.crop((x-33,y-26,x+33,y+26)).resize((198,156),Image.Resampling.LANCZOS)
  xt=228*(i%4)+15;yt=174*(i//4)+9
  out.paste(crop,(xt,yt))
  d.text((xt+1,yt),str(i+1).zfill(2),fill='#002244',font_size=19)
  for a,b in [(2,19),(139,154)]:d.line((xt+99,yt+a,xt+99,yt+b),fill='#ce0029',width=3)
 return out,q
if __name__=='__main__':
 out,q=form()
 out.save(D/'m24cells.png');print(sha((D/'m24cells.png').read_bytes()))
 save('cells.json',q)

