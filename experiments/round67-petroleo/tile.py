from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
from hashlib import sha256
import random,sys,os,json
files=('1006273.jpg','r12-43v.jpg')
data=[[0,648,319,'f114v.1 pchdol'],[1,2155,683,'f43v.6 pchdol'],[1,1475,638,'f43v.5 otedol'],[1,1444,706,'f43v.6 qoked[a:o]l'],[0,1277,344,'f114v.2 otol'],[0,1360,470,'f114v.4 qotedol'],[0,2119,372,'f114v.3 ol'],[0,1302,395,'f114v.3 otar'],[0,1558,457,'f114v.4 chedar'],[0,790,296,'f114v.1 dar'],[1,2548,720,'f43v.7 otas'],[1,2468,665,'f43v.6 dalorain']]
def generate(root,out):
    images=[Image.open(Path(root)/s) for s in files]
    plate=Image.new('RGB',(1112,930),'#F5F5F5')
    draw=ImageDraw.Draw(plate)
    rnd=random.Random(667114)
    rnd.shuffle(data)
    for i,(k,x,y,key) in enumerate(data):
        print(f'{i+1:02}',k,x,y,key)
        X,Y=278*(i%4),310*(i//4)
        tile=images[k].crop((x-33,y-32,x+33,y+32)).resize((264,256),Image.Resampling.LANCZOS)
        plate.paste(tile,(X+7,Y+24))
        draw.text((X+15,Y+1),f'{i+1:02}',fill='black',font=ImageFont.load_default(19))
        draw.line((X+139,Y+4,X+139,Y+22),fill='red',width=4)
        draw.line((X+139,Y+281,X+139,Y+301),fill='red',width=4)
    plate.save(out)
    print(sha256(Path(out).read_bytes()).hexdigest())
if __name__=='__main__':generate(os.environ.get('VOY_MARG_DATA','.'),'m67tile.png')
