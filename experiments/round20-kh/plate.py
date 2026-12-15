"""Extract a local plate of glyphs alone from already-public p.41 for blinded reading."""
from pathlib import Path
from PIL import Image, ImageDraw
import sys,fitz,hashlib,random
H='62122e39204b314da31f47564e76965323a386969428d52e40dfc9ecc2769a78'
LABELS="A Ã B TS D E G H I J K L M N O R S T U Z GS LH".split()
def order():
    return sorted(range(22),key=lambda k:hashlib.sha256(f'p41-v2-{k}'.encode()).hexdigest())
def make(root):
    assert hashlib.sha256((root/'o2.pdf').read_bytes()).hexdigest()==H
    book=fitz.open(root/'o2.pdf');p=book[40]
    W,Ht=196,182
    out=Image.new("RGB",(W*6,Ht*4),'white')
    draw=ImageDraw.Draw(out)
    for i,k in enumerate(order()):
        col,row=divmod(k,11)
        x=70 if col==0 else 303
        y=180.7+47.7*row
        clip=fitz.Rect(x,y+1.8,x+50,y+46.3)
        pix=p.get_pixmap(matrix=fitz.Matrix(3.43,3.43),clip=clip,alpha=False)
        tile=Image.frombytes("RGB",(pix.width,pix.height),pix.samples)
        u,v=i%6*W,i//6*Ht
        draw.text((u+3,v+2),str(i+1).zfill(2),fill='#551824')
        out.paste(tile,(u+14,v+18))
    path=root/'khglyphs.png'
    out.save(path);print(hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':make(Path(sys.argv[1]))
