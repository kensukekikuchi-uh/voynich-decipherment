"""Generate a four-glyph region-only contact sheet for independent visual check."""
from pathlib import Path
from PIL import Image, ImageDraw
from hashlib import sha256
import sys

def main():
    pic=Path(sys.argv[1]); out=Path(sys.argv[2])
    assert sha256(pic.read_bytes()).hexdigest()=='32afa9bda4154db2e3236081b0d7603dfc34bf11b1844a5084881b764dafe4f8'
    boxes=[(1881,668,1934,740),(1910,983,1963,1055),(1748,995,1801,1067),(1886,598,1939,670)]
    im=Image.open(pic).convert('RGB'); q=Image.new('RGB',(640,241),'white')
    d=ImageDraw.Draw(q)
    for i,b in enumerate(boxes):
        x=i*160
        q.paste(im.crop(b).resize((159,216),Image.Resampling.LANCZOS),(x,25))
        d.text((x+7,4),str(i+1),fill='black')
    with out.open('xb') as f: q.save(f,format='PNG')
    print(sha256(out.read_bytes()).hexdigest())

if __name__=='__main__':main()
