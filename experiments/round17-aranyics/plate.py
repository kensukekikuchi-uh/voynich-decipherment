"""Diagnostic glyph crop only, not visual matching to any meaning. Image numbers are class-agnostic."""
from pathlib import Path
import sys,json
from PIL import Image,ImageDraw,ImageFont
from fetch import run
# Position hints from Ryan Allen glyph-map (CC BY 4.0; see README);
# individually centered on the Yale images, notably f104r.34.w10 which has a
# 1-pixel 'x' mask at 2514,2397. Control signs from the same lines.
locs=[
 ("f55r",918,963,"r"),
 ("f104r",2432,2382,"x"),
 ("f55r",1202,985,"x"),
 ("f105v",616,2025,"a"),
 ("f55r",1103,964,"s"),
 ("f105v",686,2031,"x"),
 ("f104r",2396,2391,"l"),
 ("f55r",837,972,"x"),
 ("f105v",765,2027,"r")]
def plate(D,target):
    run(D)
    out=Image.new("RGB",(1170,840),"white")
    draw=ImageDraw.Draw(out)
    font=ImageFont.truetype("DejaVuSans.ttf",19)
    for i,(f,x,y,_) in enumerate(locs):
        left=390*(i%3)+15;top=280*(i//3)+20
        draw.text((left,top-20),str(i+1).zfill(2),font=font,fill="#000000")
        with Image.open(D/(f+".jpg")) as im:
            crop=im.crop((x-60,y-40,x+60,y+40))
            out.paste(crop.resize((360,240),Image.Resampling.LANCZOS),(left,top))
        for a,b in [(top-14,top-2),(top+241,top+253)]:
            draw.line((left+180,a,left+180,b),fill="#d12010",width=4)
    out.save(target)
if __name__=="__main__":
    plate(Path(sys.argv[1]),sys.argv[2])
