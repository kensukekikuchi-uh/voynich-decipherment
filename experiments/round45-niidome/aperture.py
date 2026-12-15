from patterns import *
from PIL import Image, ImageDraw, ImageFont
import csv
A=Path(os.environ.get('VM_INK','/tmp/vm-units'))
z=ZipFile(A/'glyph.zip')
def rows(n):
 return csv.DictReader((x.decode()for x in z.open('glyph-map/'+n+'.tsv')),delimiter='\t')
def key(prefix,row):return sha((prefix+row['word_id']).encode())
targets={'f75r.38':1,'f105r.3':10,'f108v.6':6,'f108v.35':7,'f108v.49':8,'f111r.31':5}
n={p:dict(qokeey=y,qokeedy=3-y)for p,y in zip(['f75r','f105r','f108v','f111r'],[2,2,1,1])}
pages={}
for r in rows('pages'):
 f=r['image']
 if f in n:
  fn=A/'raw'/(f+'.jpg');assert sha(fn.read_bytes())==r['sha256'];pages[f]=Image.open(fn)
rf={r['locus']:r['w']for r in load(files['RF'],True,'join')}
use=[];base=defaultdict(list)
for r in rows('words'):
 p=r['image'];L=r['locus'];word=r['reading'].replace(' ','');i=int(r['word'])
 if p not in n or not r['box_x1'] or word not in n[p]:continue
 if L in targets:
  if 0<=i-targets[L]<=1:use.append(r)
 elif i<=len(rf[L])and word==rf[L][i-1]:base[p,word].append(r)
assert len(use)==12
for (p,w),rr in base.items():use.extend(sorted(rr,key=lambda a:key('base45:',a))[:n[p][w]])
assert len(use)==24
out=Image.new('RGB',(4*310,6*278),'white');dr=ImageDraw.Draw(out)
ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
records=[]
for j,r in enumerate(sorted(use,key=lambda a:key('show45:',a))):
 c=(int(r['box_y0'])+int(r['box_y1']))//2+4;x=int(r['box_x1'])
 box=[x-132,c-62,x+12,c+62]
 xx=j%4*310+8;yy=j//4*278
 out.paste(pages[r['image']].crop(box).resize((288,248),Image.Resampling.LANCZOS),(xx,yy+23))
 dr.text((xx+116,yy),f'{j+1:02d}',fill='black',font=ft)
 records.append(dict(idx=j+1,id=r['word_id'],box=box,category='target'if r['locus']in targets else'control',zt=r['reading'].replace(' ',''),rf=rf[r['locus']][int(r['word'])-1]))
dump('aperture.json',records)
out.save('forms.png')
