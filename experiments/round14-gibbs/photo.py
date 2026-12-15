"""Recreate private blind plate. No modification of source ink or thresholding."""
import sys,json,re,hashlib,zipfile,io,csv,collections
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round12-hannig-terms'))
import study,plates
C=plates.C
def digest(x):return hashlib.sha256(x).hexdigest()
for r in (D/'PHOTO-START').read_text().splitlines():
 h,n=r.split('  ');assert digest((D/n).read_bytes())==h
gm='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
gurl='https://ryanallen.com/voynich/glyph-map/glyph-map.zip'
z=zipfile.ZipFile(plates.get('glyph.zip',gurl,gm,Path('/tmp/vm-units/glyph.zip')))
Z,I=[study.read(e,True)[1] for e in ('ZL','IT')]
faces=['f1r','f2r','f2v','f3v']
def read(t):return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+t+'.tsv')),delimiter='\t')
wd=collections.defaultdict(list)
for w in read('words'):
 if w['image']in faces:wd[w['locus'],w['reading'].replace(' ','')].append(w['word_id'])
opts={'y':{},'o':{}}
for l,r in Z.items():
 if r['page'] not in faces or l in ('f2v.1','f2v.2')or r['kind']!='P0' or l not in I:continue
 for w in r['w']:
  if re.fullmatch('[a-z]*[cs]h[oy]',w)and I[l]['w'].count(w)==r['w'].count(w)==1 and len(wd[l,w])==1:
   opts[w[-1]][wd[l,w][0]]=w
sel=[('f2v.2.w1',4,'o','target1'),('f2v.2.w1',8,'y','target2')]
for k,v in sorted(opts['o'].items()):
 face=k.split('.')[0]
 c=[n for n in opts['y']if n.startswith(face+'.')]
 match=min(c,key=lambda p:(v[-3:-1]!=opts['y'][p][-3:-1],abs(len(v)-len(opts['y'][p])),p))
 sel.extend([(k,len(v),'o','control'),(match,len(opts['y'].pop(match)),'y','control')])
assert len(sel)==12
recs={}
for w in read('letters'):
 if w['image']in faces:recs[w['word_id'],int(w['letter'])]=w
images={}
for p in faces:
 n,h,alt=plates.SCANS[p];u=f'https://collections.library.yale.edu/iiif/2/{n}/full/full/0/default.jpg'
 images[p]=Image.open(plates.get(str(n)+'.jpg',u,h,alt))
cuts=sorted(sel,key=lambda s:digest(f'G14|{s[0]}:{s[1]}'.encode()))
out=Image.new('RGB',(4*220,3*268),'white');draw=ImageDraw.Draw(out)
items={}
for j,(k,i,s,g)in enumerate(cuts):
 p=k.split('.')[0];r=recs[k,i];prev=recs[k,i-1]
 assert r['eva']==s and prev['eva']=='h'
 x=(int(r['x0'])+int(r['x1']))//2;y=(int(prev['y0'])+int(prev['y1']))//2
 box=x-42,y-56,x+42,y+56
 X=110+220*(j%4);Y=24+268*(j//4)
 draw.text((X-98,Y-18),f'{j+1:02d}',fill='black')
 draw.line((X,Y-16,X,Y-4),fill='#b44030',width=2)
 draw.line((X,Y+228,X,Y+239),fill='#b44030',width=2)
 out.paste(images[p].crop(box).resize((168,224),Image.Resampling.BICUBIC),(X-84,Y))
 items[str(j+1)]=dict(word=k,ix=i,role=g,eva=s,box=box)
out.save(C/'g14test.png')
js=json.dumps(dict(map_source=gurl,map_sha256=gm,plate_sha256=digest((C/'g14test.png').read_bytes()),items=items),indent=2)+'\n'
if '--record' in sys.argv:(D/'coords.json').write_text(js)
else:assert js==(D/'coords.json').read_text()
print(json.loads(js)['plate_sha256'])
