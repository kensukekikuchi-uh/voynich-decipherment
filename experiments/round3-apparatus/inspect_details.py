"""Display-only local evidence, not part of the downloadable text bundle."""
from cat import C
from PIL import Image,ImageDraw
def strips(prefix,spec):
 out=Image.new('RGB',(195*len(spec),1150),'white');p=ImageDraw.Draw(out)
 for i,(f,x,y,w,h,name) in enumerate(spec):
  im=Image.open(C/('V'+str(f)+'.jpg'))
  q=im.crop((x,y,x+w,y+h))
  q.thumbnail((190,1120))
  out.paste(q,(i*195,20));p.text((i*195,2),name,fill='black')
 out.save(C/(prefix+'.jpg'),quality=94)
if __name__=='__main__':
 strips('first',[(160,66,68,200,1310,'88r'),(161,105,41,165,834,'88v'),(161,733,41,147,891,'89r1'),(161,1375,41,151,891,'89r2'),(162,73,65,249,1138,'89v2'),(163,167,45,213,938,'89v1')])
 strips('second',[(174,76,57,162,1150,'99r'),(175,112,62,172,1120,'99v'),(176,34,60,182,913,'100r'),(177,181,35,163,295,'100v'),(177,915,0,165,933,'101r left'),(177,1106,670,177,417,'101r low'),(178,87,51,162,798,'101v')])
 strips('third',[(179,741,32,185,822,'102r1'),(179,1470,76,194,830,'102r2'),(180,81,140,186,863,'102v2'),(181,140,83,201,1020,'102v1')])
