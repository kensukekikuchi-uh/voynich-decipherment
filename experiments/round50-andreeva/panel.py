from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,os,json,random
C=Path(os.environ['VM_ASC'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(k,v):Path(k).write_text(json.dumps(v,indent=1,ensure_ascii=False,sort_keys=True)+'\n',encoding='utf8')
bounds={'L01':(33,21,71,52),'L02':(22,116,106,156),'L03':(15,173,105,212),'L04':(17,231,94,273),'L05':(16,290,73,337),
'L06':(18,371,72,401),'L07':(15,420,71,454),'L08':(12,465,62,494),'L09':(6,501,63,546),'L10':(6,599,72,632),
'L11':(6,640,64,675),'L12':(6,681,71,714),'L12b':(6,711,119,756),'L13':(5,763,103,790),
'R01':(346,10,426,41),'R01b':(356,38,408,70),'R02':(356,107,416,140),'R02b':(416,109,491,143),'R02c':(346,136,420,166),
'R03':(344,187,402,220),'R04':(335,237,412,279),'R05':(338,298,381,339),'R09':(320,504,383,553),'R09b':(382,512,438,552),
'R10':(317,592,377,630),'R11':(316,638,370,682),'R12':(302,681,363,720),'R12b':(363,683,448,721),'R13':(300,763,407,792),'R13b':(409,754,496,798)}
def main():
 p=C/'50fig2.jpg'
 assert sha(p)=='45bc5b0c47c57e95dabaf43934b21d0cbe57e744218785532028f528b1422b4c'
 im=Image.open(p).convert('RGB')
 order=list(bounds);random.Random(5045).shuffle(order)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
 panel=Image.new('RGB',(1170,1280),'#f3f3f3')
 draw=ImageDraw.Draw(panel)
 for i,k in enumerate(order):
  x=234*(i%5);y=213*(i//5)
  src=im.crop(bounds[k])
  ratio=min(227/src.width,171/src.height,4.3)
  src=src.resize((int(src.width*ratio),int(src.height*ratio)),Image.Resampling.LANCZOS)
  draw.text((x+5,y+2),f'{i+1:02}',fill='black',font=font)
  panel.paste(src,(x+(234-src.width)//2,y+28+(171-src.height)//2))
 t=C/'50anon.png';panel.save(t)
 put('panel.json',dict(order=order,bounds=bounds,hash=sha(t)))
 print(order,sha(t))
if __name__=='__main__':main()
