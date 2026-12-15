"""Preselected MS408 faces, anchored in Yale IIIF. Raw photographs stay in cache."""
from plates import *
import zipfile
sys.path.insert(0,str(D.parent/'round6-adjacent-ink'))
import fetch as u
focus=['f3v','f10v','f23r','f10r','f11r','f22v','f23v']
def preview(d):
 m=Image.new('RGB',(1280,930),'white');draw=ImageDraw.Draw(m)
 for j,pg in enumerate(focus):
  im=Image.open(d[pg][0]);im.thumbnail((317,436));x=(j%3*365+60)if j<3 else ((j-3)%4*320);y=0 if j<3 else 465
  m.paste(im,(x+1,y+25));draw.text((x+12,y+5),pg,fill='black')
 m.save(C/'bax-yale-panels.png')
