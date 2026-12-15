"""Unlabelled validation: one disputed glyph plus comparable tall letters."""
import io,csv,sys,json,hashlib,random,os,re,zipfile
from pathlib import Path
from PIL import Image,ImageDraw
R=Path(os.environ.get("VM_ROOT",Path(__file__).resolve().parent.parent))
sys.path.insert(0,str(R/'round20-bhati'))
import locations as iv
iv.files['RFred']=('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(gzip,f31,other):
 pages=['f31r','f31v','f34r'];O={}
 assert sha(gzip)=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
 m={k:{(a,t)for p in pages for a,b,t in iv.words(d[p])if iv.clear(t)}for k in iv.files for d in [iv.sample(k)]}
 V=[]
 with zipfile.ZipFile(gzip)as db:
  def data(k):return csv.DictReader(io.TextIOWrapper(db.open('glyph-map/'+k+'.tsv')),delimiter='\t')
  detail={x['image']:[x['sha256'],x['iiif_image']]for x in data('pages') if x['image']in pages}
  w={r['word_id']:r['reading'].replace(' ','')for r in data('words')if r['page']in pages}
  for x in data('letters'):
   a=x['word_id'];j=int(x['letter']);k=a.split('.w')[0];e=x['eva']
   if a not in w or e not in ('k','t'):continue
   t=w[a]
   b=[int(x[s])for s in ('x0','y0','x1','y1')]
   row=(x['image'],a,j,e,b)
   if a=='f31r.13.w3'and j==2:target=row;continue
   if all((k,t)in m[z] for z in m)and 1<j<len(t)and b[3]-b[1]>42:V.append(row)
 S=[target];sc=[(4,1),(3,1),(2,3)]
 for p,ns in zip(pages,sc):
  for e,n in zip('kt',ns):
   candidates=sorted([r for r in V if r[0]==p and r[3]==e],key=lambda r:hashlib.sha256(('SK31|'+str(r)).encode()).hexdigest())
   assert len(candidates)>=n
   S.extend(candidates[:n])
 assert len(S)==15
 random.Random(310013).shuffle(S)
 for p in pages:
  file=Path(f31) if p=='f31r'else Path(other)/(p+'.jpg')
  assert sha(file)==detail[p][0],(p,sha(file),detail[p][0])
  O[p]=Image.open(file)
 out=Image.new('RGB',(3*240,5*166),'white');d=ImageDraw.Draw(out)
 for i,(p,a,j,e,(x,y,b,c))in enumerate(S):
  center=(x+b)//2;lx=i%3*240;ty=i//3*166
  # retain crown not word, suppress low neighbours by clipping bottom.
  patch=O[p].crop((center-48,y-11,center+48,min(y+43,c))).resize((222,123),Image.Resampling.BICUBIC)
  out.paste(patch,(lx+9,ty+23));d.text((lx+8,ty+4),f'{i+1:02d}',fill='black')
  for r in (3,148):d.line((lx+120,ty+r,lx+120,ty+r+16),fill='#ae0230',width=2)
 out.save('crowns.png')
 print(json.dumps({'sources':detail,'plate_sha256':sha('crowns.png'),'rows':S},indent=1))
if __name__=='__main__':main(*sys.argv[1:])
