from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os,hashlib,json
H=Path(__file__).resolve().parent
D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))/'m16img'
letters='a a-alt b ch d e e-alt f g h i i-alt l-alt l m n o p-alt p r s t u v tl'.split()
rects={'4r':[550,22,770,87],'2v':[519,21,642,104],'3r':[436,24,709,98],'3v':[521,21,849,107],'4v':[413,23,569,100],'5v':[536,16,729,96],'6r':[472,19,768,77],'7r':[457,19,616,91],'7v':[462,19,687,97],'8v':[471,19,629,98]}
def key(x):return hashlib.sha256(('r16blind:'+x).encode()).hexdigest()
def order(xs):return sorted(xs,key=key)
def build(xs,layout,prefix,pathname):
 cols,width,height,scale=layout
 w,h=cols*width, (len(xs)+cols-1)//cols *height
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',19)
 plate=Image.new('RGB',(w,h),'white'); d=ImageDraw.Draw(plate)
 for k,z in enumerate(order(xs)):
  im=Image.open(D/((('letter-'+z) if prefix=='G' else ('folio_new'+z))+'.jpg')).convert('RGB')
  if prefix=='T':im=im.crop(rects[z])
  im=im.resize((int(im.width*scale),int(im.height*scale)),Image.Resampling.LANCZOS)
  x=k%cols*width;y=k//cols*height
  d.text((x+4,y+4),f'{prefix}{k+1:02}',fill='#126f87',font=font)
  plate.paste(im,(x+(width-im.width)//2,y+32))
 plate.save(D/pathname)
def main():
 build(letters,(5,208,220,3),'G','G.png')
 build(rects,(2,684,220,2),'T','T.png')
 for p in ['G.png','T.png']:print(p,hashlib.sha256((D/p).read_bytes()).hexdigest())
if __name__=='__main__':main()
