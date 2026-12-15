"""Anonymous panel of literal unmasked photographs; after the text test."""
from PIL import Image, ImageDraw,ImageFont
from pathlib import Path
from hashlib import sha256
import json,random,os
path=Path(os.environ.get('PAGE','/tmp/vm-units/raw/f77v.jpg'))
assert sha256(path.read_bytes()).hexdigest()=='e2e2f629753bfe6a9c111d8157ac63cfc4524966cbf367ddaaffece07cffdab2'
p=Image.open(path)
# Derived from Ryan Allen map, then expanded to include contours. First token manually boxed.
coords=[
 [945,2277,1061,2366],[1066,2297,1143,2361],[1145,2277,1294,2366],
 [1314,2275,1529,2371],[1529,2294,1759,2363],[1765,2266,1998,2371],
 [2015,2268,2142,2330],[2159,2256,2307,2317],[2319,2250,2466,2322],
 [1110,2337,1269,2421],[1283,2333,1505,2425],[1757,2333,1954,2421]]
tokens='shey ol sheey qokedy lchedy qokaiin dal daiin chedy shedy qokaiin qotedy'.split()
labels=['30.'+str(i+1)for i in range(9)]+['31.2','31.3','31.5']
ix=list(range(12));random.Random(int(sha256(b'Vlegels-IVTFF-image-only-v1').hexdigest(),16)).shuffle(ix)
w,h=512,240
panel=Image.new('RGB',(3*w,4*h),'#fafafa')
draw=ImageDraw.Draw(panel);font=ImageFont.load_default(size=16)
meta=[]
for ind,j in enumerate(ix):
 b=coords[j];x=ind%3*w;y=ind//3*h
 draw.text((x+8,y+4),f'{ind+1:02}',font=font,fill='black')
 im=p.crop(b); im=im.resize((im.width*2,im.height*2),Image.Resampling.LANCZOS)
 panel.paste(im,(x+(w-im.width)//2,y+22+(h-22-im.height)//2))
 meta.append({'n':ind+1,'loc':labels[j],'expected':tokens[j],'box':b})
panel.save('tokens.png')
Path('panel.json').write_text(json.dumps(meta,indent=2)+'\n')

