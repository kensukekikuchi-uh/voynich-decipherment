from PIL import Image, ImageDraw
import math, sys

im = Image.open(sys.argv[1]).convert("RGB")
q = sys.argv[2]
forward = dict(top=0,right=90,bottom=180,left=270)[q]
lo, hi, r0, r1 = forward-42, forward+42, 290, 870
cx,cy = 1234,1758
px = im.load()
out = Image.new("RGB", ((hi-lo)*6+1,r1-r0+27),(255,255,255))
target=out.load()
for i in range(out.width):
    angle=lo+i/6
    s,c=math.sin(math.radians(angle)),math.cos(math.radians(angle))
    for r in range(r0,r1):
        rawx, rawy=round(cx+r*s),round(cy-r*c)
        target[i,r-r0+26] = px[rawx,rawy]
d=ImageDraw.Draw(out)
for i in range(lo,hi+1):
    col=(i-lo)*6
    if i%5==0:
        d.line((col,17,col,24),fill="black")
        d.text((max(0,col-8), 2), str(i%360), fill="black")
out.save(f"polar-{q}.png")
