"""Generate a numeric *inspection sheet* (analysis only) from key scans, never alter input pixels."""
from PIL import Image,ImageDraw,ImageFont
import hashlib,math
from pathlib import Path
D=Path(__file__).resolve().parent
def read(n,h):
 p=D/n
 assert hashlib.sha256(p.read_bytes()).hexdigest()==h
 return Image.open(p).convert('RGB')
source=read('1411_ducaleMicheleSteno.jpeg','20828c7cdc5bba639003d18dbfeba7b3e4a034d23ceb46da8d812d0f3d6fba71')
key=read('ducaleSteno1411.jpeg','d678c4f6dcf1255dfc15ba751fc07c352fbf08479fda441547c973d01af2816f')
k=key.crop((43,460,685,554)).resize((1926,282))
symbols={}
for a,x,n in zip('abcdegilmnopqrstu',[43,112,176,245,314,450,593,660,728,798,865,940,1008,1078,1146,1215,1285],[3,1,1,1,3,1,3,1,1,1,2,1,1,1,2,1,3]):
 for i in range(n):
  lo,hi=[(83,151),(151,214),(214,261)][i]
  if n==1:hi=162
  if a=='o':lo,hi=[(83,146),(149,214)][i]
  if a=='s' and i==1:lo=154
  symbols[(a,i)]=(x-30,lo,x+30,hi)
for r,q in enumerate([[1425,1475,1521,1576],[1430,1490,1538,1581],[1430,1490,1541,1589]]):
 for i,x in enumerate(q):
  l=1397 if i==0 else (q[i-1]+x)//2
  h=1625 if i==3 else (q[i+1]+x)//2
  y0,y1=[(81,136),(141,199),(204,260)][r]
  symbols[('',4*r+i)]=(l,y0,h,y1)
for a,(y0,y1)in zip(('papa','et','con','quo'),[(14,70),(78,132),(142,194),(204,256)]):
 symbols[a,0]=(1642,y0,1703,y1)
assert len(symbols)==43, len(symbols)
order=sorted(symbols,key=lambda z:hashlib.sha256(('venice-id-1-%s-%02d'%z).encode()).digest())
def face(n):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
chart=Image.new('RGB',(1100,640),'#f7f7f7')
c=ImageDraw.Draw(chart)
for i,s in enumerate(order):
 x=(i%8)*137;y=(i//8)*106
 left,top,right,bottom=symbols[s]
 q=k.crop((left,top,right,bottom));q.thumbnail((80,96));chart.paste(q,(x+45+(86-q.width)//2,y+4+(96-q.height)//2))
 c.text((x+4,y+38),'%02d'%(i+1),fill='#132392',font=face(26))
 c.rectangle((x,y,x+136,y+105),outline='#ccb')
chart.save(D/'ID.png')
for j,(lo,hi)in enumerate([(260,765),(691,1153),(1078,1550)]):
 # Image x,y shown with coordinate rulers outside the region only. Three bands overlap.
 a,b=873,924
 q=source.crop((lo,a,hi,b));q=q.resize((q.width*3,q.height*3))
 f=Image.new('RGB',(q.width,q.height+64),'white')
 f.paste(q,(0,32));c=ImageDraw.Draw(f)
 for xv in range(math.ceil((lo+5)/20)*20,hi,20):
  x=(xv-lo)*3
  for y in [0,32+q.height]:
   c.line((x,y,x,y+32), fill='#2b42ed')
   c.text((x+2,y+3),str(xv),fill='#152976',font=face(16))
 f.save(D/f'R{j+1}.png')
if __name__=='__main__':
 print(dict(enumerate(order,1)))
