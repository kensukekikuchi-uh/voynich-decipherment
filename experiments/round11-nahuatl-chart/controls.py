"""Collect historical plate calibration facing pages by editorial folio, not matching words."""
from fetch import *
import fitz
from PIL import Image,ImageDraw
def board():
 p=fitz.open(get('jt-gates.pdf'))
 out=Image.new('RGB',(1080,215*6),'white');dr=ImageDraw.Draw(out)
 for j,i in enumerate(list(range(7,19))+list(range(22,33))):
  src=p[35+i];m=163/src.rect.width
  r=src.get_pixmap(matrix=fitz.Matrix(m,m))
  im=Image.frombytes('RGB',(r.width,r.height),r.samples)
  x,y=(j%5)*212,(j//5)*214
  out.paste(im.crop((0,0,163,183)),(x,y+20));dr.text((x+35,y),str(i),fill='black')
 out.crop((0,0,1060,1070)).save(C/'jt-gates-orientation.jpg',quality=93)
if __name__=='__main__':board()
