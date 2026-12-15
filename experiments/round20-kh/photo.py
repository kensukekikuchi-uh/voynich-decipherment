"""Read-only plate generation from an authorized local copy of f78r. See credit in README."""
from PIL import Image,ImageDraw
from pathlib import Path
import hashlib,sys
boxes=[(7,3,745,743,776,766),(7,4,963,748,988,773),(7,6,1271,756,1295,778),(7,7,1474,748,1502,771),
       (7,1,406,748,431,768),(7,2,542,746,567,767),(8,2,596,810,626,833),(8,4,946,808,979,831),
       (7,1,463,746,487,776),(7,5,1157,741,1184,762),(6,4,1130,691,1159,713),(8,3,827,810,854,827)]
def indices():
    return sorted(range(12),key=lambda i:hashlib.sha256(('c-term-%s'%i).encode()).hexdigest())
def plate(root):
    path=root/'f78r.jpg'
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='0054f691ac8fddcac324fba6b385f8ad578cd0f2f9879d5498a325bab0310893'
    im=Image.open(path)
    w,h=226,172
    pic=Image.new('RGB',(4*w,3*h),'white')
    for j,i in enumerate(indices()):
        row,word,x,y,X,Y=boxes[i]
        cx,cy=(x+X)//2,(y+Y)//2
        a,b=j%4*w,j//4*h
        cut=im.crop((cx-25,cy-16,cx+25,cy+16)).resize((200,128),Image.Resampling.LANCZOS)
        pic.paste(cut,(a+12,b+24))
        d=ImageDraw.Draw(pic);d.text((a+3,b+2),str(j+1).zfill(2),fill='#411225')
        for by in (b+9,b+155):
            d.line((a+112,by,a+112,by+11),fill='#b00',width=2)
    path=root/'tile12.png';pic.save(path)
    print(indices(),hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':plate(Path(sys.argv[1]))
