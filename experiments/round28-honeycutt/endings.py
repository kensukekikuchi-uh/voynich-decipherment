"""Rescore the two final signs without exposing whole words or regularized transcripts.
Input dir: verified Yale full frames named f58r.jpg f73r.jpg f84r.jpg f88r.jpg f99v.jpg f103v.jpg."""
from pathlib import Path
import sys,random
from PIL import Image,ImageDraw,ImageFont
A=Path(sys.argv[1]);V={}
for f in ('58r','73r','84r','88r','99v','103v'): V[f]=Image.open(A/f'f{f}.jpg')
# Locus id, approx centre of the last two glyphs in original, crop dimensions, angle, declared ZL2b suffix.
# Primary .35 not the uncertain .15. 58r.6 ordinal w5 includes y after comma joined in Allen, NOT an alternative source index.
cases=[
('58r.1.w6',2008,396,70,71,0,'ly'),('58r.3.w6',1907,534,74,66,0,'ly'),
('73r.1',974,618,55,62,0,'ly'),('73r.6',954,1076,69,80,-26,'ly'),
('84r.47',222,2256,64,74,0,'ly'),('88r.6',2185,447,68,79,0,'ly'),
('99v.6',1871,172,71,78,0,'ly'),('103v.35.w9',2404,2345,80,83,0,'ly'),
('58r.1.w5',1832,400,62,55,0,'ly'),('58r.2.w9',2143,461,62,60,0,'al'),
('58r.5.w9',1837,654,77,74,0,'ry'),('58r.6.w5',1506,697,63,52,0,'al'),
('73r.15',1261,2458,74,66,180,'yy'),('103v.1.w3',1135,231,71,86,0,'ky'),
('103v.2.w4',1203,302,67,65,0,'dy'),('103v.35.w8',2191,2347,85,83,0,'dy')]
random.Random(580103).shuffle(cases)
out=Image.new('RGB',(4*260,4*226),'#f7f7f7')
dr=ImageDraw.Draw(out);font=ImageFont.truetype('DejaVuSans.ttf',17)
for i,(id,x,y,w,h,angle,ans)in enumerate(cases):
    im=V[id.split('.')[0]].crop((x-96,y-96,x+96,y+96)).rotate(angle,resample=Image.Resampling.BICUBIC)
    im=im.crop((96-w//2,96-h//2,96+w-w//2,96+h-h//2))
    size=max(h,w);im=im.resize((round(192*w/size),round(192*h/size)),resample=Image.Resampling.LANCZOS)
    l=(i%4)*260+37;t=(i//4)*226+12
    out.paste(im,(l+(192-im.width)//2,t+(192-im.height)//2))
    dr.text((l-30,t+88),f'{i+1:02}',font=font,fill='black')
    print(i+1,id,x,y,w,h,angle,ans)
out.save(sys.argv[2])
