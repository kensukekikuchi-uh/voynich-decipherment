from audit import *
from PIL import Image, ImageDraw
def build():
 im=Image.open(obtain('m21_84v.jpg'))
 table=[('3',3,'t',965,562),('4',3,'k',1040,628),('2',2,'k',2028,362),('3',4,'t',1199,560),('5',1,'k',703,690),('2',4,'k',2335,359),('1',1,'t',1861,297),('4',2,'t',875,629),('5',4,'k',1278,697)]
 p=Image.new('RGB',(3*348,3*304),'#e9e5db')
 for i,(l,n,t,x,y) in enumerate(table):
  u,v=i%3*348,i//3*304
  crop=im.crop((x-53,y-45,x+53,y+45))
  p.paste(crop.resize((318,270),Image.Resampling.LANCZOS),(u+16,v+21))
  ImageDraw.Draw(p).text((u+18,v+5),str(i+1),fill=(24,24,24))
 path=D/'m21-rubric.png';p.save(path)
 print(digest(path.read_bytes()))
if __name__=='__main__':build()
