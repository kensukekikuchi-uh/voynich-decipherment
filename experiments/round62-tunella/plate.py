from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
import random,hashlib,os
inp=Path(os.environ.get('VOY_MARG_DATA','.'))
a=Image.open(inp/'1006235.jpg')
b=Image.open(inp/'1006176.jpg')
cases=[["a",1090,1222,"@176;k","89.5#1"],["a",1340,1195,"f","89.5#2"],["b",1088,542,"k","52.2#5"],["a",1624,1245,"f","89.5#4"],["a",1846,1243,"p","89.5#5"],["a",2221,1231,"p","89.5#7"],["a",1364,1804,"f","89.13#2"],["a",2248,1807,"p","89.13#6-cph"],["a",1145,1377,"k","89.7#1"],["b",468,466,"k","52.1#1-k"],["b",720,452,"p","52.1#2-cph"],["b",1274,429,"f","52.1-qofy"],["b",1525,437,"p","52.1-ypchy"],["b",896,438,"t","52.1-ytair"],["b",992,545,"k","52.2#4"],["b",1320,539,"t","52.2#6"],["b",421,550,"t","52.2#1"],["b",955,615,"k","52.3#3"]]
random.Random(6217).shuffle(cases)
cells=Image.new('RGB',(900,1560),'white')
d=ImageDraw.Draw(cells)
for i,(panel,x,y,v,q) in enumerate(cases):
    u,w=i%3*300,i//3*260
    src={'a':a,'b':b}[panel]
    zoom=src.crop((x-78,y-88,x+78,y+62)).resize((260,250))
    cells.paste(zoom,(u+25,w+5))
    for edge in (0,249):d.line([(155+u,w+edge+1),(155+u,w+edge+10)],fill='red',width=3)
    d.text((2+u,74+w),f'{i+1:02d}',fill='black',font_size=16)
    print(i+1,panel,x,y,v,q)
import io
buf=io.BytesIO()
cells.save(buf,format='PNG')
print(hashlib.sha256(buf.getvalue()).hexdigest())
# Only write to a caller-specified local inspection file.
if len(sys.argv)==2: Path(sys.argv[1]).write_bytes(buf.getvalue())

