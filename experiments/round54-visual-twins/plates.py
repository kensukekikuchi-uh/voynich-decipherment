from common import *
from PIL import Image,ImageDraw,ImageFont
# Boxes are PIL xyxy in the source JPG; preserve even stray ink of neighboring lines. 
files=[D/'m19imgs/f32v.jpg',D/'1006251.jpg']
checks=['e664856322574dcfb8bcf225a9d880ce28ab6d65bf6236e47624ae05c7d3764b','30fd529fc6bf8999d5be48024ee6a1676af55e8d66dc0a4f77993fe2565e9d94']
raw=[]
for f,s in zip(files,checks):
 assert hashlib.sha256(f.read_bytes()).hexdigest()==s
 raw.append(Image.open(f))
parts=[
 (1,5700,1206,5936,1331),
 (0,715,633,865,725),
 (1,5693,1061,5914,1167),
 (1,6544,1250,6764,1340),
 (0,1307,617,1470,696),
 (1,5497,1137,5651,1229),
 (0,1070,616,1301,717),
 (0,867,625,1063,711)]
def sheet():
 out=Image.new('RGB',(1008,1120),'#ffffff')
 dr=ImageDraw.Draw(out)
 for i,(j,*xy) in enumerate(parts):
  im=raw[j].crop(xy)
  im=im.resize((im.width*2,im.height*2),Image.Resampling.LANCZOS)
  x=(i%2)*504;y=(i//2)*280
  out.paste(im,(x+(504-im.width)//2,y+25+(255-im.height)//2))
  dr.text((x+220,y+2),f'{i+1:02}',fill='#222222',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20))
 return out
if __name__=='__main__':
 import io
 buf=io.BytesIO()
 sheet().save(buf,format='PNG')
 dest=C/'54crops.png'
 if dest.exists():assert dest.read_bytes()==buf.getvalue()
 else:dest.write_bytes(buf.getvalue())
 print(dest,hashlib.sha256(dest.read_bytes()).hexdigest())
