"""Anonymous shape-only second look after discovering an author/EVA disagreement.
Coordinates from Ryan Allen, glyph map (CC BY 4.0, https://ryanallen.com/voynich/)
letters.tsv: centroids rounded; mark at f78v.7.w1 manually because it is not in map.
Source image: Beinecke MS 408, Yale University Library, 1006215.
"""
import hashlib,sys,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
data=[('1.7',2153,360,'o'),('5.1',1052,658,'o'),('5.8',2100,599,'a'),('6.3',1285,705,'o'),
('7.1',1080,780,'o/a'),('7.7',2267,704,'a'),('8.6',2062,776,'a'),('12.1',1129,1054,'o'),
('15.4',1708,1231,'o'),('18.8',2515,1392,'o'),('19.3',1479,1462,'a'),('20.5',2235,2267,'a')]
random.Random(11180632).shuffle(data)
if __name__=='__main__':
 p=Path(sys.argv[1]);assert hashlib.sha256(p.read_bytes()).hexdigest()=='9c574f3a564cc55252633174784745a075689be93a9c7249f381f71434f282e0'
 im=Image.open(p);out=Image.new('RGB',(3*252,4*210),'#fafafa')
 d=ImageDraw.Draw(out)
 for j,(word,x,y,sign) in enumerate(data):
    u,v=(j%3)*252,(j//3)*210
    tile=im.crop((x-29,y-22,x+29,y+22)).resize((232,176),Image.Resampling.NEAREST)
    out.paste(tile,(u+10,v+18));d.text((u+10,v+1),str(j+1).zfill(2),fill='#282828')
    for a in [v+9,v+194]:d.line((u+126,a,u+126,a+8),fill='#b83022',width=2)
    print(j+1,word,x,y,sign)
 out.save(sys.argv[2])
 print(hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest())
