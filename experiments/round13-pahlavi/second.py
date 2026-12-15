"""Single analogue image question set, printed snippets vs 8 unreversed discs."""
from localize import *
import hashlib
d=lambda k:hashlib.sha256(('m13-b-v1|'+k).encode()).hexdigest()
leaves=sorted(['f72r2','f72v2','f71v','f72r1','f70v2','f72v3','f72r3','f73v'],key=d)
papers=sorted(['X15','X02','X08','X13'],key=d)
mapping={}
for i,k in enumerate(leaves):
 im=Image.open(O/(k+'-raw.png')).convert('RGB')
 label=chr(65+i)
 mapping[label]=k
 im.save(O/(label+'.png'))
panel=Image.new('RGB',(540,4*195),'#f1eeee')
dr=ImageDraw.Draw(panel)
for i,k in enumerate(papers):
 p=P.crop(C[k]['box'])
 label=str(i+1)
 mapping[label]=k
 panel.paste(p.resize((p.width*2,p.height*2)),(72,8+195*i))
 dr.text((10,12+195*i),label,fill='black',font=ImageFont.load_default(size=22))
panel.save(O/'figures.png')
(H/'reader2-map.json').write_text(json.dumps(mapping,indent=1)+'\n')
print(mapping)

