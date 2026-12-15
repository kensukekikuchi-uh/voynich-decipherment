"""Exploratory: compare the specific n-o gap and neighboring o-d against the apparent major gaps.
Run with Pillow 13.0.0, after fetch.py --visual. No judgement of language."""
from itertools import groupby
from pathlib import Path
from PIL import Image,ImageFilter
import json,os
p=Path(os.environ['VOY_MARG_DATA'])/'m39_89top.jpg'
im=Image.open(p).crop((895,800,1865,892)).getchannel('G').filter(ImageFilter.GaussianBlur(1.2))
def measure(x0,x1,y0,y1,t):
 def light(x):return sum(im.getpixel((x,y))<t for y in range(y0,y1))<2
 runs=[list(group) for value,group in groupby(range(x0,x1),key=light) if value]
 a=max(runs,key=len,default=[])
 return dict(span=[a[0],a[-1]+1] if a else [],width=len(a))
windows=[[122,186],[306,370],[518,582],[699,753],[744,778],[817,881]]
print(json.dumps({'x_windows':windows,'bands':[{ 'ys':[a,b], 'threshold':t, 'measure':[measure(c,d,a,b,t) for c,d in windows]} for a,b in [(28,75),(33,71),(30,80)] for t in (130,140,150)]},indent=1))
