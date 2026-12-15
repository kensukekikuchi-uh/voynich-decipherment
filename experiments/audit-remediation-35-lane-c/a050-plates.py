from hashlib import sha256
import json,re,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(sys.argv[1]); output=Path(sys.argv[2]); output.mkdir(parents=True,exist_ok=True)
p=root/'voynich-decipherment/round18-herbal-specificity'; q=root/'voy_marginal'; need={581,583,586,593,594,599,'f36v','f37v','f38v'}
images={n:s for f in ['recordsV.json','recordsX.json'] for n,s in json.loads((p/f).read_text())['images'].items() if s['code'] in need}; assert len(images)==15
names=sorted(images,key=lambda x:sha256(('C-A050-fixed|2026|'+x).encode()).hexdigest())
W,H=460,475
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
anchor=['frame\toriginal\tdomain\tcode\tsha256']
for i,n in enumerate(names):
 sha=sha256((q/n).read_bytes()).hexdigest(); r=images[n]; assert sha==r['sha256']; frame=f'C{i+1:02}'
 anchor.append(f'{frame}\t{n}\t{r["domain"]}\t{r["code"]}\t{sha}')
 if i%5==0:
  plane=Image.new('RGB',(3*W,2*H),'#ecebe7'); d=ImageDraw.Draw(plane)
 b=Image.open(q/n).convert('RGB'); b.thumbnail((W-14,H-38),Image.Resampling.LANCZOS)
 x=((i%5)%3)*W; y=((i%5)//3)*H
 plane.paste(b,(x+(W-b.width)//2,y+33+(H-35-b.height)//2)); d.text((x+12,y+4),frame,fill='#632f36',font=font)
 if i%5==4:
  dest=output/f'C-panel-{i//5+1}.png'; plane.save(dest); print(dest,sha256(dest.read_bytes()).hexdigest())
(output.parent/'A050-KEY.tsv').write_text('\n'.join(anchor)+'\n'); print(sha256((output.parent/'A050-KEY.tsv').read_bytes()).hexdigest())
