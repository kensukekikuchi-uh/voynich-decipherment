import fitz,io
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
D=fitz.open('../fir.pdf')
for ref in (751,765,761):
 f=TTFont(io.BytesIO(D.extract_font(ref)[3]));tab=f['cmap'].tables[0]
 from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
 st=CmapSubtable.newSubtable(4);st.platformID=3;st.platEncID=1;st.language=0;st.cmap=dict(tab.cmap);f['cmap'].tables=[st]
 O=io.BytesIO();f.save(O);O.seek(0);face=ImageFont.truetype(O,37)
 I=Image.new("RGB",(800,480),"white");P=ImageDraw.Draw(I)
 for g in sorted(st.cmap):
  x=(g-33)%16*50;y=(g-33)//16*80
  P.text((x+8,y),str(g),'red')
  P.text((x+5,y+13),chr(g),'black',font=face)
 I.save(f'../font{ref}.png')
