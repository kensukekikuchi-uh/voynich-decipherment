"""Reconstruct chart and crops for external check, without any Latin transcription."""
from pathlib import Path
import fitz,os
from PIL import Image, ImageDraw, ImageFont
d=Path(os.environ.get('VOY_MARG_DATA','cache'))
def page(fn,n,box,z):
 doc=fitz.open(d/fn)
 p=doc[n-1]
 pix=p.get_pixmap(matrix=fitz.Matrix(z,z),clip=fitz.Rect(*box))
 return Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
def chart():
 k=page('font-sample.pdf',9,(44,221,430,248),3.45)
 b=Image.new('RGB',(k.width,k.height+37),'white');b.paste(k)
 draw=ImageDraw.Draw(b)
 try:font=ImageFont.truetype("DejaVuSans.ttf",22)
 except OSError:font=None
 for j,x in enumerate([93,139,191,253,299,343,383,428,481,531,580,633,686,728,773,826,884,936,985,1044,1101,1148,1204]):
  draw.text((x-12,k.height+1),str(j+1).zfill(2),fill='#174674',font=font)
 b.save(d/'kranz-labels.png')
def panels():
 for nm,coords in [('a',(80,150,457,421)),('b',(84,429,445,692))]:
  pg=page('font-ia0.pdf',266,coords,6)
  pg.save(d/f'plate-panel-{nm}.png')
if __name__=='__main__':
 chart();panels()

