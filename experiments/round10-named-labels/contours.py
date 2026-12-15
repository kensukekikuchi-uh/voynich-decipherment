"""Vector witness: compare printed glyph outlines independently of the decoded target strings."""
from paper import *
import numpy as np
IDS={'8':(73,3),'4':(73,4),'28':(74,3),'min':(74,4),'tl':(75,4),'14':(79,3),'7':(79,4),'2':(79,5),'11':(81,5),'5':(82,3),'4b':(79,6),'8b':(81,3),'28b':(81,4)}
def paths():
 p=obtain();assert sha(p)=='ae0c497a5f7eb6fb1fae6652c7083905ff2dc6db521b7cbeb72a1c07de7be443'
 d=fitz.open(p)
 return {key:d[pg].get_drawings()[z]for key,(pg,z)in IDS.items()}
def contours(p):
 cs=[]
 for t in p['items']:
  if len(cs)==0 or cs[-1][-1][-1]!=t[1]:cs.append([])
  cs[-1].append(t)
 return cs
def pts(c):
 return np.array([[a.x,a.y]for v in c for a in v[1:]])
def sheet():
 ds=paths();out=fitz.open();p=out.new_page(width=146,height=25*len(ds))
 for j,(key,o)in enumerate(ds.items()):
  p.insert_text((2,j*25+15),key,fontsize=6)
  s=p.new_shape()
  for t in o['items']:
   cmd=t[0]
   shift=[fitz.Point(a.x-o['rect'].x0+25,a.y-o['rect'].y0+4+j*25)for a in t[1:]]
   if cmd=='c':s.draw_bezier(*shift)
   elif cmd=='l':s.draw_line(*shift)
   else:raise ValueError(cmd)
  s.finish(width=0,color=None,fill=(0,0,0),even_odd=False,closePath=False);s.commit()
 p.get_pixmap(matrix=fitz.Matrix(5,5)).save(C/'tuc-v.png')
if __name__=='__main__':sheet()
