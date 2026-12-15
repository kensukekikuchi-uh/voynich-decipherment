from pathlib import Path
import os,io,hashlib,zipfile,random,sys
import fitz
from PIL import Image,ImageDraw,ImageFont
z=zipfile.ZipFile(Path(os.environ['VOY_MARG_DATA'])/'m57h.zip')
doc=fitz.open(stream=z.read(next(k for k in z.namelist() if 'HVT Notation Sheet' in k)),filetype='pdf')
cells=[]
for p in doc:
 for a,b,c,d,s,*_ in p.get_text('words'):
  if 120<a<167:
   rect=(119,(b+d)/2-12,176,(b+d)/2+12)
   im=Image.open(io.BytesIO(p.get_pixmap(matrix=fitz.Matrix(5,5),clip=rect).tobytes('png')))
   cells.append((s,im))
cells=cells[:25]
random.Random(5785).shuffle(cells)
base=Image.new('RGB',(5*195,5*119),'white');draw=ImageDraw.Draw(base)
for i,(s,im) in enumerate(cells):
 x=i%5*195; y=i//5*119
 base.paste(im.crop((62,1,220,117)),(x+35,y))
 draw.text((x+1,y+45),f'{i+1:02}',font=ImageFont.truetype('DejaVuSans.ttf',22),fill='darkblue')
base.save(sys.argv[1])
print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
print(' '.join(s for s,im in cells))
