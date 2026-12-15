from pathlib import Path
from PIL import Image,ImageDraw
from random import Random
import hashlib as h,os,json,sys
D=Path(os.environ['VOY_MARG_DATA'])
def run():
 target=[('A',1961,765,'f1r.4/7','k/t'),('B',1345,699,'f2v.1/4','t?')]
 controls=[('A',915,505,'f1r.1/ykal','k'),('A',1140,602,'f1r.2/kair','k'),
 ('A',1175,691,'f1r.3/ykaiin','k'),('A',2288,769,'f1r.4/okan','k'),
 ('A',1170,504,'f1r.1/ataiin','t'),('A',807,783,'f1r.4/oteey','t'),
 ('A',1025,783,'f1r.4/oteos','t'),('B',757,646,'f2v.1/kooiin','k'),
 ('B',1417,790,'f2v.2/qotcho','t'),('B',1855,792,'f2v.2/qoty','t')]
 order=target+controls;Random(2502804).shuffle(order)
 cells=Image.new('RGB',(864,828),'#fbfaf8');dr=ImageDraw.Draw(cells)
 source={key:Image.open(D/n).convert('RGB')for key,n in [('A','1006076.jpg'),('B','1006079.jpg')]}
 for i,(f,x,y,*_) in enumerate(order):
  c=source[f].crop((x-53,y-72,x+53,y+50))
  X=(i%4)*216+2;Y=i//4*276+23
  cells.paste(c.resize((212,244),Image.Resampling.LANCZOS),(X,Y))
  dr.text((X+4,Y-23),str(i+1).zfill(2),font_size=18,fill="#04325a")
  for a,b in [(-15,-1),(245,252)]:dr.line((X+106,Y+a,X+106,Y+b),fill='#c43f21',width=3)
 p=D/'m25plate.png';cells.save(p)
 m={'A':'1006076.jpg','B':'1006079.jpg','sha256':h.sha256(p.read_bytes()).hexdigest(),'order':order}
 s=json.dumps(m,indent=1)+'\n';d=Path('cells.json')
 if '--save'in sys.argv:d.write_text(s)
 else:assert s==d.read_text()
 print(m['sha256'])
if __name__=='__main__':run()

