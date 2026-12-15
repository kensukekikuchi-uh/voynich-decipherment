"""Pin the native Yale folio and the separate 1880 printed edition of charter V.
This optional script verifies the image identities and bounds, not the philological reading."""
import os,fitz
from PIL import Image
from select_case import *
FILES=[
 ('f13r.jpg','https://collections.library.yale.edu/iiif/2/1006098/full/full/0/default.jpg','454eb5f05db936ed0cf729c3881af0ded0993bc116246c6c8fd0c2789f4e9833'),
 ('aktagrodzkieizie08galiuoft.pdf','https://archive.org/download/aktagrodzkieizie08galiuoft/aktagrodzkieizie08galiuoft.pdf','77b0391ead2c831ae5e4c7186b1b0e772586efca80356bb2375f0856bc55f30c')]
def images():
 for name,url,h in FILES:
  p=c.C/name
  if name=='f13r.jpg'and 'YALE_F13R'in os.environ:p=Path(os.environ['YALE_F13R'])
  if not p.exists()and '--fetch'in sys.argv:
   data=subprocess.check_output(['curl','-fsSL','--max-time','160','--retry','2',url]);assert c.sha(data)==h
   p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb')as f:f.write(data)
  assert c.sha(p.read_bytes())==h
  if name.endswith('pdf'):
   d=fitz.open(p);assert len(d)==372
   q=d[20];assert q.rect==fitz.Rect(0,0,606,807)
   print('1880 Lwów, printed p.7, PDF 21, document V, Polish heading and Cyrillic line 2: x=36..578 y=344..621 pts from top left. Highlight x=210..488 y=446..495.')
  else:
   im=Image.open(p);assert im.size==(2601,3723)
   print('Yale 1006098, f13r top line, groups 6–8: x=1236..1795 y=416..544, upper left origin, pixels.')
if __name__=='__main__':images()
