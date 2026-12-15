"""Reproduce two matched physical counter-readings plus ten concordant local control crops."""
from markers import *
from zipfile import ZipFile
from PIL import Image, ImageDraw
import csv
centers={'f13r':(453,536),'f107r':(397,657)}
tags={'f13r':'f13r.1.w1','f107r':'f107r.8.w1'}
def meta():
 K={k:{r['locus']:linewords(r['raw'])for r in rawrows(k)}for k in files}
 records={}
 with ZipFile(A/'glyph.zip')as z:
  for row in csv.DictReader((s.decode('utf8')for s in z.open('glyph-map/letters.tsv')),delimiter='\t'):
   f=row['image'];v=row['eva']
   if f not in centers or v not in ('o','a')or not row['cx']:continue
   x,y=centers[f]
   w=row['word_id'];L,N=w.split('.w');j=int(N)-1;u=int(row['letter'])-1
   if L in ('f13r.1','f107r.8'):continue
   if any(L not in a or j>=len(a[L])for a in K.values()):continue
   common={a[L][j]for a in K.values()}
   if len(common)!=1:continue
   s=next(iter(common))
   if not re.fullmatch('[a-z]+',s) or u>=len(s)or s[u]!=v:continue
   X,Y=float(row['cx']),float(row['cy'])
   records.setdefault((f,v),[]).append(((X-x)**2+(Y-y)**2,w,u+1,round(X),round(Y)))
 out=[]
 for f,(x,y)in centers.items():
  out.append([f,tags[f],2,x,y,'target'])
  for v,num in [('a',3),('o',2)]:
   for _,w,k,X,Y in sorted(records[f,v])[:num]:out.append([f,w,k,X,Y,v])
 assert len(out)==12 and len({r[1]for r in out})==12
 return sorted(out,key=lambda t:sha(('code46a-'+t[1]).encode()))
def make():
 a=meta()
 crop=Image.new('RGB',(780,600),'white');draw=ImageDraw.Draw(crop)
 scans={f:Image.open(A/'raw'/(f+'.jpg')).convert('RGB')for f in centers}
 for i,(f,w,k,x,y,v)in enumerate(a):
  tile=scans[f].crop((x-27,y-21,x+27,y+21)).resize((162,126),Image.Resampling.LANCZOS)
  l=(i%4)*195;t=(i//4)*200
  crop.paste(tile,(l+16,t+28))
  draw.line((l+97,t+16,l+97,t+26),fill='red',width=2)
  draw.line((l+97,t+156,l+97,t+166),fill='red',width=2)
  draw.text((l+90,t+171),str(i+1).zfill(2),fill='black')
 return a,crop
if __name__=='__main__':
 import sys,io
 a,im=make();b=io.BytesIO();im.save(b,format='PNG')
 print(a,sha(b.getvalue()))
 if '--save' in sys.argv:(C/'46anonymous.png').write_bytes(b.getvalue())
 dump('photo.json',dict(crops=a,plate_sha256=sha(b.getvalue()),areas={'f26r.2':[304,478,704,557],'f100r.12':[1045,1245,1574,1418],'folio_100':[2040,70,2620,410],'f26r.4':[275,594,2330,745]}))

