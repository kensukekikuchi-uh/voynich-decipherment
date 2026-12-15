from common import *
from PIL import Image,ImageDraw,ImageFont
# Coordinates relative to source crop. Upper half only; no word hints.
sample=[(7,2,198,82,'k'),(7,4,900,79,'t'),(8,1,93,166,'k'),(8,2,360,175,'k'),(8,3,622,182,'k'),(8,4,776,180,'t'),(8,5,989,170,'k'),(9,1,173,248,'t'),(9,2,302,257,'t'),(9,3,488,256,'k'),(10,4,895,335,'t'),(11,4,941,414,'t')]
def main():
 p=AY/'f56v.jpg'
 assert sha(p.read_bytes())=='d92ba733bf53dc49e8d81df2d1873d5f36c52f98cf67292ea43e66a844a61cc9'
 a=Image.open(p).convert('RGB')
 b=Image.new('RGB',(960,654),(225,225,225));dr=ImageDraw.Draw(b);f=ImageFont.load_default(size=20)
 rows=[]
 for i,(ln,ord,x,y,typ)in enumerate(sorted(sample,key=lambda z:sha(('Piko-f56v-r52:'+str(z[:2])).encode()))):
  x+=800;y+=2010
  xy=(x-44,y-31,x+44,y+35)
  u,v=(i%4)*240,(i//4)*218
  c=a.crop(xy).resize((220,165),Image.Resampling.BICUBIC)
  b.paste(c,(u+10,v+36));dr.text((u+13,v+6),'%02d'%(i+1),font=f,fill=(0,0,0))
  rows.append({'slot':i+1,'line':ln,'tall_ordinal':ord,'xyxy':xy,'reference':typ,'target':ln==8 and ord in (4,5)})
 q=C/'52crowns.png';b.save(q)
 out={'source':'https://collections.library.yale.edu/iiif/2/1006185/full/full/0/default.jpg','sha256':sha(p.read_bytes()),'cells':rows,'png':sha(q.read_bytes())}
 save('crowns.json',out);print(out['png'])
if __name__=='__main__':main()
